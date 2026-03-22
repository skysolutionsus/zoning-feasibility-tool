"""
Development Feasibility Model
Pure math — no external API calls.

Calculates:
  - Maximum unit yield given lot size and zoning constraints
  - Parking footprint as percentage of buildable area
  - Cost per unit estimate using regional construction cost constants

Regional cost constants sourced from:
  - RSMeans 2024 City Cost Indexes (public summary data)
  - HUD CPD cost estimates for affordable housing (24 CFR Part 92)

Assumptions are disclosed in every result's methodology_note.
"""
import math
from app.models.schemas import RegulatoryConstraints, FeasibilityModelResult

# ---------------------------------------------------------------------------
# Regional construction cost constants
# ---------------------------------------------------------------------------
# Construction cost per sq ft of gross floor area (mid-rise wood frame, affordable)
CONSTRUCTION_COST_PER_SQFT: dict[str, float] = {
    "DC":      320.0,
    "Chicago": 280.0,
    "Denver":  300.0,
    "default": 290.0,
}

# Surface parking space cost (land + paving, no structured)
PARKING_COST_PER_SPACE: dict[str, float] = {
    "DC":      45_000.0,
    "Chicago": 38_000.0,
    "Denver":  40_000.0,
    "default": 40_000.0,
}

# Average unit size (sq ft gross) for affordable multifamily
AVG_UNIT_SQFT = 850.0

# Surface parking stall footprint (sq ft including drive aisle)
PARKING_STALL_SQFT = 330.0

# Efficiency ratio: net-to-gross (corridors, stairs, mechanical)
BUILDING_EFFICIENCY = 0.82


def calculate_unit_yield(
    lot_sqft: float,
    constraints: RegulatoryConstraints,
) -> dict:
    """
    Estimate maximum unit yield on a lot given zoning constraints.

    Returns raw calculation components used by FeasibilityModelResult.
    """
    parking_min = constraints.parking_min_spaces_per_unit or 0.0
    max_density = constraints.max_density_units_per_acre
    max_far = constraints.max_far
    max_height_ft = constraints.max_height_ft

    # Density cap: convert lot to acres, apply density limit
    if max_density is not None:
        lot_acres = lot_sqft / 43_560.0
        density_capped_units = int(max_density * lot_acres)
    else:
        density_capped_units = 999  # uncapped

    # FAR cap: total buildable floor area
    if max_far is not None:
        max_floor_area_sqft = max_far * lot_sqft
        far_capped_units = int((max_floor_area_sqft * BUILDING_EFFICIENCY) / AVG_UNIT_SQFT)
    else:
        far_capped_units = 999

    # Height cap: rough floors estimate (12 ft per floor)
    if max_height_ft is not None:
        floors = max(1, int(max_height_ft / 12))
        height_capped_floor_area = lot_sqft * 0.70 * floors  # 70% lot coverage assumption
        height_capped_units = int((height_capped_floor_area * BUILDING_EFFICIENCY) / AVG_UNIT_SQFT)
    else:
        height_capped_units = 999

    # Take most restrictive constraint
    max_units = min(density_capped_units, far_capped_units, height_capped_units)
    max_units = max(1, max_units)

    # Parking footprint
    total_parking_spaces = max_units * parking_min
    parking_footprint_sqft = total_parking_spaces * PARKING_STALL_SQFT
    parking_footprint_pct = round((parking_footprint_sqft / lot_sqft) * 100, 1) if lot_sqft > 0 else 0.0
    buildable_area_sqft = max(0.0, lot_sqft - parking_footprint_sqft)

    return {
        "max_units": max_units,
        "buildable_area_sqft": round(buildable_area_sqft, 0),
        "parking_footprint_pct": parking_footprint_pct,
        "total_parking_spaces": total_parking_spaces,
    }


def calculate_model_result(
    lot_sqft: float,
    constraints: RegulatoryConstraints,
    city: str = "default",
) -> FeasibilityModelResult:
    """Full feasibility model result for a jurisdiction."""
    cost_per_sqft = CONSTRUCTION_COST_PER_SQFT.get(city, CONSTRUCTION_COST_PER_SQFT["default"])
    parking_cost = PARKING_COST_PER_SPACE.get(city, PARKING_COST_PER_SPACE["default"])

    calc = calculate_unit_yield(lot_sqft, constraints)
    max_units = calc["max_units"]
    total_parking_spaces = calc["total_parking_spaces"]

    construction_cost = max_units * AVG_UNIT_SQFT * cost_per_sqft
    total_parking_cost = total_parking_spaces * parking_cost
    total_cost = construction_cost + total_parking_cost
    cost_per_unit = total_cost / max_units if max_units > 0 else 0.0

    return FeasibilityModelResult(
        max_units=max_units,
        buildable_area_sqft=calc["buildable_area_sqft"],
        parking_footprint_pct=calc["parking_footprint_pct"],
        cost_per_unit=round(cost_per_unit, 0),
        total_estimated_cost=round(total_cost, 0),
        lot_sqft=lot_sqft,
    )


def simulate_what_if(
    city: str,
    base_constraints: RegulatoryConstraints,
    what_if: dict[str, float],
    lot_sqft: float,
) -> tuple[FeasibilityModelResult, FeasibilityModelResult]:
    """
    Apply what-if overrides and return (base_result, simulated_result).
    Caller computes deltas from the two results.
    """
    from copy import deepcopy

    modified = deepcopy(base_constraints)
    for field, value in what_if.items():
        if hasattr(modified, field):
            setattr(modified, field, value)

    base_result = calculate_model_result(lot_sqft, base_constraints, city)
    sim_result = calculate_model_result(lot_sqft, modified, city)
    return base_result, sim_result


METHODOLOGY_NOTE = (
    "Unit yield calculated from zoning constraints (density cap, FAR cap, height cap — "
    "most restrictive applies). Parking footprint assumes {parking_stall} sq ft per stall "
    "including drive aisle. Construction cost sourced from RSMeans 2024 City Cost Index "
    "(mid-rise wood frame, affordable). Assumes {avg_unit} sq ft avg unit, "
    "{efficiency}% building efficiency, 70% lot coverage. "
    "These are planning-level estimates; actual feasibility requires site-specific analysis."
).format(
    parking_stall=int(PARKING_STALL_SQFT),
    avg_unit=int(AVG_UNIT_SQFT),
    efficiency=int(BUILDING_EFFICIENCY * 100),
)
