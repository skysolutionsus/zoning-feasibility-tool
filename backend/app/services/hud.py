"""
HUD eGIS ArcGIS REST Services + HUD USER API
- Opportunity Zones (AffhtMapService Layer 13)
- LIHTC Properties (LIHTCProperties MapServer/0)
- FMR and Income Limits (HUD USER API)
"""
import httpx
from datetime import datetime, timezone
from typing import Optional
from app.models.schemas import HUDDataResult, OpportunityZoneResult, LIHTCNearbyResult
from app.config import settings

EGIS_BASE = "https://egis.hud.gov/arcgis/rest/services"
HUD_USER_BASE = "https://www.huduser.gov/hudapi/public"

# Opportunity Zones FeatureServer (most stable)
OZ_FS_URL = (
    "https://services.arcgis.com/VTyQ9soqVukalItT/arcgis/rest/services/"
    "Opportunity_Zones/FeatureServer/0/query"
)


async def get_hud_data(
    lat: float, lng: float, county_fips: Optional[str] = None
) -> HUDDataResult:
    """Fetch HUD Opportunity Zone status, nearby LIHTC, and FMR/income limits."""
    now = datetime.now(timezone.utc).isoformat()

    oz_result, lihtc_result = await _parallel_fetch(lat, lng)

    fmr = None
    income_limits = None
    if county_fips and settings.HUD_API_TOKEN:
        fmr, income_limits = await _fetch_hud_user(county_fips)

    return HUDDataResult(
        opportunity_zone=oz_result,
        lihtc_nearby=lihtc_result,
        fmr=fmr,
        income_limits=income_limits,
        retrieved=now,
    )


async def _parallel_fetch(lat: float, lng: float):
    """Fetch OZ and LIHTC in parallel."""
    import asyncio
    oz_task = asyncio.create_task(_get_opportunity_zone(lat, lng))
    lihtc_task = asyncio.create_task(_get_lihtc_nearby(lat, lng))
    oz_result, lihtc_result = await asyncio.gather(oz_task, lihtc_task, return_exceptions=True)

    if isinstance(oz_result, Exception):
        oz_result = OpportunityZoneResult(
            source=f"HUD OZ (error)", retrieved=datetime.now(timezone.utc).isoformat()
        )
    if isinstance(lihtc_result, Exception):
        lihtc_result = LIHTCNearbyResult(
            source="HUD LIHTC (error)", retrieved=datetime.now(timezone.utc).isoformat()
        )
    return oz_result, lihtc_result


async def _get_opportunity_zone(lat: float, lng: float) -> OpportunityZoneResult:
    """Check if parcel is in an Opportunity Zone."""
    now = datetime.now(timezone.utc).isoformat()
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            params = {
                "geometry": f'{{"x":{lng},"y":{lat},"spatialReference":{{"wkid":4326}}}}',
                "geometryType": "esriGeometryPoint",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "GEOID10,STATE",
                "returnGeometry": "false",
                "f": "json",
            }
            r = await client.get(OZ_FS_URL, params=params)
            data = r.json()
            features = data.get("features", [])
            if features:
                attrs = features[0].get("attributes", {})
                return OpportunityZoneResult(
                    in_oz=True,
                    geoid=str(attrs.get("GEOID10", "")),
                    source="HUD Opportunity Zones FeatureServer (services.arcgis.com)",
                    retrieved=now,
                )
            return OpportunityZoneResult(
                in_oz=False,
                source="HUD Opportunity Zones FeatureServer",
                retrieved=now,
            )
        except Exception as e:
            # Fallback to eGIS AffhtMapService Layer 13
            return await _get_oz_egis(lat, lng)


async def _get_oz_egis(lat: float, lng: float) -> OpportunityZoneResult:
    """Fallback: HUD eGIS AffhtMapService Layer 13 for Opportunity Zones."""
    now = datetime.now(timezone.utc).isoformat()
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            params = {
                "geometry": f'{{"x":{lng},"y":{lat}}}',
                "geometryType": "esriGeometryPoint",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "*",
                "returnGeometry": "false",
                "f": "json",
            }
            r = await client.get(
                f"{EGIS_BASE}/affht/AffhtMapService/MapServer/13/query", params=params
            )
            data = r.json()
            features = data.get("features", [])
            in_oz = len(features) > 0
            geoid = None
            if in_oz:
                geoid = str(features[0].get("attributes", {}).get("GEOID10", ""))
            return OpportunityZoneResult(
                in_oz=in_oz,
                geoid=geoid,
                source="HUD eGIS AffhtMapService Layer 13 (egis.hud.gov) [AT-RISK index]",
                retrieved=now,
            )
        except Exception:
            return OpportunityZoneResult(source="HUD OZ (unavailable)", retrieved=now)


async def _get_lihtc_nearby(lat: float, lng: float) -> LIHTCNearbyResult:
    """Get LIHTC properties within ~0.5 miles."""
    now = datetime.now(timezone.utc).isoformat()
    # ~0.5 miles in degrees (approx)
    delta = 0.0072
    envelope = f'{{"xmin":{lng-delta},"ymin":{lat-delta},"xmax":{lng+delta},"ymax":{lat+delta},"spatialReference":{{"wkid":4326}}}}'

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            params = {
                "geometry": envelope,
                "geometryType": "esriGeometryEnvelope",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "PROJECT_NAME,UNITS_0BDR,UNITS_1BDR,UNITS_2BDR,SCATTERED",
                "returnGeometry": "false",
                "resultRecordCount": "10",
                "f": "json",
            }
            r = await client.get(
                f"{EGIS_BASE}/gotit/LIHTCProperties/MapServer/0/query", params=params
            )
            data = r.json()
            features = data.get("features", [])
            props = [f.get("attributes", {}) for f in features]
            return LIHTCNearbyResult(
                count=len(features),
                properties=props,
                source="HUD LIHTC Properties (egis.hud.gov/gotit/LIHTCProperties/MapServer/0)",
                retrieved=now,
            )
        except Exception as e:
            return LIHTCNearbyResult(
                source=f"HUD LIHTC (error: {str(e)[:50]})", retrieved=now
            )


async def _fetch_hud_user(county_fips: str):
    """Fetch FMR and Income Limits from HUD USER API."""
    headers = {"Authorization": f"Bearer {settings.HUD_API_TOKEN}"}
    entity_id = county_fips + "99999" if len(county_fips) == 5 else county_fips

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            fmr_r = await client.get(
                f"{HUD_USER_BASE}/fmr/data/{entity_id}", headers=headers
            )
            fmr = fmr_r.json() if fmr_r.status_code == 200 else None
        except Exception:
            fmr = None

        try:
            il_r = await client.get(
                f"{HUD_USER_BASE}/il/data/{entity_id}", headers=headers
            )
            income_limits = il_r.json() if il_r.status_code == 200 else None
        except Exception:
            income_limits = None

    return fmr, income_limits
