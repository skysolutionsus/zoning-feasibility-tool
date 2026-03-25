"""
Cross-Jurisdiction Comparison Route
POST /api/compare  — compare regulatory environments across DC, Chicago, Denver
POST /api/jurisdictions/{city}/refresh  — force re-extract constraints via Claude
"""
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from app.services.auth_service import get_current_user
from app.models.schemas import (
    ComparisonRequest, ComparisonResponse, JurisdictionAnalysis,
    SourceCitation,
)
from app.services.jurisdiction_data import (
    get_jurisdiction_data, build_regulatory_constraints,
    STALENESS_DAYS,
)
from app.services.impact_score import calculate_ris, assign_peer_ranks
from app.services.feasibility_model import calculate_model_result, METHODOLOGY_NOTE
from app.services.audit_log import log_report
from app.config import settings
import anthropic

logger = logging.getLogger(__name__)
router = APIRouter()

_CITY_URLS_PATH = Path(__file__).parent.parent.parent.parent / "data" / "city_zoning_urls.json"


@router.get("/cities")
async def list_cities():
    """Return sorted list of all known US cities from city_zoning_urls.json."""
    try:
        data = json.loads(_CITY_URLS_PATH.read_text(encoding="utf-8"))
        cities = sorted(data.get("cities", {}).keys())
        return {"cities": cities, "total": len(cities)}
    except Exception:
        return {"cities": [], "total": 0}


async def _ai_comparison_summary(jurisdictions: list[JurisdictionAnalysis]) -> str:
    """Generate a 2-sentence AI summary of the comparison using Claude."""
    if not settings.ANTHROPIC_API_KEY:
        ranked = sorted(jurisdictions, key=lambda j: j.impact_score.total_score, reverse=True)
        winner = ranked[0]
        return (
            f"{winner.city} has the most permissive regulatory environment "
            f"(RIS: {winner.impact_score.total_score:.0f}/100), driven by "
            f"{'no parking minimums' if (winner.constraints.parking_min_spaces_per_unit or 0) == 0 else 'lower parking requirements'} "
            f"and higher density allowances. "
            f"This analysis compares {len(jurisdictions)} jurisdictions across density, height, parking, FAR, and by-right permissions."
        )

    lines = []
    for j in jurisdictions:
        lines.append(
            f"- {j.city} ({j.representative_zone}): RIS {j.impact_score.total_score:.0f}/100 "
            f"[density {j.constraints.max_density_units_per_acre} u/ac, "
            f"height {j.constraints.max_height_ft}ft, "
            f"parking {j.constraints.parking_min_spaces_per_unit} spaces/unit, "
            f"FAR {j.constraints.max_far}]"
        )

    prompt = (
        "You are a housing policy analyst. Write exactly 2 plain sentences summarizing "
        "this cross-jurisdiction regulatory comparison for a federal housing official. "
        "Focus on the most important differentiator and policy implication. "
        "Do NOT use bullet points or markdown.\n\n"
        "Jurisdictions:\n" + "\n".join(lines)
    )

    try:
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        msg = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text.strip()
    except Exception as e:
        logger.warning("compare: AI summary failed: %s", e)
        ranked = sorted(jurisdictions, key=lambda j: j.impact_score.total_score, reverse=True)
        winner = ranked[0]
        return (
            f"{winner.city} has the most permissive regulatory environment (RIS: {winner.impact_score.total_score:.0f}/100). "
            f"Key differentiators: density caps, height limits, and parking minimums vary significantly across jurisdictions."
        )


@router.post("/compare", response_model=ComparisonResponse)
async def run_comparison(
    req: ComparisonRequest,
    _user: str = Depends(get_current_user),
) -> ComparisonResponse:
    """
    Compare regulatory environments across 2-3 jurisdictions for a given project type.
    Returns Regulatory Impact Scores, feasibility models, and extracted constraints.
    """
    now_ts = datetime.now(timezone.utc).isoformat()
    requested = req.jurisdictions
    if not requested:
        raise HTTPException(status_code=422, detail="At least one jurisdiction is required.")

    analyses: list[JurisdictionAnalysis] = []
    sources: list[SourceCitation] = []
    score_map = {}

    for city in requested:
        try:
            entry = get_jurisdiction_data(city)
        except Exception as e:
            logger.error("compare: failed to load %s: %s", city, e)
            raise HTTPException(status_code=503, detail=f"Could not load data for {city}: {e}")

        constraints = build_regulatory_constraints(entry)
        ris = calculate_ris(constraints)
        feasibility = calculate_model_result(req.lot_size_sqft, constraints, city)

        extracted_at = entry.get("extracted_at", "")
        is_stale = False
        if extracted_at:
            from datetime import datetime as dt
            try:
                age_days = (datetime.now(timezone.utc).date() - dt.fromisoformat(extracted_at).date()).days
                is_stale = age_days > STALENESS_DAYS
            except Exception:
                pass

        analysis = JurisdictionAnalysis(
            city=city,
            state=entry.get("state", ""),
            representative_zone=entry.get("representative_zone", ""),
            constraints=constraints,
            impact_score=ris,
            feasibility=feasibility,
            extracted_at=extracted_at,
            is_stale=is_stale,
        )
        analyses.append(analysis)
        score_map[city] = ris

        sources.append(SourceCitation(
            type="zoning_code",
            jurisdiction=city,
            source=f"{city} Zoning Code — {entry.get('representative_zone', '')} district",
            citation=f"AI-extracted from official zoning code",
            version=f"Extracted {extracted_at}",
            retrieved=extracted_at,
            url=entry.get("zoning_code_url") or entry.get("source_url"),
        ))

    # Assign peer ranks after all cities are scored
    assign_peer_ranks(score_map)
    for a in analyses:
        a.impact_score.peer_rank = score_map[a.city].peer_rank

    # Rank cities best → worst
    ranked = sorted(analyses, key=lambda a: a.impact_score.total_score, reverse=True)
    ranked_names = [a.city for a in ranked]

    # AI summary
    ai_summary = await _ai_comparison_summary(ranked)

    response = ComparisonResponse(
        jurisdictions=ranked,
        ranked=ranked_names,
        ai_summary=ai_summary,
        sources=sources,
        generated_at=now_ts,
        methodology_note=METHODOLOGY_NOTE,
    )

    # Audit log
    await log_report({
        "type": "comparison",
        "jurisdictions": ranked_names,
        "project_type": req.project_type.value,
        "unit_count": req.unit_count,
        "generated_at": now_ts,
    })

    return response


@router.post("/jurisdictions/{city}/refresh")
async def refresh_jurisdiction(
    city: str,
    _user: str = Depends(get_current_user),
):
    """Force re-extract zoning constraints for a city via Claude."""
    try:
        entry = get_jurisdiction_data(city, force_refresh=True)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Extraction failed for {city}: {e}")

    return {
        "city": city,
        "extracted_at": entry.get("extracted_at"),
        "representative_zone": entry.get("representative_zone"),
        "model": entry.get("model"),
        "source_url": entry.get("source_url"),
        "message": f"Constraints for {city} refreshed successfully.",
    }
