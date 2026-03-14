"""
EPA ACRES Brownfields + EJScreen
ACRES: geodata.epa.gov/arcgis/rest/services/OEI/FRS_INTERESTS/MapServer/0
"""
import httpx
from datetime import datetime, timezone
from app.models.schemas import BrownfieldResult

ACRES_URL = "https://geodata.epa.gov/arcgis/rest/services/OEI/FRS_INTERESTS/MapServer/0/query"


async def get_brownfields(lat: float, lng: float, radius_ft: int = 500) -> BrownfieldResult:
    """Query EPA ACRES for brownfield sites within radius_ft feet."""
    now = datetime.now(timezone.utc).isoformat()

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            params = {
                "geometry": f'{{"x":{lng},"y":{lat},"spatialReference":{{"wkid":4326}}}}',
                "geometryType": "esriGeometryPoint",
                "distance": str(radius_ft),
                "units": "esriSRUnit_Foot",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "CITY_NAME,PRIMARY_NAME,LOCATION_ADDRESS,INTEREST_TYPE",
                "returnGeometry": "false",
                "resultRecordCount": "20",
                "f": "json",
            }
            r = await client.get(ACRES_URL, params=params)
            data = r.json()
            features = data.get("features", [])
            sites = [f.get("attributes", {}) for f in features]
            return BrownfieldResult(
                count=len(features),
                sites=sites,
                source="EPA ACRES / FRS_INTERESTS MapServer/0 (geodata.epa.gov)",
                retrieved=now,
            )
        except Exception as e:
            return BrownfieldResult(
                source=f"EPA ACRES (error: {str(e)[:50]})", retrieved=now
            )
