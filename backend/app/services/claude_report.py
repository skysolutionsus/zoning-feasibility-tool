"""
Claude API Integration — Report Generation
Model: claude-sonnet-4-6
Governance-compliant: requires sources block, conflict flags, research-only framing.
"""
import json
import logging
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from app.config import settings
from app.services import ai_client

logger = logging.getLogger(__name__)
from app.models.schemas import (
    FeasibilityStatus, ZoningResult, FloodZoneResult,
    OpportunityZoneResult, ACSDataResult, BrownfieldResult,
    WetlandResult, SpeciesResult, MatchedProgram, RegConflict, SourceCitation
)

SYSTEM_PROMPT = """You are a HUD housing feasibility analyst. Generate a structured feasibility report based on the data provided.

CRITICAL REQUIREMENTS (federal governance standards):
1. Cite every finding with the specific regulation section, CFR citation, or dataset name and version.
2. Flag regulatory conflicts explicitly with BOTH conflicting citations.
3. If a rule is ambiguous or multiple provisions could apply, say "Human Review Recommended" and explain the ambiguity.
4. Include a "sources" JSON block at the end listing all regulatory references used, each with type, citation, and version/date.
5. You are a research assistant, not a legal authority. Never state conclusions as definitive legal determinations.
6. Every number, zone code, and flag must cite its source dataset.

Format your response as JSON with these exact keys. ALL narrative fields MUST be plain text strings (no nested objects or arrays):
{
  "executive_summary": "2-3 sentence plain-English summary of overall feasibility",
  "overall_status": "green|yellow|red",
  "zoning_analysis": "Plain text string — detailed zoning analysis with citations",
  "program_analysis": "Plain text string — federal program eligibility analysis with CFR citations",
  "environmental_analysis": "Plain text string — environmental risk analysis with dataset citations",
  "recommended_next_steps": "Plain text string — numbered list of recommended actions, e.g. 1. Do X. 2. Do Y.",
  "human_review_recommended": true|false,
  "human_review_reason": "Plain text string explaining why human review is needed, or null",
  "sources": [
    {"type": "zoning_code", "jurisdiction": "DC", "section": "Art. 3, Sec. 301", "retrieved": "YYYY-MM-DD"},
    {"type": "federal_regulation", "citation": "24 CFR Part 92.205", "version": "current as of YYYY-MM-DD"},
    {"type": "spatial_data", "source": "FEMA NFHL Layer 28", "firm_panel": "11001C0039F", "effective": "YYYY-MM-DD", "retrieved": "YYYY-MM-DD"}
  ]
}"""


