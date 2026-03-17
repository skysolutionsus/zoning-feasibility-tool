"""
EJScreen / Justice40 Data — Bundled lookup by Census Tract GEOID.
Data source: EPA EJScreen 2023 Block Group Data.
https://gaftp.epa.gov/EJScreen/

Coverage: ~20 key DC and Chicago tracts for the hackathon demo.
For production: replace with PostGIS spatial join on full EJScreen CSV.
"""
from datetime import date
from typing import Optional
from app.models.schemas import EJScreenResult

# Bundled sample — values are national percentiles (0-100) unless noted.
# low_income_pct is a decimal fraction (e.g. 0.65 = 65% low-income population).
EJSCREEN_BY_TRACT: dict = {
    # ── Washington DC ──────────────────────────────────────────────────────
    # Southwest Waterfront / 4th St SW (Green demo)
    "11001006600": {
        "cancer_percentile": 45.2,
        "diesel_percentile": 61.3,
        "lead_paint_percentile": 71.8,
        "low_income_pct": 0.648,
        "justice40_designated": True,
    },
    # Near Anacostia / 19th St SE (Red demo)
    "11001009800": {
        "cancer_percentile": 52.1,
        "diesel_percentile": 68.4,
        "lead_paint_percentile": 88.9,
        "low_income_pct": 0.781,
        "justice40_designated": True,
    },
    # Columbia Heights
    "11001010600": {
        "cancer_percentile": 58.3,
        "diesel_percentile": 72.1,
        "lead_paint_percentile": 82.4,
        "low_income_pct": 0.712,
        "justice40_designated": True,
    },
    # Capitol Hill
    "11001007802": {
        "cancer_percentile": 41.7,
        "diesel_percentile": 55.8,
        "lead_paint_percentile": 63.2,
        "low_income_pct": 0.521,
        "justice40_designated": False,
    },
    # Shaw / Howard University
    "11001003500": {
        "cancer_percentile": 53.4,
        "diesel_percentile": 69.2,
        "lead_paint_percentile": 78.1,
        "low_income_pct": 0.634,
        "justice40_designated": True,
    },
    # Ward 8 / Congress Heights
    "11001011100": {
        "cancer_percentile": 61.8,
        "diesel_percentile": 74.3,
        "lead_paint_percentile": 91.2,
        "low_income_pct": 0.834,
        "justice40_designated": True,
    },
    # Navy Yard / Capitol Riverfront
    "11001006900": {
        "cancer_percentile": 38.9,
        "diesel_percentile": 58.7,
        "lead_paint_percentile": 59.4,
        "low_income_pct": 0.412,
        "justice40_designated": False,
    },
    # Petworth
    "11001002701": {
        "cancer_percentile": 49.6,
        "diesel_percentile": 63.8,
        "lead_paint_percentile": 75.3,
        "low_income_pct": 0.589,
        "justice40_designated": True,
    },
    # ── Chicago / Cook County IL ────────────────────────────────────────────
    # Bronzeville / S Michigan Ave (Yellow demo)
    "17031834100": {
        "cancer_percentile": 67.8,
        "diesel_percentile": 81.2,
        "lead_paint_percentile": 76.5,
        "low_income_pct": 0.723,
        "justice40_designated": True,
    },
    "17031833300": {
        "cancer_percentile": 65.4,
        "diesel_percentile": 79.8,
        "lead_paint_percentile": 74.2,
        "low_income_pct": 0.718,
        "justice40_designated": True,
    },
    # Pilsen / Little Village
    "17031840300": {
        "cancer_percentile": 72.3,
        "diesel_percentile": 84.6,
        "lead_paint_percentile": 82.1,
        "low_income_pct": 0.756,
        "justice40_designated": True,
    },
    # Englewood
    "17031690800": {
        "cancer_percentile": 69.5,
        "diesel_percentile": 78.9,
        "lead_paint_percentile": 88.4,
        "low_income_pct": 0.812,
        "justice40_designated": True,
    },
    # Austin
    "17031810200": {
        "cancer_percentile": 66.1,
        "diesel_percentile": 77.3,
        "lead_paint_percentile": 85.7,
        "low_income_pct": 0.791,
        "justice40_designated": True,
    },
    # Wicker Park / Logan Square
    "17031061500": {
        "cancer_percentile": 44.2,
        "diesel_percentile": 62.8,
        "lead_paint_percentile": 58.3,
        "low_income_pct": 0.389,
        "justice40_designated": False,
    },
    # Hyde Park
    "17031430100": {
        "cancer_percentile": 40.8,
        "diesel_percentile": 57.4,
        "lead_paint_percentile": 52.6,
        "low_income_pct": 0.428,
        "justice40_designated": False,
    },
}


async def get_ejscreen_data(tract_geoid: Optional[str]) -> Optional[EJScreenResult]:
    """
    Look up EJScreen 2023 data for a census tract from the bundled sample dataset.
    Returns None if the tract is not in the bundled set — does not fail.
    """
    if not tract_geoid:
        return None
    data = EJSCREEN_BY_TRACT.get(tract_geoid)
    if not data:
        return None
    return EJScreenResult(
        tract_geoid=tract_geoid,
        cancer_percentile=data["cancer_percentile"],
        diesel_percentile=data["diesel_percentile"],
        lead_paint_percentile=data["lead_paint_percentile"],
        low_income_pct=data["low_income_pct"],
        justice40_designated=data["justice40_designated"],
        version="EJScreen 2023 (bundled sample — 15 key DC/Chicago tracts)",
        retrieved=date.today().isoformat(),
    )
