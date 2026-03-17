"""
Census Geocoder (primary) + Nominatim (fallback)
https://geocoding.geo.census.gov/geocoder
"""
import re
import logging
import httpx
from datetime import datetime, timezone
from typing import Optional
from app.models.schemas import GeocodeResult

logger = logging.getLogger(__name__)

# Matches suite/unit/apt/floor suffixes that Census Geocoder can't handle
_UNIT_SUFFIX_RE = re.compile(
    r",?\s*(suite|ste|unit|apt|apartment|floor|fl|#)\s*[\w-]+\s*$",
    re.IGNORECASE,
)


def _strip_unit_suffix(street: str) -> str:
    """Remove suite/unit/apt/floor suffixes so Census Geocoder can match the street."""
    return _UNIT_SUFFIX_RE.sub("", street).strip()


CENSUS_BASE = "https://geocoding.geo.census.gov/geocoder"


async def geocode_address(address: str) -> Optional[GeocodeResult]:
    """Geocode a free-form address. Try Census Geocoder first, then Nominatim."""
    logger.info("geocode_address: input=%r", address)
    result = await _census_geocode(address)
    if result:
        logger.info("geocode_address: Census succeeded → %s", result.matched_address)
        return result
    logger.warning("geocode_address: Census failed, trying Nominatim")

    # Parse components so we can build clean, targeted Nominatim queries.
    # The end-anchored _UNIT_SUFFIX_RE won't strip "Suite 450" when it's
    # followed by ", City, ST ZIP" — so we strip from the street component only.
    parts = address.rsplit(",", 2)
    if len(parts) >= 3:
        street_raw = parts[0].strip()
        city = parts[1].strip()
        state_zip = parts[2].strip().split()
        state = state_zip[0] if state_zip else ""
        zip_code = state_zip[1] if len(state_zip) > 1 else ""
    elif len(parts) == 2:
        street_raw = parts[0].strip()
        tokens = parts[1].strip().split()
        city = " ".join(tokens[:-1]) if len(tokens) > 1 else parts[1].strip()
        state = tokens[-1] if len(tokens) > 1 else ""
        zip_code = ""
    else:
        street_raw = address
        city = state = zip_code = ""

    if not zip_code:
        m = _ZIP_RE.search(address)
        zip_code = m.group(1) if m else ""

    street_clean = _strip_unit_suffix(street_raw)

    # Try Nominatim with multiple strategies — CDPs like McLean sometimes fail
    # by name but succeed with structured fields or just zip.
    nom_candidates: list[dict] = []
    # 1. Structured query (most accurate — lets Nominatim match each field)
    if city and state:
        nom_candidates.append({
            "street": street_clean, "city": city, "state": state,
            **({"postalcode": zip_code} if zip_code else {}),
            "format": "json", "limit": 1, "countrycodes": "us",
        })
    # 2. Street + zip only (skips problematic CDP city name)
    if zip_code:
        nom_candidates.append({
            "street": street_clean, "postalcode": zip_code,
            "format": "json", "limit": 1, "countrycodes": "us",
        })
    # 3. Free-form without city (state + zip)
    if state and zip_code:
        nom_candidates.append({"q": f"{street_clean}, {state} {zip_code}", "format": "json", "limit": 1, "countrycodes": "us"})
    # 4. Free-form with city (clean street)
    if city and state:
        nom_candidates.append({"q": f"{street_clean}, {city}, {state}", "format": "json", "limit": 1, "countrycodes": "us"})

    for i, nom_params in enumerate(nom_candidates):
        logger.info("geocode_address: Nominatim candidate[%d] params=%s", i, nom_params)
        result = await _nominatim_geocode_params(nom_params)
        if result:
            logger.info("geocode_address: Nominatim candidate[%d] succeeded → %s", i, result.matched_address)
            # Nominatim returns no FIPS codes — enrich via Census reverse-geocode
            # so ACS demographics, EJScreen, and program matching work correctly.
            county_fips, state_fips, tract_geoid = await _get_fips_by_coords(result.lat, result.lng)
            if county_fips or tract_geoid:
                result = result.model_copy(update={
                    "county_fips": county_fips,
                    "state_fips": state_fips,
                    "tract_geoid": tract_geoid,
                })
                logger.info(
                    "geocode_address: FIPS enrichment → county=%s state=%s tract=%s",
                    county_fips, state_fips, tract_geoid,
                )
            else:
                logger.warning("geocode_address: FIPS enrichment returned no data")
            return result
        logger.info("geocode_address: Nominatim candidate[%d] no results", i)

    logger.error("geocode_address: all strategies failed for %r", address)
    return None


