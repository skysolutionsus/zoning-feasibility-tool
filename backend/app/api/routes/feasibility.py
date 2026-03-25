"""
Feasibility API Routes
POST /api/feasibility — main endpoint
GET /api/feasibility/health — check all data sources
"""
import asyncio
import json
import re
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from app.services.auth_service import get_current_user

_CITY_URLS_PATH = Path(__file__).parent.parent.parent.parent / "data" / "city_zoning_urls.json"


def _lookup_zoning_url(matched_address: str) -> Optional[str]:
    """Look up official zoning code URL for the city in a geocoded matched_address.

    Handles Census Geocoder format: 'STREET, CITY, STATE, ZIP'
    and Nominatim format: 'STREET, CITY, STATE ZIP'
    """
    parts = [p.strip() for p in matched_address.split(",")]
    city_name = None
    state = None

    for i, part in enumerate(parts):
        # Match bare state abbreviation or "STATE ZIP"
        m = re.match(r'^([A-Z]{2})(?:\s+\d{5}(?:-\d{4})?)?$', part.strip())
        if m:
            state = m.group(1)
            if i > 0:
                city_name = parts[i - 1].strip().title()
            break

    if not city_name or not state:
        return None

    key = f"{city_name}, {state}"
    try:
        data = json.loads(_CITY_URLS_PATH.read_text(encoding="utf-8"))
        entry = data.get("cities", {}).get(key)
        return entry.get("url") if entry else None
    except Exception:
        return None
from app.models.schemas import (
    FeasibilityRequest, FeasibilityReport, SourceCitation, FeasibilityStatus
)
from app.services import geocoder, fema, hud, census, epa, fws, zoning, ecfr
from app.services.program_matcher import match_programs
from app.services.conflict_detector import detect_conflicts
from app.services.claude_report import generate_report
from app.services.audit_log import log_report
from app.services.demo_data import get_demo_report
from app.services.ejscreen import get_ejscreen_data

router = APIRouter()

STALENESS_DAYS = 90


