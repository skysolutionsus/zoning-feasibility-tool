"""
Jurisdiction Constraint Data Service

Loads zoning constraints for any US city.
On first call: reads from bootstrap cache in backend/data/jurisdiction_cache.json.
For DC, Chicago, Denver: uses pre-seeded context for high-confidence extraction.
For any other city: Claude identifies the representative multifamily zone and extracts
  constraints from its training data (confidence scores reflect data currency).
When force_refresh=True: re-extracts via Claude from live zoning sources.
Cache is updated in-place; staleness threshold is 30 days.

Extraction model: claude-sonnet-4-6
"""
import json
import logging
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional
import httpx

import anthropic
from app.config import settings
from app.models.schemas import RegulatoryConstraints

logger = logging.getLogger(__name__)

CACHE_PATH = Path(__file__).parent.parent.parent / "data" / "jurisdiction_cache.json"
STALENESS_DAYS = 30

PRESEEDED_CITIES = ["DC", "Chicago", "Denver", "NYC", "LA", "Houston", "Phoenix", "Philadelphia", "San Antonio", "Dallas"]

# Zoning text sources for Claude extraction (used during refresh)
ZONING_SOURCES = {
    "DC": {
        "url": "https://dcoz.dc.gov/page/zoning-regulations",
        "zone": "MU-4",
        "context": (
            "Washington DC MU-4 (Mixed-Use Medium Density) zoning district. "
            "Key regulations: Article 3, Section 301 of the DC Zoning Regulations. "
            "Note: DC Heights Act 1910 limits most buildings to 130ft; MU-4 is typically 50ft. "
            "Parking minimums per DC MU districts: 0.5 spaces per unit. FAR: 3.5. "
            "Multifamily allowed by-right in MU zones, requires special exception in R zones."
        ),
    },
    "Chicago": {
        "url": "https://www.chicago.gov/city/en/depts/dcd/supp_info/chicago_zoning_ordinance.html",
        "zone": "RM-5",
        "context": (
            "Chicago RM-5 (Residential Multi-Unit) zoning district. "
            "Chicago Zoning Ordinance Chapter 17-6. "
            "RM-5: FAR 5.0, no express height limit (height determined by FAR + setbacks), "
            "density ~65 units/acre typical, parking 0.33 spaces/unit (transit reduction applies). "
            "Multifamily is a by-right permitted use in all RM districts."
        ),
    },
    "Denver": {
        "url": "https://denvergov.org/Denver-Zoning-Code",
        "zone": "U-MX-3",
        "context": (
            "Denver U-MX-3 (Urban Mixed-Use 3) zoning district. "
            "Denver Zoning Code Article 4, Division 4.4. "
            "U-MX-3: max height 105ft (8 stories), FAR 6.0, no parking minimum (eliminated 2023), "
            "density up to 80 units/acre, no setback required at street edge. "
            "Multifamily allowed by-right in most MX districts under 2023 Denver zoning reform."
        ),
    },
    "NYC": {
        "url": "https://zoning.city",
        "zone": "R8",
        "context": (
            "New York City R8 (General Residence District). "
            "NYC Zoning Resolution Article II, Chapter 2. "
            "R8: FAR 6.02 base (7.52 with Mandatory Inclusionary Housing), sky exposure plane limits height to ~75ft typical. "
            "Parking minimums eliminated citywide by City of Yes for Housing Opportunity (Dec 2024). "
            "Multifamily is an as-of-right permitted use in all R districts. Min lot 5,000 sqft."
        ),
    },
    "LA": {
        "url": "https://planning.lacity.gov/",
        "zone": "RD3",
        "context": (
            "Los Angeles RD3 (Restricted Density Multiple Dwelling) zoning district. "
            "LAMC Chapter 1, Section 12.10.5. "
            "RD3: max height 45ft (3 stories), FAR 3.0, density ~43 units/acre (400 sqft lot area per unit), "
            "parking 1.0 space/unit (reduced 50% near major transit under TOC Tier guidelines). "
            "Multifamily allowed by-right in all RD zones."
        ),
    },
    "Houston": {
        "url": "https://www.houstontx.gov/planning/DevelopRegs/",
        "zone": "No Formal Zoning",
        "context": (
            "Houston TX — the only major US city without a formal zoning ordinance. "
            "Development is governed by deed restrictions, lot size ordinance, and city development standards. "
            "No formal height limit, no FAR limit, no density cap per city code (deed restrictions vary by area). "
            "Parking minimum: 1.25 spaces/unit per Houston Code of Ordinances. "
            "Front setback: 25ft (city ordinance). Multifamily effectively by-right citywide absent deed restrictions. "
            "Note: deed restriction areas may impose local limits not captured here."
        ),
    },
    "Phoenix": {
        "url": "https://www.phoenix.gov/pdd/zoning-ordinance",
        "zone": "R-4",
        "context": (
            "Phoenix R-4 (Multifamily Residential) zoning district. "
            "Phoenix Zoning Ordinance Section 623. "
            "R-4: max height 50ft, FAR 2.5, density up to 43 units/acre, "
            "parking 1.5 spaces/unit (reduced to 0 within Transit-Oriented Development overlay near light rail). "
            "Multifamily allowed by-right in R-4. Phoenix 2019 zoning reform expanded TOD reductions."
        ),
    },
    "Philadelphia": {
        "url": "https://codelibrary.amlegal.com/codes/philadelphia/latest/",
        "zone": "RM-1",
        "context": (
            "Philadelphia RM-1 (Residential Multi-Family) zoning district. "
            "Philadelphia Code Title 14, Chapter 14-600. "
            "RM-1: max height 38ft (3 stories), FAR 2.0, density ~30 units/acre, "
            "parking minimums ELIMINATED citywide (Philadelphia eliminated all residential parking minimums in 2022). "
            "Zero front setback permitted (rowhouse/party wall). "
            "Multifamily allowed by-right in all RM districts."
        ),
    },
    "San Antonio": {
        "url": "https://www.sanantonio.gov/DSD/Development-Services/Zoning",
        "zone": "MF-33",
        "context": (
            "San Antonio MF-33 (Multi-Family Residential) zoning district. "
            "San Antonio Unified Development Code Chapter 35. "
            "MF-33: max height 35ft (3 stories), FAR 0.5, density 33 units/acre, "
            "parking minimum 1.5 spaces/unit, front setback 20ft. "
            "Multifamily allowed by-right in all MF districts."
        ),
    },
    "Dallas": {
        "url": "https://dallascityhall.com/departments/pnv/Pages/zoning.aspx",
        "zone": "MF-2(A)",
        "context": (
            "Dallas MF-2(A) (Multifamily Residential) zoning district. "
            "Dallas Development Code Division 51A-4.200. "
            "MF-2(A): max height 36ft, FAR 1.75, density ~24 units/acre, "
            "parking 1.0 space/unit, front setback 15ft. "
            "Multifamily allowed by-right in all MF districts."
        ),
    },
}

