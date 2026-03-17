"""
FWS IPaC API (endangered species) + National Wetlands Inventory
IPaC: ipac.ecosphere.fws.gov/location/api/resources
NWI: fwspublicservices.wim.usgs.gov/wetlandsmapservice/rest/services/Wetlands/MapServer/0
"""
import httpx
import asyncio
from datetime import datetime, timezone
from app.models.schemas import SpeciesResult, WetlandResult

IPAC_URL = "https://ipac.ecosphere.fws.gov/location/api/resources"
NWI_URL = "https://fwspublicservices.wim.usgs.gov/wetlandsmapservice/rest/services/Wetlands/MapServer/0/query"


async def get_species(lat: float, lng: float) -> SpeciesResult:
    """Query FWS IPaC for species of concern at a point."""
    now = datetime.now(timezone.utc).isoformat()
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            body = {"type": "Point", "coordinates": [lng, lat]}
            r = await client.post(
                IPAC_URL, json=body,
                headers={"Accept": "application/json", "Content-Type": "application/json"},
            )
            if r.status_code == 406:
                # IPaC sometimes rejects the GeoJSON body format; retry with
                # a form-encoded lat/lng query param fallback.
                r = await client.get(
                    IPAC_URL,
                    params={"latitude": lat, "longitude": lng},
                    headers={"Accept": "application/json"},
                )
            data = r.json()

            species_list = []
            # IPaC returns a dict with various resource types
            for key in ("species", "resources"):
                items = data.get(key, [])
                if isinstance(items, list):
                    for item in items:
                        name = item.get("commonName") or item.get("name") or item.get("scientificName")
                        if name:
                            species_list.append(name)

            # Also check top-level list if direct array
            if isinstance(data, list):
                for item in data:
                    name = item.get("commonName") or item.get("name")
                    if name:
                        species_list.append(name)

            return SpeciesResult(
                present=len(species_list) > 0,
                species_count=len(species_list),
                species=species_list[:10],
                source="FWS IPaC Location API (ipac.ecosphere.fws.gov)",
                retrieved=now,
            )
        except Exception as e:
            return SpeciesResult(
                source=f"FWS IPaC (error: {str(e)[:50]})", retrieved=now
            )


async def get_wetlands(lat: float, lng: float) -> WetlandResult:
    """Query NWI for wetlands at a point."""
    now = datetime.now(timezone.utc).isoformat()
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            params = {
                "geometry": f'{{"x":{lng},"y":{lat},"spatialReference":{{"wkid":4326}}}}',
                "geometryType": "esriGeometryPoint",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "WETLAND_TYPE,ACRES",
                "returnGeometry": "false",
                "f": "json",
            }
            r = await client.get(NWI_URL, params=params)
            data = r.json()
            features = data.get("features", [])
            types = [f.get("attributes", {}).get("WETLAND_TYPE", "") for f in features]
            types = [t for t in types if t]

            return WetlandResult(
                present=len(features) > 0,
                types=list(set(types)),
                source="FWS National Wetlands Inventory MapServer/0 (fwspublicservices.wim.usgs.gov)",
                retrieved=now,
            )
        except Exception as e:
            return WetlandResult(
                source=f"FWS NWI (error: {str(e)[:50]})", retrieved=now
            )
