"""
Census Geocoder (primary) + Nominatim (fallback)
https://geocoding.geo.census.gov/geocoder
"""
import httpx
from datetime import datetime, timezone
from typing import Optional
from app.models.schemas import GeocodeResult


CENSUS_BASE = "https://geocoding.geo.census.gov/geocoder"


async def geocode_address(address: str) -> Optional[GeocodeResult]:
    """Geocode a free-form address. Try Census Geocoder first, then Nominatim."""
    result = await _census_geocode(address)
    if result:
        return result
    return await _nominatim_geocode(address)


async def _census_geocode(address: str) -> Optional[GeocodeResult]:
    """Census Geocoder - returns lat/lng + FIPS codes."""
    # Try to split address into components
    parts = address.rsplit(",", 2)
    if len(parts) >= 3:
        street = parts[0].strip()
        city = parts[1].strip()
        state_zip = parts[2].strip().split()
        state = state_zip[0] if state_zip else ""
    elif len(parts) == 2:
        street = parts[0].strip()
        city_state = parts[1].strip().split()
        city = " ".join(city_state[:-1]) if len(city_state) > 1 else parts[1].strip()
        state = city_state[-1] if len(city_state) > 1 else ""
    else:
        # Try one-line geocoding
        street = address
        city = ""
        state = ""

    now = datetime.now(timezone.utc).isoformat()

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            params = {
                "benchmark": "Public_AR_Current",
                "vintage": "Current_Current",
                "format": "json",
            }
            if city and state:
                params.update({"street": street, "city": city, "state": state})
            else:
                params["address"] = address

            r = await client.get(
                f"{CENSUS_BASE}/geographies/address", params=params
            )
            data = r.json()
            matches = data.get("result", {}).get("addressMatches", [])
            if not matches:
                return None

            m = matches[0]
            coords = m["coordinates"]
            geos = m.get("geographies", {})
            counties = geos.get("Counties", [{}])
            tracts = geos.get("Census Tracts", [{}])
            states = geos.get("States", [{}])

            county_fips = counties[0].get("GEOID") if counties else None
            state_fips = states[0].get("GEOID") if states else None
            tract_geoid = tracts[0].get("GEOID") if tracts else None

            return GeocodeResult(
                lat=float(coords["y"]),
                lng=float(coords["x"]),
                matched_address=m.get("matchedAddress", address),
                county_fips=county_fips,
                state_fips=state_fips,
                tract_geoid=tract_geoid,
                source="Census Geocoder (geographies/address)",
                retrieved=now,
            )
        except Exception:
            return None


async def _nominatim_geocode(address: str) -> Optional[GeocodeResult]:
    """Nominatim OSM fallback geocoder."""
    now = datetime.now(timezone.utc).isoformat()
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            r = await client.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": address, "format": "json", "limit": 1, "countrycodes": "us"},
                headers={"User-Agent": "ZoningFeasibilityTool/1.0 (hackathon@skysolutions.com)"},
            )
            results = r.json()
            if not results:
                return None
            res = results[0]
            return GeocodeResult(
                lat=float(res["lat"]),
                lng=float(res["lon"]),
                matched_address=res.get("display_name", address),
                source="Nominatim / OpenStreetMap (fallback)",
                retrieved=now,
            )
        except Exception:
            return None