def _build_user_prompt(
    address: str,
    project_type: str,
    unit_count: Optional[int],
    ami_targeting: Optional[int],
    retrieval_timestamp: str,
    zoning: Optional[ZoningResult],
    flood_zone: FloodZoneResult,
    opportunity_zone: OpportunityZoneResult,
    acs: Optional[ACSDataResult],
    brownfields: BrownfieldResult,
    wetlands: WetlandResult,
    species: SpeciesResult,
    matched_programs: List[MatchedProgram],
    conflicts: List[RegConflict],
    ecfr_last_amended: Optional[str],
    tract_geoid: Optional[str],
    zoning_code_url: Optional[str] = None,
) -> str:
    eligible = [p for p in matched_programs if p.eligible]
    ineligible = [p for p in matched_programs if not p.eligible]

    oz_text = "YES — Opportunity Zone" if opportunity_zone.in_oz else "NO"
    if opportunity_zone.in_oz and opportunity_zone.geoid:
        oz_text += f" (GEOID: {opportunity_zone.geoid})"

    ami_text = f"{ami_targeting}% AMI" if ami_targeting else "Not specified (assume 60% AMI)"
    units_text = str(unit_count) if unit_count else "Not specified"

    zone_text = "Unknown"
    if zoning_code_url:
        zone_text = f"Unknown — verify at official zoning code: {zoning_code_url}"
    else:
        zone_text = "Not available (city not in pilot; consult local planning department)"
    zone_date = "N/A"
    if zoning and zoning.zone_code:
        zone_text = f"{zoning.zone_code}"
        if zoning.zone_description:
            zone_text += f" — {zoning.zone_description}"
        zone_date = zoning.zoning_code_date or retrieval_timestamp[:10]

    flood_text = f"Zone {flood_zone.fld_zone} | In SFHA: {flood_zone.sfha} | FIRM Panel: {flood_zone.firm_panel or 'N/A'} | Effective: {flood_zone.effective_date or 'N/A'}"

    acs_text = "ACS data not available"
    if acs:
        acs_text = (
            f"Median Income: ${acs.median_income:,.0f}" if acs.median_income else "Median Income: N/A"
        )
        if acs.cost_burden_pct:
            acs_text += f" | Cost-Burdened Renters: {acs.cost_burden_pct}%"
        if acs.median_rent:
            acs_text += f" | Median Rent: ${acs.median_rent:,.0f}"

    eligible_programs = "\n".join(
        f"  - {p.name} ({p.cfr_citation}): {p.eligibility_notes}" for p in eligible
    ) or "  None identified"

    ineligible_programs = "\n".join(
        f"  - {p.name}: {p.eligibility_notes}" for p in ineligible
    ) or "  None"

    conflict_text = "\n".join(
        f"  [{c.severity}] {c.conflict_type}: {c.description}\n"
        f"    Local: {c.local_citation}\n"
        f"    Federal: {c.federal_citation}"
        for c in conflicts
    ) or "  No conflicts detected"

    return f"""Address: {address}  |  Project Type: {project_type}
Units: {units_text}  |  AMI Targeting: {ami_text}
Census Tract GEOID: {tract_geoid or "Unknown"}

GEOSPATIAL DATA (retrieved {retrieval_timestamp}):
- Zoning District: {zone_text}
- Zoning Code Date: {zone_date}
- Flood Zone: {flood_text}
- Flood Risk Level: {flood_zone.risk_level}
- Opportunity Zone: {oz_text}
- Demographics: {acs_text}
- Brownfields within 500ft: {brownfields.count} (Source: {brownfields.source})
- Wetlands Present: {wetlands.present} — Types: {', '.join(wetlands.types) or 'None'} (Source: {wetlands.source})
- Endangered Species: {species.present} — {species.species_count} species of concern (Source: {species.source})

FEDERAL REGULATION VERSION:
- eCFR Title 24 (HUD), current as of: {ecfr_last_amended or "unknown — check ecfr.gov"}

ELIGIBLE FEDERAL PROGRAMS:
{eligible_programs}

INELIGIBLE / CONDITIONAL PROGRAMS:
{ineligible_programs}

REGULATORY CONFLICTS DETECTED:
{conflict_text}

Generate a comprehensive feasibility report following the JSON format specified in your system prompt. Be specific about sources and citations. Use "Human Review Recommended" for any ambiguity."""


