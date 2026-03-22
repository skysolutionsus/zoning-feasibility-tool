"""
Regulatory Impact Score (RIS) Calculator
Score 0-100: higher = more permissive zoning environment for multifamily housing.

Five equally-weighted components (0-20 each):
  1. Density  — max units per acre
  2. Height   — max height in feet
  3. Parking  — minimum spaces per unit (0 = best)
  4. FAR      — floor area ratio
  5. By-right — multifamily allowed without discretionary review

Methodology version: v1.0 (March 2026)
Scoring breakpoints derived from HUD OHPE "Regulatory Burden" framework
and Harvard JCHS cross-city zoning benchmarking (2023).
"""
from app.models.schemas import RegulatoryConstraints, RegulatoryImpactScore


def _density_score(units_per_acre: float | None) -> float:
    if units_per_acre is None:
        return 5.0  # neutral when unknown
    if units_per_acre >= 60:
        return 20.0
    if units_per_acre >= 40:
        return 15.0
    if units_per_acre >= 25:
        return 10.0
    if units_per_acre >= 15:
        return 5.0
    return 0.0


def _height_score(height_ft: float | None) -> float:
    if height_ft is None:
        return 5.0
    if height_ft >= 100:
        return 20.0
    if height_ft >= 75:
        return 16.0
    if height_ft >= 50:
        return 12.0
    if height_ft >= 40:
        return 6.0
    return 0.0


def _parking_score(spaces_per_unit: float | None) -> float:
    if spaces_per_unit is None:
        return 5.0
    if spaces_per_unit == 0:
        return 20.0
    if spaces_per_unit < 0.5:
        return 15.0
    if spaces_per_unit < 1.0:
        return 10.0
    if spaces_per_unit < 1.5:
        return 5.0
    return 0.0


def _far_score(far: float | None) -> float:
    if far is None:
        return 5.0
    if far >= 5.0:
        return 20.0
    if far >= 3.5:
        return 15.0
    if far >= 2.0:
        return 10.0
    if far >= 1.0:
        return 5.0
    return 0.0


_BY_RIGHT_SCORES = {
    "all": 20.0,
    "most": 15.0,
    "some": 10.0,
    "special_permit": 5.0,
    "prohibited": 0.0,
}


def _by_right_score(by_right: str | None) -> float:
    if by_right is None:
        return 5.0
    return _BY_RIGHT_SCORES.get(by_right.lower(), 5.0)


def calculate_ris(constraints: RegulatoryConstraints) -> RegulatoryImpactScore:
    """Compute Regulatory Impact Score from extracted zoning constraints."""
    d = _density_score(constraints.max_density_units_per_acre)
    h = _height_score(constraints.max_height_ft)
    p = _parking_score(constraints.parking_min_spaces_per_unit)
    f = _far_score(constraints.max_far)
    b = _by_right_score(constraints.by_right_multifamily)
    total = d + h + p + f + b

    return RegulatoryImpactScore(
        total_score=round(total, 1),
        density_score=d,
        height_score=h,
        parking_score=p,
        far_score=f,
        by_right_score=b,
        peer_rank="",  # set by caller after comparing all jurisdictions
        methodology_version="v1.0",
    )


def assign_peer_ranks(scores: dict[str, RegulatoryImpactScore]) -> None:
    """Mutate peer_rank in-place once all cities are scored."""
    if not scores:
        return
    ordered = sorted(scores.items(), key=lambda x: x[1].total_score, reverse=True)
    n = len(ordered)
    for i, (city, score) in enumerate(ordered):
        if n == 1:
            score.peer_rank = "only jurisdiction"
        elif i == 0:
            score.peer_rank = "most permissive"
        elif i == n - 1:
            score.peer_rank = "most restrictive"
        else:
            score.peer_rank = "middle"
