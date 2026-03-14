"""
City Zoning GIS Layers
DC: maps2.dcgis.dc.gov/dcgis/rest/services/DCOZ/Zoning/MapServer
Chicago: gisapps.cityofchicago.org/arcgis/rest/services/ExternalApps/Zoning/MapServer
Denver: services1.arcgis.com/zdMNkQGfFv9Mkpkf/arcgis/rest/services/Zoning/FeatureServer/0
"""
import httpx
from datetime import datetime, timezone
from typing import Optional
from app.models.schemas import ZoningResult

ZONING_LAYERS = {
    "DC": {
        "url": "https://maps2.dcgis.dc.gov/dcgis/rest/services/DCOZ/Zoning/MapServer/0/query",
        "zone_field": "ZONING_LABEL",
        "desc_field": "ZONE_DESCRIPTION",
        "source": "DC Office of Zoning GIS (maps2.dcgis.dc.gov/dcgis/DCOZ/Zoning/MapServer)",
        "code_url": "https://dcoz.dc.gov/page/zoning-regulations",
    },
    "Chicago": {
        "url": "https://gisapps.cityofchicago.org/arcgis/rest/services/ExternalApps/Zoning/MapServer/1/query",
        "zone_field": "ZONE_TYPE",
        "desc_field": "ZONE_CLASS",
        "source": "Chicago Zoning GIS (gisapps.cityofchicago.org) [AT-RISK: verify Layer 1]",
        "code_url": "https://www.chicago.gov/city/en/depts/dcd/supp_info/chicago_zoning_ordinance.html",
    },
    "Denver": {
        "url": "https://services1.arcgis.com/zdMNkQGfFv9Mkpkf/arcgis/rest/services/Zoning/FeatureServer/0/query",
        "zone_field": "ZONE_DIST",
        "desc_field": "ZONE_DESC",
        "source": "Denver Zoning GIS (services1.arcgis.com) [AT-RISK: org-hosted]",
        "code_url": "https://denvergov.org/Denver-Zoning-Code",
    },
}

# State FIPS to city mapping (simplified for pilot cities)
FIPS_TO_CITY = {
    "11": "DC",     # Washington DC
    "17": "Chicago", # Illinois (Chicago)
    "08": "Denver",  # Colorado (Denver)
}

# Approx bounding boxes for pilot cities
CITY_BOUNDS = {
    "DC": {"min_lat": 38.79, "max_lat": 38.99, "min_lng": -77.12, "max_lng": -76.91},
    "Chicago": {"min_lat": 41.64, "max_lat": 42.02, "min_lng": -87.94, "max_lng": -87.52},
    "Denver": {"min_lat": 39.61, "max_lat": 39.91, "min_lng": -105.11, "max_lng": -104.60},
}


def _detect_city(lat: float, lng: float, state_fips: Optional[str] = None) -> Optional[str]:
    """Detect which pilot city a point is in."""
    for city, bounds in CITY_BOUNDS.items():
        if (
            bounds["min_lat"] <= lat <= bounds["max_lat"]
            and bounds["min_lng"] <= lng <= bounds["max_lng"]
        ):
            return city
    if state_fips == "11":
        return "DC"
    return None


async def get_zoning(lat: float, lng: float, state_fips: Optional[str] = None) -> Optional[ZoningResult]:
    """Query city zoning GIS for the given point."""
    now = datetime.now(timezone.utc).isoformat()
    city = _detect_city(lat, lng, state_fips)

    if not city:
        return ZoningResult(
            city=None,
            source="Zoning GIS (city not in pilot: DC, Chicago, Denver)",
            retrieved=now,
        )

    layer = ZONING_LAYERS[city]

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            params = {
                "geometry": f'{{"x":{lng},"y":{lat},"spatialReference":{{"wkid":4326}}}}',
                "geometryType": "esriGeometryPoint",
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "*",
                "returnGeometry": "false",
                "f": "json",
            }
            r = await client.get(layer["url"], params=params)
            data = r.json()
            features = data.get("features", [])

            if not features:
                return ZoningResult(
                    city=city,
                    source=layer["source"],
                    retrieved=now,
                )

            attrs = features[0].get("attributes", {})
            zone_code = attrs.get(layer["zone_field"]) or attrs.get("ZONE_LABEL") or attrs.get("ZONE_TYPE")
            zone_desc = attrs.get(layer["desc_field"]) or attrs.get("ZONE_DESCRIPTION") or ""

            # Try to find any zone-related field
            if not zone_code:
                for k, v in attrs.items():
                    if "ZONE" in k.upper() and v:
                        zone_code = str(v)
                        break

            return ZoningResult(
                zone_code=str(zone_code) if zone_code else None,
                zone_description=str(zone_desc) if zone_desc else None,
                city=city,
                zoning_code_date=now[:10],
                source=layer["source"],
                retrieved=now,
                raw_data=attrs,
            )
        except Exception as e:
            return ZoningResult(
                city=city,
                source=f"{layer['source']} (error: {str(e)[:50]})",
                retrieved=now,
            )