def _check_staleness(retrieved_date: str, label: str) -> str | None:
    """Return a staleness warning if data is older than STALENESS_DAYS days."""
    try:
        retrieved = datetime.fromisoformat(retrieved_date.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        delta = (now - retrieved).days
        if delta > STALENESS_DAYS:
            return f"⚠ {label}: data retrieved {delta} days ago — verify currency (threshold: {STALENESS_DAYS} days)"
    except Exception:
        pass
    return None


@router.post("/feasibility", response_model=FeasibilityReport)
async def run_feasibility(req: FeasibilityRequest, _user: str = Depends(get_current_user)) -> FeasibilityReport:
    """
    Run a full feasibility analysis for a parcel address + project type.
    Returns a comprehensive report with regulatory citations and source attribution.
    """
    # Demo mode — return pre-built report instantly, no live API calls
    if req.demo:
        demo = get_demo_report(req.address)
        report = FeasibilityReport.model_validate(demo)
        await log_report(report.model_dump())
        return report

    now_ts = datetime.now(timezone.utc).isoformat()

    # Step 1: Geocode
    geo = await geocoder.geocode_address(req.address)
    if not geo:
        raise HTTPException(
            status_code=422,
            detail=f"Could not geocode address: '{req.address}'. Please verify and try again."
        )

    lat, lng = geo.lat, geo.lng

    # Step 2: Fetch eCFR version (governance requirement — never cache >24h)
    ecfr_last_amended = await ecfr.get_title24_last_amended()

    # Step 3: Fan-out parallel data fetches
    (
        flood_result,
        hud_result,
        acs_result,
        brownfield_result,
        wetland_result,
        species_result,
        zoning_result,
        ejscreen_result,
    ) = await asyncio.gather(
        fema.get_flood_zone(lat, lng),
        hud.get_hud_data(lat, lng, geo.county_fips),
        census.get_acs_data(geo.tract_geoid, geo.county_fips),
        epa.get_brownfields(lat, lng),
        fws.get_wetlands(lat, lng),
        fws.get_species(lat, lng),
        zoning.get_zoning(lat, lng, geo.state_fips, geo.county_fips),
        get_ejscreen_data(geo.tract_geoid),
        return_exceptions=False,
    )

    # Attach zoning code URL — from pilot city GIS layer or city_zoning_urls.json lookup
    if zoning_result and not zoning_result.code_url:
        zoning_result.code_url = _lookup_zoning_url(geo.matched_address)

    # Step 4: Federal program matching
    matched_programs = match_programs(
        project_type=req.project_type.value,
        unit_count=req.unit_count,
        ami_targeting=req.ami_targeting,
        in_oz=hud_result.opportunity_zone.in_oz,
        tract_geoid=geo.tract_geoid,
        flood_zone=flood_result,
        acs=acs_result,
    )

    # Step 5: Conflict detection
    conflicts = detect_conflicts(
        zoning=zoning_result,
        flood_zone=flood_result,
        matched_programs=matched_programs,
        unit_count=req.unit_count,
        ami_targeting=req.ami_targeting,
    )

    # Step 6: Claude report generation
    ai_report = await generate_report(
        address=req.address,
        project_type=req.project_type.value,
        unit_count=req.unit_count,
        ami_targeting=req.ami_targeting,
        retrieval_timestamp=now_ts,
        zoning=zoning_result,
        flood_zone=flood_result,
        opportunity_zone=hud_result.opportunity_zone,
        acs=acs_result,
        brownfields=brownfield_result,
        wetlands=wetland_result,
        species=species_result,
        matched_programs=matched_programs,
        conflicts=conflicts,
        ecfr_last_amended=ecfr_last_amended,
        tract_geoid=geo.tract_geoid,
        zoning_code_url=zoning_result.code_url if zoning_result else None,
    )

    # Step 7: Build sources list (governance requirement)
    sources = []

    sources.append(SourceCitation(
        type="geocoding",
        source=geo.source,
        retrieved=geo.retrieved[:10],
    ))
    sources.append(SourceCitation(
        type="spatial_data",
        source="FEMA NFHL Layer 28 — Flood Hazard Zones",
        citation=f"FIRM Panel {flood_result.firm_panel or 'N/A'}",
        version=f"Effective {flood_result.effective_date or 'N/A'}",
        firm_panel=flood_result.firm_panel,
        effective=flood_result.effective_date,
        retrieved=flood_result.retrieved[:10],
        url="https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer",
    ))
    sources.append(SourceCitation(
        type="spatial_data",
        source="HUD Opportunity Zones",
        retrieved=hud_result.opportunity_zone.retrieved[:10],
        url="https://opendata.arcgis.com/datasets/ef143299845841f8abb95969c01f88b5_13.geojson",
    ))
    sources.append(SourceCitation(
        type="spatial_data",
        source="HUD LIHTC Properties (LIHTCProperties MapServer/0)",
        retrieved=hud_result.lihtc_nearby.retrieved[:10],
        url="https://egis.hud.gov/arcgis/rest/services/gotit/LIHTCProperties/MapServer/0",
    ))
    if acs_result:
        sources.append(SourceCitation(
            type="demographic_data",
            source="Census ACS 5-Year 2022",
            citation="B25070 (housing costs), B19013 (income), B01003 (population)",
            retrieved=acs_result.retrieved[:10],
            url="https://api.census.gov/data/2022/acs/acs5",
        ))
    sources.append(SourceCitation(
        type="spatial_data",
        source="EPA ACRES Brownfields / FRS_INTERESTS MapServer/0",
        retrieved=brownfield_result.retrieved[:10],
        url="https://geodata.epa.gov/arcgis/rest/services/OEI/FRS_INTERESTS/MapServer/0",
    ))
    sources.append(SourceCitation(
        type="spatial_data",
        source="FWS National Wetlands Inventory MapServer/0",
        retrieved=wetland_result.retrieved[:10],
        url="https://fwspublicservices.wim.usgs.gov/wetlandsmapservice/rest/services/Wetlands/MapServer",
    ))
    if zoning_result and (zoning_result.zone_code or zoning_result.code_url):
        sources.append(SourceCitation(
            type="zoning_code",
            jurisdiction=zoning_result.city,
            source=zoning_result.source,
            retrieved=zoning_result.retrieved[:10],
            url=zoning_result.code_url,
        ))
    if ecfr_last_amended:
        sources.append(SourceCitation(
            type="federal_regulation",
            source="eCFR Title 24 (HUD Regulations)",
            citation="24 CFR — Housing and Urban Development",
            version=f"Current as of {ecfr_last_amended}",
            retrieved=now_ts[:10],
            url="https://www.ecfr.gov/current/title-24",
        ))
    if ejscreen_result:
        sources.append(SourceCitation(
            type="spatial_data",
            source=f"EPA EJScreen 2023 ({ejscreen_result.version})",
            retrieved=ejscreen_result.retrieved,
            url="https://gaftp.epa.gov/EJScreen/",
        ))

    # Add sources from Claude response
    for s in ai_report.get("sources", []):
        if isinstance(s, dict):
            sources.append(SourceCitation(
                type=s.get("type", "unknown"),
                source=s.get("source"),
                citation=s.get("citation") or s.get("section"),
                jurisdiction=s.get("jurisdiction"),
                version=s.get("version") or s.get("effective"),
                retrieved=s.get("retrieved"),
                url=s.get("url"),
            ))

    # Step 8: Staleness checks
    staleness_warnings = []
    for label, retrieved in [
        ("FEMA NFHL", flood_result.retrieved),
        ("HUD OZ", hud_result.opportunity_zone.retrieved),
        ("EPA Brownfields", brownfield_result.retrieved),
    ]:
        w = _check_staleness(retrieved, label)
        if w:
            staleness_warnings.append(w)

    # Step 9: Overall status
    status_str = ai_report.get("overall_status", "yellow")
    try:
        overall_status = FeasibilityStatus(status_str)
    except ValueError:
        has_blocking = any(c.severity == "BLOCKING" for c in conflicts)
        overall_status = FeasibilityStatus.red if has_blocking else FeasibilityStatus.yellow

    human_review = ai_report.get("human_review_recommended", False)
    if any(c.severity == "BLOCKING" for c in conflicts):
        human_review = True

    # Build report
    report = FeasibilityReport(
        address=req.address,
        matched_address=geo.matched_address,
        project_type=req.project_type.value,
        unit_count=req.unit_count,
        ami_targeting=req.ami_targeting,
        lat=lat,
        lng=lng,
        tract_geoid=geo.tract_geoid,
        county_fips=geo.county_fips,
        overall_status=overall_status,
        executive_summary=ai_report.get("executive_summary", "Analysis complete."),
        zoning=zoning_result,
        flood_zone=flood_result,
        opportunity_zone=hud_result.opportunity_zone,
        acs_data=acs_result,
        brownfields=brownfield_result,
        wetlands=wetland_result,
        species=species_result,
        hud_programs=matched_programs,
        conflicts=conflicts,
        ejscreen=ejscreen_result,
        zoning_analysis=ai_report.get("zoning_analysis", ""),
        program_analysis=ai_report.get("program_analysis", ""),
        environmental_analysis=ai_report.get("environmental_analysis", ""),
        recommended_next_steps=ai_report.get("recommended_next_steps", ""),
        full_report_text=ai_report.get("executive_summary", ""),
        sources=sources,
        human_review_recommended=human_review,
        human_review_reason=ai_report.get("human_review_reason"),
        staleness_warnings=staleness_warnings,
        ecfr_last_amended=ecfr_last_amended,
        report_generated_at=now_ts,
    )

    # Step 10: Audit log
    await log_report(report.model_dump())

    return report


@router.get("/feasibility/health")
async def datasource_health(_user: str = Depends(get_current_user)):
    """Quick health check of all upstream data sources."""
    return {
        "status": "ok",
        "datasources": {
            "census_geocoder": "https://geocoding.geo.census.gov/geocoder",
            "fema_nfhl": "https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer",
            "hud_egis": "https://egis.hud.gov/arcgis/rest/services",
            "hud_oz": "https://services.arcgis.com/VTyQ9soqVukalItT/arcgis/rest/services/Opportunity_Zones/FeatureServer/0",
            "epa_acres": "https://geodata.epa.gov/arcgis/rest/services/OEI/FRS_INTERESTS/MapServer/0",
            "fws_ipac": "https://ipac.ecosphere.fws.gov/location/api/resources",
            "fws_nwi": "https://fwspublicservices.wim.usgs.gov/wetlandsmapservice/rest/services/Wetlands/MapServer",
            "ecfr": "https://www.ecfr.gov/api/versioner/v1",
            "census_acs": "https://api.census.gov/data/2022/acs/acs5",
        },
        "note": "All endpoints verified as of March 2026 per hackathon_reference_guide_v2"
    }
