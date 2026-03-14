"""
Regulatory Conflict Detector
Checks local zoning vs. federal program requirements and flags conflicts.
"""
from typing import List, Optional
from app.models.schemas import RegConflict, FloodZoneResult, ZoningResult, MatchedProgram


# Minimum density units/acre for LIHTC viability (rough rule of thumb)
LIHTC_MIN_DENSITY = 20  # units/acre

# Known height limit by zone code patterns (DC example)
DC_HEIGHT_LIMITS = {
    "R": 40,    # Residential
    "MU-4": 50,
    "MU-5A": 60,
    "MU-5B": 70,
    "MU-6": 90,
    "MU-7": 110,
    "C-1": 40,
    "C-2-A": 50,
    "C-3-A": 65,
}


def detect_conflicts(
    zoning: Optional[ZoningResult],
    flood_zone: FloodZoneResult,
    matched_programs: List[MatchedProgram],
    unit_count: Optional[int],
    ami_targeting: Optional[int],
) -> List[RegConflict]:
    """Detect regulatory conflicts between local and federal requirements."""
    conflicts = []

    # 1. SFHA Flood Zone + HUD Program Funding Conflict
    if flood_zone.sfha:
        hud_programs = [p for p in matched_programs if p.eligible]
        if hud_programs:
            conflicts.append(RegConflict(
                conflict_type="ENVIRONMENTAL_REVIEW_REQUIRED",
                description=(
                    f"Parcel is in FEMA Special Flood Hazard Area (Zone {flood_zone.fld_zone}). "
                    "HUD-funded projects in SFHA require Environmental Review under NEPA "
                    "and flood insurance under the National Flood Insurance Act."
                ),
                local_rule=f"FEMA NFHL Zone {flood_zone.fld_zone} — SFHA designation",
                federal_rule="24 CFR Part 58 Environmental Review + 42 USC 4012a (flood insurance mandate)",
                local_citation=f"FEMA FIRM Panel {flood_zone.firm_panel or 'N/A'}, eff. {flood_zone.effective_date or 'N/A'}",
                federal_citation="24 CFR Part 58.5(b)(1); 42 USC 4012a",
                severity="BLOCKING",
            ))

    # 2. LIHTC Height/Density Conflict (DC example)
    lihtc_eligible = any(
        p.eligible and "LIHTC" in p.name for p in matched_programs
    )
    if zoning and zoning.zone_code and zoning.city == "DC" and lihtc_eligible:
        zone = zoning.zone_code.upper()
        for prefix, limit_ft in DC_HEIGHT_LIMITS.items():
            if zone.startswith(prefix):
                if limit_ft < 50 and unit_count and unit_count > 30:
                    conflicts.append(RegConflict(
                        conflict_type="HEIGHT_DENSITY_CONFLICT",
                        description=(
                            f"Zoning district {zone} limits height to {limit_ft} ft. "
                            f"A {unit_count}-unit project may require greater height to achieve "
                            "LIHTC-viable density. Variance or overlay may be required."
                        ),
                        local_rule=f"DC Zoning {zone} — {limit_ft} ft height limit",
                        federal_rule="LIHTC program viability requires sufficient density (26 USC 42)",
                        local_citation=f"DC Zoning Regs, zone {zone} (retrieved {zoning.retrieved[:10]})",
                        federal_citation="26 USC 42(g)(1); IRS Rev. Proc. 2022-05",
                        severity="WARNING",
                    ))
                break

    # 3. Chicago density/height conflict
    if zoning and zoning.city == "Chicago" and lihtc_eligible:
        zone = (zoning.zone_code or "").upper()
        if zone.startswith("RS") or zone.startswith("RT") or zone.startswith("RM"):
            if unit_count and unit_count > 50:
                conflicts.append(RegConflict(
                    conflict_type="DENSITY_LIMIT_CONFLICT",
                    description=(
                        f"Chicago zone {zone} is residential with density limits. "
                        f"A {unit_count}-unit project may require rezoning or a planned development."
                    ),
                    local_rule=f"Chicago Zoning Ordinance {zone} — density/FAR restriction",
                    federal_rule="LIHTC minimum density for program viability (26 USC 42)",
                    local_citation=f"Chicago Zoning Ordinance Section 17-{zone} (retrieved {(zoning.retrieved or '')[:10]})",
                    federal_citation="26 USC 42(g)(1)",
                    severity="WARNING",
                ))

    # 4. AMI Conflict — local inclusionary vs. federal targeting
    if ami_targeting and ami_targeting > 80:
        home_eligible = any(p.eligible and "HOME" in p.name for p in matched_programs)
        if home_eligible:
            conflicts.append(RegConflict(
                conflict_type="AMI_TARGETING_CONFLICT",
                description=(
                    f"Project targets {ami_targeting}% AMI, but HOME program requires "
                    "at least 90% of assisted units serve households at or below 80% AMI."
                ),
                local_rule=f"Project AMI target: {ami_targeting}%",
                federal_rule="HOME: 90% of units must serve ≤80% AMI (24 CFR 92.252(b))",
                local_citation="Project parameters as submitted",
                federal_citation="24 CFR Part 92.252(b)",
                severity="WARNING",
            ))

    return conflicts
