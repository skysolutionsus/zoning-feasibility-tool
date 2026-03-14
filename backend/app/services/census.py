"""
Census ACS 5-Year API + TIGERweb GeoServices
"""
import httpx
from datetime import datetime, timezone
from typing import Optional
from app.models.schemas import ACSDataResult
from app.config import settings

ACS_BASE = "https://api.census.gov/data"
ACS_YEAR = "2022"

ACS_VARS = ",".join([
    "NAME",
    "B25070_001E",  # total renter-occupied
    "B25070_010E",  # renters 50%+ income on housing (cost-burdened)
    "B19013_001E",  # median household income
    "B25058_001E",  # median contract rent
    "B25034_001E",  # housing units by year built (total)
    "B25002_003E",  # vacant housing units
    "B01003_001E",  # total population
])


async def get_acs_data(tract_geoid: Optional[str], county_fips: Optional[str]) -> Optional[ACSDataResult]:
    """Fetch ACS 5-year data for a census tract."""
    now = datetime.now(timezone.utc).isoformat()

    if not tract_geoid or len(tract_geoid) < 11:
        return None

    state_fips = tract_geoid[:2]
    county = tract_geoid[2:5]
    tract = tract_geoid[5:]

    params: dict = {
        "get": ACS_VARS,
        "for": f"tract:{tract}",
        "in": f"state:{state_fips} county:{county}",
    }
    if settings.CENSUS_API_KEY:
        params["key"] = settings.CENSUS_API_KEY

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            r = await client.get(f"{ACS_BASE}/{ACS_YEAR}/acs/acs5", params=params)
            data = r.json()
            if len(data) < 2:
                return None

            header = data[0]
            row = data[1]
            vals = dict(zip(header, row))

            def to_float(k: str) -> Optional[float]:
                v = vals.get(k)
                try:
                    f = float(v)
                    return f if f >= 0 else None
                except (TypeError, ValueError):
                    return None

            total_renters = to_float("B25070_001E")
            cost_burdened = to_float("B25070_010E")
            cost_burden_pct = None
            if total_renters and cost_burdened and total_renters > 0:
                cost_burden_pct = round((cost_burdened / total_renters) * 100, 1)

            return ACSDataResult(
                median_income=to_float("B19013_001E"),
                total_renters=int(total_renters) if total_renters else None,
                cost_burdened_renters=int(cost_burdened) if cost_burdened else None,
                cost_burden_pct=cost_burden_pct,
                median_rent=to_float("B25058_001E"),
                total_population=int(to_float("B01003_001E") or 0) or None,
                pre1960_units=None,  # Would need a different variable
                vacant_units=int(to_float("B25002_003E") or 0) or None,
                tract_geoid=tract_geoid,
                source=f"Census ACS 5-Year {ACS_YEAR}",
                retrieved=now,
            )
        except Exception:
            return None
