"""
Federal Housing Program Matcher
Rule-based engine: project type + location + income targets → eligible HUD programs
"""
from typing import List, Optional
from app.models.schemas import MatchedProgram, FloodZoneResult, OpportunityZoneResult, ACSDataResult


PROGRAMS = [
    {
        "name": "LIHTC (Low-Income Housing Tax Credit)",
        "type": "Tax credit (state-allocated via IRS/HFAs)",
        "cfr_citation": "26 USC 42 (IRS)",
        "url": "https://huduser.gov/portal/datasets/lihtc.html",
        "min_units": 4,
        "max_ami": 60,
        "requires_multifamily": True,
    },
    {
        "name": "HOME Investment Partnerships",
        "type": "Formula grant (via PJ/local government)",
        "cfr_citation": "24 CFR Part 92",
        "url": "https://hud.gov/program_offices/comm_planning/home",
        "min_units": 1,
        "max_ami": 80,
        "requires_multifamily": False,
    },
    {
        "name": "CDBG (Community Development Block Grant)",
        "type": "Flexible block grant",
        "cfr_citation": "24 CFR Part 570",
        "url": "https://hud.gov/program_offices/comm_planning/cdbg",
        "min_units": 1,
        "max_ami": 80,
        "requires_multifamily": False,
        "lmi_requirement": True,
    },
    {
        "name": "HUD 221(d)(4) FHA Mortgage Insurance",
        "type": "FHA mortgage insurance (new construction / sub. rehab)",
        "cfr_citation": "24 CFR Part 200",
        "url": "https://hud.gov/program_offices/housing/mfh/progdesc/insured221d",
        "min_units": 5,
        "max_ami": 120,
        "requires_multifamily": True,
        "new_construction": True,
    },
    {
        "name": "HUD 223(f) FHA Refi/Acquisition Insurance",
        "type": "FHA mortgage insurance (acquisition/refinance)",
        "cfr_citation": "24 CFR Part 207",
        "url": "https://hud.gov/program_offices/housing/mfh/progdesc/purrefi223f",
        "min_units": 3,
        "max_ami": 120,
        "requires_multifamily": True,
        "rehab_only": True,
    },
    {
        "name": "NHTF (National Housing Trust Fund)",
        "type": "Formula grant (extremely low income)",
        "cfr_citation": "24 CFR Part 93",
        "url": "https://hudexchange.info/programs/htf/",
        "min_units": 1,
        "max_ami": 30,
        "requires_multifamily": False,
    },
    {
        "name": "Section 8 / Housing Choice Voucher",
        "type": "Project-based rental vouchers",
        "cfr_citation": "24 CFR Part 982",
        "url": "https://hud.gov/topics/housing_choice_voucher_program_section_8",
        "min_units": 1,
        "max_ami": 50,
        "requires_multifamily": False,
    },
    {
        "name": "RAD (Rental Assistance Demonstration)",
        "type": "Conversion of public housing to project-based assistance",
        "cfr_citation": "24 CFR Part 983",
        "url": "https://hud.gov/program_offices/public_indian_housing/programs/ph/RAD",
        "min_units": 5,
        "max_ami": 80,
        "requires_multifamily": True,
        "rehab_only": True,
    },
    {
        "name": "HOPWA (Housing Opportunities for Persons with AIDS)",
        "type": "Formula grant — HIV/AIDS supportive housing",
        "cfr_citation": "24 CFR Part 574",
        "url": "https://hud.gov/program_offices/comm_planning/hopwa",
        "min_units": 1,
        "max_ami": 80,
        "requires_multifamily": False,
        "special_population": "HIV/AIDS",
    },
]

MULTIFAMILY_TYPES = {
    "affordable_multifamily", "market_rate_multifamily", "mixed_use", "mixed_income"
}
REHAB_TYPES = {"rehab"}
NEW_CONSTRUCTION_TYPES = {
    "affordable_multifamily", "market_rate_multifamily", "mixed_use", "mixed_income"
}


def match_programs(
    project_type: str,
    unit_count: Optional[int],
    ami_targeting: Optional[int],
    in_oz: bool,
    tract_geoid: Optional[str],
    flood_zone: Optional[FloodZoneResult],
    acs: Optional[ACSDataResult],
) -> List[MatchedProgram]:
    """Match a project to eligible federal housing programs."""
    results = []
    is_multifamily = project_type in MULTIFAMILY_TYPES
    is_rehab = project_type in REHAB_TYPES
    effective_ami = ami_targeting or 60  # Default assumption
    units = unit_count or 20

    for prog in PROGRAMS:
        eligible = True
        notes_parts = []

        # Unit count check
        min_units = prog.get("min_units", 1)
        if units < min_units:
            eligible = False
            notes_parts.append(f"Requires ≥{min_units} units (proposed: {units})")

        # Multifamily requirement
        if prog.get("requires_multifamily") and not is_multifamily:
            eligible = False
            notes_parts.append("Requires multifamily project type")

        # AMI targeting
        max_ami = prog.get("max_ami", 120)
        if effective_ami > max_ami:
            eligible = False
            notes_parts.append(f"Requires ≤{max_ami}% AMI targeting (project: {effective_ami}%)")

        # New construction vs rehab
        if prog.get("rehab_only") and not is_rehab:
            eligible = False
            notes_parts.append("Requires rehabilitation of existing structure (223(f)) or conversion (RAD)")

        # Positive notes
        if eligible:
            if in_oz and prog["name"] == "LIHTC (Low-Income Housing Tax Credit)":
                notes_parts.append("Opportunity Zone may enable OZ tax deferral stacking with LIHTC")
            if effective_ami <= max_ami:
                notes_parts.append(f"Income targeting ({effective_ami}% AMI) meets program threshold")
            if prog.get("lmi_requirement"):
                notes_parts.append("≥70% of beneficiaries must be LMI persons (24 CFR 570.208)")
            if prog.get("special_population"):
                notes_parts.append(f"Specifically designed for {prog['special_population']} households")

        # Flood zone caveat
        if flood_zone and flood_zone.sfha and eligible:
            notes_parts.append(
                "⚠ SFHA location requires 24 CFR Part 58 environmental review before HUD financing"
            )

        if not notes_parts:
            notes_parts = ["Appears eligible based on project parameters"]

        results.append(
            MatchedProgram(
                name=prog["name"],
                type=prog["type"],
                eligible=eligible,
                eligibility_notes=" | ".join(notes_parts),
                cfr_citation=prog["cfr_citation"],
                url=prog["url"],
                confidence="HIGH" if eligible else "LOW",
            )
        )

    return results
