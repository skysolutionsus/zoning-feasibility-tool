"""
FEMA NFHL ArcGIS REST Service
https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer
Layer 28: Flood Hazard Zones
Layer 3: FIRM Panels
"""
import httpx
from datetime import datetime, timezone
from app.models.schemas import FloodZoneResult

NFHL_BASE = "https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer"

FLOOD_ZONE_RISK = {
    "AE": "HIGH",
    "AO": "HIGH",
    "AH": "HIGH",
    "A": "HIGH",
    "A1-30": "HIGH",
    "VE": "HIGH",
    "V": "HIGH",
    "V1-30": "HIGH",
    "AR": "MODERATE",
    "A99": "MODERATE",
    "X": "MINIMAL",
    "X500": "LOW",
    "D": "UNDETERMINED",
}


async def get_flood_zone(lat: float, lng: float) -> FloodZoneResult:
    """Query FEMA NFHL for flood zone at a point."""
    now = datetime.now(timezone.utc).isoformat()

    async with httpx.AsyncClient(timeout=20.0) as client:
        try:
            params = {
                "geometry": f'{{"x":{lng},"y":{lat}}}',
                "geometryType": "esriGeometryPoint",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "FLD_ZONE,SFHA_TF,ZONE_SUBTY,FIRM_PAN,EFF_DATE",
                "returnGeometry": "false",
                "f": "json",
            }
            r = await client.get(f"{NFHL_BASE}/28/query", params=params)
            data = r.json()
            features = data.get("features", [])

            if not features:
                return FloodZoneResult(
                    fld_zone="X",
                    sfha=False,
                    risk_level="MINIMAL",
                    source="FEMA NFHL Layer 28 (no features at point)",
                    retrieved=now,
                )

            attrs = features[0].get("attributes", {})
            fld_zone = attrs.get("FLD_ZONE") or "X"
            sfha_tf = str(attrs.get("SFHA_TF", "")).upper()
            sfha = sfha_tf in ("T", "TRUE", "1", "YES")
            firm_pan = attrs.get("FIRM_PAN")

            # Parse effective date (milliseconds epoch or string)
            eff_date_raw = attrs.get("EFF_DATE")
            eff_date = None
            if eff_date_raw:
                try:
                    if isinstance(eff_date_raw, (int, float)):
                        eff_date = datetime.fromtimestamp(
                            eff_date_raw / 1000, tz=timezone.utc
                        ).strftime("%Y-%m-%d")
                    else:
                        eff_date = str(eff_date_raw)
                except Exception:
                    eff_date = str(eff_date_raw)

            risk = FLOOD_ZONE_RISK.get(fld_zone, "UNDETERMINED")
            if sfha and risk not in ("HIGH",):
                risk = "HIGH"

            return FloodZoneResult(
                fld_zone=fld_zone,
                sfha=sfha,
                zone_subtype=attrs.get("ZONE_SUBTY"),
                firm_panel=firm_pan,
                effective_date=eff_date,
                source="FEMA NFHL Layer 28 (hazards.fema.gov)",
                retrieved=now,
                risk_level=risk,
            )
        except Exception as e:
            return FloodZoneResult(
                source=f"FEMA NFHL (error: {str(e)[:50]})",
                retrieved=now,
                risk_level="UNKNOWN",
            )