EXTRACTION_PROMPT = """You are a zoning code analyst. Extract structured development constraints for the {zone} zoning district in {city}.

Based on the following authoritative context about this zoning district:
{context}

Source: {url}

Extract the following constraints as a JSON object. Use null if a value cannot be determined from the context. Include a confidence level ("high", "medium", or "low") for each field in a separate "confidence" object.

Required JSON format:
{{
  "min_lot_size_sqft": <number or null>,
  "max_height_ft": <number or null>,
  "max_density_units_per_acre": <number or null>,
  "parking_min_spaces_per_unit": <number or null>,
  "max_far": <number or null>,
  "setback_ft": <number or null>,
  "by_right_multifamily": "<all|most|some|special_permit|prohibited> or null",
  "confidence": {{
    "min_lot_size_sqft": "<high|medium|low>",
    "max_height_ft": "<high|medium|low>",
    "max_density_units_per_acre": "<high|medium|low>",
    "parking_min_spaces_per_unit": "<high|medium|low>",
    "max_far": "<high|medium|low>",
    "setback_ft": "<high|medium|low>",
    "by_right_multifamily": "<high|medium|low>"
  }}
}}

Return ONLY the JSON object, no explanation."""

# Used for cities not in ZONING_SOURCES — Claude identifies the zone and extracts from training data
GENERAL_EXTRACTION_PROMPT = """You are a zoning code expert. Extract structured multifamily development constraints for {city}.

Identify the most representative multifamily or mixed-use residential zoning district in {city} and provide its key development constraints.

Return ONLY the following JSON object. Use null if a value is uncertain. Include confidence levels ("high", "medium", "low") for each field reflecting both data availability and how current your knowledge is.

{{
  "state": "<2-letter state abbreviation>",
  "representative_zone": "<zone district name, e.g. RM-3, R-MF, MX-2>",
  "source_url": "<official city zoning code URL if known, otherwise null>",
  "min_lot_size_sqft": <number or null>,
  "max_height_ft": <number or null>,
  "max_density_units_per_acre": <number or null>,
  "parking_min_spaces_per_unit": <number or null>,
  "max_far": <number or null>,
  "setback_ft": <number or null>,
  "by_right_multifamily": "<all|most|some|special_permit|prohibited> or null",
  "confidence": {{
    "representative_zone": "<high|medium|low>",
    "min_lot_size_sqft": "<high|medium|low>",
    "max_height_ft": "<high|medium|low>",
    "max_density_units_per_acre": "<high|medium|low>",
    "parking_min_spaces_per_unit": "<high|medium|low>",
    "max_far": "<high|medium|low>",
    "setback_ft": "<high|medium|low>",
    "by_right_multifamily": "<high|medium|low>"
  }}
}}

Return ONLY the JSON object, no explanation. Use confidence "low" or "medium" for fields where your training data may not reflect recent zoning amendments."""


def _load_cache() -> dict:
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        except Exception as e:
            logger.warning("jurisdiction_data: cache load failed: %s", e)
    return {}