async def _get_fips_by_coords(lat: float, lng: float) -> tuple[Optional[str], Optional[str], Optional[str]]:
    """Reverse-geocode a lat/lng to (county_fips, state_fips, tract_geoid) via Census."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            r = await client.get(
                f"{CENSUS_BASE}/geographies/coordinates",
                params={
                    "x": lng, "y": lat,
                    "benchmark": "Public_AR_Current",
                    "vintage": "Current_Current",
                    "format": "json",
                },
            )
            logger.info("_get_fips_by_coords: HTTP %d", r.status_code)
            data = r.json()
            geos = data.get("result", {}).get("geographies", {})
            counties = geos.get("Counties", [{}])
            tracts = geos.get("Census Tracts", [{}])
            states = geos.get("States", [{}])
            county_fips = counties[0].get("GEOID") if counties else None
            state_fips = states[0].get("GEOID") if states else None
            tract_geoid = tracts[0].get("GEOID") if tracts else None
            logger.info(
                "_get_fips_by_coords: county=%s state=%s tract=%s",
                county_fips, state_fips, tract_geoid,
            )
            return county_fips, state_fips, tract_geoid
        except Exception as exc:
            logger.warning("_get_fips_by_coords: failed: %s", exc)
            return None, None, None


_ZIP_RE = re.compile(r"\b(\d{5})(?:-\d{4})?\b")


async def _census_geocode(address: str) -> Optional[GeocodeResult]:
    """Census Geocoder - returns lat/lng + FIPS codes."""
    # Parse address components
    parts = address.rsplit(",", 2)
    if len(parts) >= 3:
        street = parts[0].strip()
        city = parts[1].strip()
        state_zip = parts[2].strip().split()
        state = state_zip[0] if state_zip else ""
        zip_code = state_zip[1] if len(state_zip) > 1 else ""
    elif len(parts) == 2:
        street = parts[0].strip()
        city_state = parts[1].strip().split()
        city = " ".join(city_state[:-1]) if len(city_state) > 1 else parts[1].strip()
        state = city_state[-1] if len(city_state) > 1 else ""
        zip_code = ""
    else:
        street = address
        city = state = zip_code = ""

    # Extract ZIP if we didn't get it from parsing
    if not zip_code:
        m = _ZIP_RE.search(address)
        zip_code = m.group(1) if m else ""

    street_clean = _strip_unit_suffix(street)
    # Build a clean one-liner with suite stripped
    clean_oneliner = _UNIT_SUFFIX_RE.sub("", address).strip().rstrip(",")

    logger.info(
        "_census_geocode: parsed street=%r city=%r state=%r zip=%r street_clean=%r",
        street, city, state, zip_code, street_clean,
    )

    now = datetime.now(timezone.utc).isoformat()

    # Candidate strategies in priority order:
    # 1. Street + zip  (most reliable — works for CDPs like McLean)
    # 2. Street + city + state
    # 3. Single-line address with suite stripped
    # 4. Original single-line address
    candidates: list[dict] = []
    if zip_code:
        candidates.append({"street": street_clean, "zip": zip_code})
    if city and state:
        candidates.append({"street": street_clean, "city": city, "state": state})
    if clean_oneliner != address:
        candidates.append({"address": clean_oneliner})
    candidates.append({"address": address})

    logger.info("_census_geocode: %d candidates: %s", len(candidates), candidates)

    async with httpx.AsyncClient(timeout=15.0) as client:
        for i, candidate in enumerate(candidates):
            try:
                params = {
                    "benchmark": "Public_AR_Current",
                    "vintage": "Current_Current",
                    "format": "json",
                    **candidate,
                }
                logger.info("_census_geocode: trying candidate[%d] params=%s", i, candidate)
                r = await client.get(f"{CENSUS_BASE}/geographies/address", params=params)
                logger.info("_census_geocode: candidate[%d] HTTP %d", i, r.status_code)
                data = r.json()
                matches = data.get("result", {}).get("addressMatches", [])
                logger.info("_census_geocode: candidate[%d] matches=%d", i, len(matches))
                if not matches:
                    continue

                m = matches[0]
                coords = m["coordinates"]
                geos = m.get("geographies", {})
                counties = geos.get("Counties", [{}])
                tracts = geos.get("Census Tracts", [{}])
                states = geos.get("States", [{}])

                return GeocodeResult(
                    lat=float(coords["y"]),
                    lng=float(coords["x"]),
                    matched_address=m.get("matchedAddress", address),
                    county_fips=counties[0].get("GEOID") if counties else None,
                    state_fips=states[0].get("GEOID") if states else None,
                    tract_geoid=tracts[0].get("GEOID") if tracts else None,
                    source="Census Geocoder (geographies/address)",
                    retrieved=now,
                )
            except Exception as exc:
                logger.warning("_census_geocode: candidate[%d] exception: %s", i, exc)
                continue

    logger.warning("_census_geocode: all candidates exhausted, returning None")
    return None


async def _nominatim_geocode_params(params: dict) -> Optional[GeocodeResult]:
    """Nominatim OSM geocoder — accepts raw params dict (q= or structured fields)."""
    now = datetime.now(timezone.utc).isoformat()
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            r = await client.get(
                "https://nominatim.openstreetmap.org/search",
                params=params,
                headers={"User-Agent": "ZoningFeasibilityTool/1.0 (hackathon@skysolutions.com)"},
            )
            logger.info("_nominatim_geocode_params: HTTP %d url=%s", r.status_code, r.url)
            results = r.json()
            if not results:
                return None
            res = results[0]
            return GeocodeResult(
                lat=float(res["lat"]),
                lng=float(res["lon"]),
                matched_address=res.get("display_name", str(params)),
                source="Nominatim / OpenStreetMap (fallback)",
                retrieved=now,
            )
        except Exception as exc:
            logger.warning("_nominatim_geocode_params: exception %s", exc)
            return None