async def generate_report(
    address: str,
    project_type: str,
    unit_count: Optional[int],
    ami_targeting: Optional[int],
    retrieval_timestamp: str,
    zoning: Optional[ZoningResult],
    flood_zone: FloodZoneResult,
    opportunity_zone: OpportunityZoneResult,
    acs: Optional[ACSDataResult],
    brownfields: BrownfieldResult,
    wetlands: WetlandResult,
    species: SpeciesResult,
    matched_programs: List[MatchedProgram],
    conflicts: List[RegConflict],
    ecfr_last_amended: Optional[str],
    tract_geoid: Optional[str],
    zoning_code_url: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate feasibility report using Claude API."""

    user_prompt = _build_user_prompt(
        address=address,
        project_type=project_type,
        unit_count=unit_count,
        ami_targeting=ami_targeting,
        retrieval_timestamp=retrieval_timestamp,
        zoning=zoning,
        flood_zone=flood_zone,
        opportunity_zone=opportunity_zone,
        acs=acs,
        brownfields=brownfields,
        wetlands=wetlands,
        species=species,
        matched_programs=matched_programs,
        conflicts=conflicts,
        ecfr_last_amended=ecfr_last_amended,
        tract_geoid=tract_geoid,
        zoning_code_url=zoning_code_url,
    )

    if not ai_client.has_api_key():
        logger.warning("generate_report: no AI API key configured — using fallback")
        return _fallback_report(conflicts, matched_programs, flood_zone, opportunity_zone)

    raw_text = ""

    try:
        logger.info("generate_report: calling AI provider=%s model=fast", settings.AI_PROVIDER)
        raw_text = ai_client.complete(
            user_prompt=user_prompt,
            system_prompt=SYSTEM_PROMPT,
            model_hint="fast",
            max_tokens=8192,
        )
        logger.info("generate_report: response received (first 300 chars): %s", raw_text[:300])

        # Parse JSON response — try markdown code block first, then bare JSON
        parse_text = raw_text
        if "```json" in parse_text:
            parse_text = parse_text.split("```json")[1].split("```")[0].strip()
        elif "```" in parse_text:
            parse_text = parse_text.split("```")[1].split("```")[0].strip()

        result = json.loads(parse_text)
        logger.info("generate_report: JSON parsed successfully, status=%s", result.get("overall_status"))
        # Coerce structured fields to strings — Haiku sometimes returns nested
        # objects/lists when the schema expects plain text paragraphs.
        for field in ("zoning_analysis", "program_analysis", "environmental_analysis", "recommended_next_steps"):
            val = result.get(field)
            if val is not None and not isinstance(val, str):
                if isinstance(val, list):
                    result[field] = "\n".join(
                        f"{i+1}. {item}" if not str(item).startswith(str(i+1)) else str(item)
                        for i, item in enumerate(val)
                    )
                elif isinstance(val, dict):
                    result[field] = "\n".join(f"**{k}**: {v}" for k, v in val.items())
                else:
                    result[field] = str(val)
                logger.info("generate_report: coerced %s from %s to string", field, type(val).__name__)
        return result
    except json.JSONDecodeError as e:
        logger.warning("generate_report: JSON decode failed (%s), trying regex extraction. raw[:500]=%s", e, raw_text[:500])
        import re
        match = re.search(r'\{.*\}', raw_text, re.DOTALL)
        if match:
            try:
                result = json.loads(match.group())
                logger.info("generate_report: regex extraction succeeded")
                return result
            except Exception as e2:
                logger.warning("generate_report: regex extraction also failed: %s", e2)
        return _fallback_report(conflicts, matched_programs, flood_zone, opportunity_zone, raw_text[:200])
    except Exception as e:
        logger.error("generate_report: unexpected error: %s", e)
        return _fallback_report(conflicts, matched_programs, flood_zone, opportunity_zone, str(e))


def _fallback_report(
    conflicts, matched_programs, flood_zone, opportunity_zone, error_text=None
) -> Dict[str, Any]:
    """Fallback report when Claude API is unavailable."""
    has_blocking = any(c.severity == "BLOCKING" for c in conflicts)
    has_warnings = any(c.severity == "WARNING" for c in conflicts)
    eligible_count = sum(1 for p in matched_programs if p.eligible)

    if has_blocking or flood_zone.sfha:
        status = "red"
        summary = (
            "This parcel has significant regulatory barriers. "
            "A FEMA Special Flood Hazard Area designation triggers mandatory flood insurance "
            "and HUD environmental review requirements (24 CFR Part 58). "
            "Human review recommended before proceeding."
        )
    elif has_warnings or (eligible_count < 2):
        status = "yellow"
        summary = (
            f"This parcel shows conditional feasibility with {eligible_count} potentially eligible "
            "federal programs, but regulatory conflicts or ambiguities require attention. "
            "Review the conflict flags below before proceeding."
        )
    else:
        status = "green"
        summary = (
            f"This parcel appears feasible for the proposed development. "
            f"{eligible_count} federal programs may apply. "
            f"{'Located in an Opportunity Zone, enabling potential OZ tax deferral stacking. ' if opportunity_zone.in_oz else ''}"
            "No blocking regulatory conflicts detected."
        )

    sources = [
        {"type": "spatial_data", "source": "FEMA NFHL Layer 28", "retrieved": flood_zone.retrieved[:10]},
        {"type": "spatial_data", "source": "HUD Opportunity Zones FeatureServer", "retrieved": opportunity_zone.retrieved[:10]},
    ]

    return {
        "executive_summary": summary,
        "overall_status": status,
        "zoning_analysis": "Zoning analysis requires AI API access. Please configure ANTHROPIC_API_KEY or OPENAI_API_KEY.",
        "program_analysis": f"{eligible_count} programs identified as potentially eligible. See program list for details.",
        "environmental_analysis": f"Flood zone: {flood_zone.fld_zone} (Risk: {flood_zone.risk_level}). See environmental flags for full analysis.",
        "recommended_next_steps": "1. Configure AI_PROVIDER and API key (ANTHROPIC_API_KEY or OPENAI_API_KEY).\n2. Review conflict flags.\n3. Consult a licensed attorney for legal interpretation.",
        "human_review_recommended": has_blocking or has_warnings,
        "human_review_reason": error_text if error_text else (
            "Regulatory conflicts detected — human review required" if has_blocking else None
        ),
        "sources": sources,
    }