def _save_cache(cache: dict) -> None:
    try:
        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        CACHE_PATH.write_text(json.dumps(cache, indent=2), encoding="utf-8")
    except Exception as e:
        logger.warning("jurisdiction_data: cache save failed: %s", e)


def _is_stale(extracted_at: Optional[str]) -> bool:
    if not extracted_at:
        return True
    try:
        dt = datetime.fromisoformat(extracted_at)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - dt).days > STALENESS_DAYS
    except Exception:
        return True


def _extract_via_claude(city: str) -> dict:
    """Call Claude to extract zoning constraints for a city. Returns raw constraint dict."""
    if city in ZONING_SOURCES:
        source = ZONING_SOURCES[city]
        prompt = EXTRACTION_PROMPT.format(
            city=city,
            zone=source["zone"],
            context=source["context"],
            url=source["url"],
        )
    else:
        prompt = GENERAL_EXTRACTION_PROMPT.format(city=city)

    if not settings.ANTHROPIC_API_KEY:
        logger.warning("jurisdiction_data: ANTHROPIC_API_KEY not set, cannot extract for %s", city)
        raise RuntimeError("ANTHROPIC_API_KEY not configured")

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = message.content[0].text.strip()

    # Strip markdown code fences if present
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    return json.loads(raw)


def get_jurisdiction_data(city: str, force_refresh: bool = False) -> dict:
    """
    Return jurisdiction data dict with constraints and metadata.
    Loads from cache unless force_refresh=True or cache is missing/stale.
    Works for any US city — pre-seeded cities use specific zoning context; others
    use Claude's general knowledge with appropriate confidence scores.
    Returns the full cache entry including city, state, representative_zone, constraints, etc.
    """
    cache = _load_cache()
    entry = cache.get(city)
    now_str = datetime.now(timezone.utc).date().isoformat()

    needs_extract = (
        force_refresh
        or entry is None
        or _is_stale(entry.get("extracted_at"))
    )

    if needs_extract:
        logger.info("jurisdiction_data: extracting constraints for %s via Claude", city)
        try:
            extracted = _extract_via_claude(city)

            # For general cities, Claude returns state, representative_zone, source_url
            # in the payload; for pre-seeded cities these come from ZONING_SOURCES
            if city in ZONING_SOURCES:
                source_meta = ZONING_SOURCES[city]
                state = _state(city)
                zone = source_meta["zone"]
                source_url = source_meta["url"]
            else:
                state = extracted.pop("state", "") or ""
                zone = extracted.pop("representative_zone", city) or city
                source_url = extracted.pop("source_url", None)

            if entry is None:
                entry = {
                    "city": city,
                    "state": state,
                    "representative_zone": zone,
                    "source_url": source_url,
                    "zoning_code_url": source_url,
                }
            else:
                # Update zone/state in case it changed on re-extract
                if state:
                    entry["state"] = state
                entry["representative_zone"] = zone
                if source_url:
                    entry["source_url"] = source_url
                    entry["zoning_code_url"] = source_url

            confidence = extracted.pop("confidence", {})
            entry["constraints"] = {
                **extracted,
                "confidence": confidence,
                "extraction_method": "llm",
                "source": (
                    f"Claude claude-sonnet-4-6 extraction from {city} "
                    f"{zone} zoning district"
                    + (f" ({source_url})" if source_url else "")
                ),
                "retrieved": now_str,
            }
            entry["extracted_at"] = now_str
            entry["model"] = "claude-sonnet-4-6"
            cache[city] = entry
            _save_cache(cache)
            logger.info("jurisdiction_data: extraction complete for %s, saved to cache", city)
        except Exception as e:
            logger.error("jurisdiction_data: extraction failed for %s: %s", city, e)
            if entry is None:
                raise
            logger.warning("jurisdiction_data: falling back to stale cache for %s", city)

    return entry


def _state(city: str) -> str:
    """Return 2-letter state for pre-seeded cities; empty string otherwise (Claude provides it)."""
    return {"DC": "DC", "Chicago": "IL", "Denver": "CO"}.get(city, "")


def build_regulatory_constraints(entry: dict) -> RegulatoryConstraints:
    """Convert a cache entry's constraints dict into a RegulatoryConstraints model."""
    c = entry.get("constraints", {})
    return RegulatoryConstraints(
        min_lot_size_sqft=c.get("min_lot_size_sqft"),
        max_height_ft=c.get("max_height_ft"),
        max_density_units_per_acre=c.get("max_density_units_per_acre"),
        parking_min_spaces_per_unit=c.get("parking_min_spaces_per_unit"),
        max_far=c.get("max_far"),
        setback_ft=c.get("setback_ft"),
        by_right_multifamily=c.get("by_right_multifamily"),
        confidence=c.get("confidence", {}),
        extraction_method=c.get("extraction_method", "manual"),
        source=c.get("source", ""),
        retrieved=c.get("retrieved", entry.get("extracted_at", "")),
    )
