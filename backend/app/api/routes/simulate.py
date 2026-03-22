"""
What-If Policy Simulation Route
POST /api/simulate  — simulate impact of regulatory changes on a jurisdiction
"""
import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from app.services.auth_service import get_current_user
from app.models.schemas import SimulationRequest, SimulationResult
from app.services.jurisdiction_data import (
    get_jurisdiction_data, build_regulatory_constraints,
)
from app.services.impact_score import calculate_ris
from app.services.feasibility_model import simulate_what_if, METHODOLOGY_NOTE
from app.services.audit_log import log_report

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/simulate", response_model=SimulationResult)
async def run_simulation(
    req: SimulationRequest,
    _user: str = Depends(get_current_user),
) -> SimulationResult:
    """
    Simulate the impact of changing one or more regulatory variables in a jurisdiction.

    Example: set parking_min_spaces_per_unit=0.0 to model elimination of parking minimums.
    Returns before/after unit count, cost per unit, and Regulatory Impact Score delta.
    """
    city = req.jurisdiction

    # Load base constraints from cache
    try:
        entry = get_jurisdiction_data(city)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Could not load data for {city}: {e}")

    base_constraints = build_regulatory_constraints(entry)

    # Validate what_if fields
    valid_fields = {
        "max_height_ft", "max_density_units_per_acre",
        "parking_min_spaces_per_unit", "max_far", "setback_ft",
    }
    invalid = set(req.what_if.keys()) - valid_fields
    if invalid:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid simulation fields: {invalid}. Valid: {valid_fields}",
        )

    # Run feasibility simulation
    base_result, sim_result = simulate_what_if(
        city=city,
        base_constraints=base_constraints,
        what_if=req.what_if,
        lot_sqft=req.lot_size_sqft,
    )

    # RIS delta: recalculate both
    from copy import deepcopy
    from app.models.schemas import RegulatoryConstraints
    modified_constraints = deepcopy(base_constraints)
    for field, value in req.what_if.items():
        setattr(modified_constraints, field, value)

    base_ris = calculate_ris(base_constraints)
    sim_ris = calculate_ris(modified_constraints)

    unit_delta = sim_result.max_units - base_result.max_units
    unit_delta_pct = (
        round((unit_delta / base_result.max_units) * 100, 1)
        if base_result.max_units > 0 else 0.0
    )
    cost_delta_per_unit = sim_result.cost_per_unit - base_result.cost_per_unit
    ris_delta = round(sim_ris.total_score - base_ris.total_score, 1)

    # Build human-readable changes description
    changes_applied = {}
    for field, new_val in req.what_if.items():
        old_val = getattr(base_constraints, field, None)
        changes_applied[field] = {"from": old_val, "to": new_val}

    result = SimulationResult(
        jurisdiction=city,
        base=base_result,
        simulated=sim_result,
        unit_delta=unit_delta,
        unit_delta_pct=unit_delta_pct,
        cost_delta_per_unit=round(cost_delta_per_unit, 0),
        ris_delta=ris_delta,
        changes_applied=changes_applied,
        methodology_note=METHODOLOGY_NOTE,
    )

    # Audit log
    now_ts = datetime.now(timezone.utc).isoformat()
    await log_report({
        "type": "simulation",
        "jurisdiction": city,
        "what_if": req.what_if,
        "unit_delta": unit_delta,
        "cost_delta_per_unit": cost_delta_per_unit,
        "ris_delta": ris_delta,
        "generated_at": now_ts,
    })

    return result
