"""
Pre-built demo reports for hackathon presentation.
Returns instantly when demo=True — bypasses all live API calls.

Three scenarios:
  GREEN  — 1200 4th St SW Washington DC 20024   (OZ + LIHTC, no conflicts)
  YELLOW — 3600 S Michigan Ave Chicago IL 60653  (density conflict warning)
  RED    — 1900 19th St SE Washington DC 20020   (SFHA flood zone, BLOCKING)
"""
from datetime import datetime, timezone
from typing import Dict, Any

TODAY = datetime.now(timezone.utc).date().isoformat()
ECFR_DATE = datetime.now(timezone.utc).date().isoformat()

_COMMON_SOURCES_SUFFIX = [
    {
        "type": "spatial_data",
        "source": "EPA ACRES Brownfields / FRS_INTERESTS MapServer/0",
        "retrieved": TODAY,
        "url": "https://geodata.epa.gov/arcgis/rest/services/OEI/FRS_INTERESTS/MapServer/0",
    },
    {
        "type": "spatial_data",
        "source": "FWS National Wetlands Inventory MapServer/0",
        "retrieved": TODAY,
        "url": "https://fwspublicservices.wim.usgs.gov/wetlandsmapservice/rest/services/Wetlands/MapServer",
    },
    {
        "type": "federal_regulation",
        "source": "eCFR Title 24 (HUD Regulations)",
        "citation": "24 CFR — Housing and Urban Development",
        "version": f"Current as of {ECFR_DATE}",
        "retrieved": TODAY,
        "url": "https://www.ecfr.gov/current/title-24",
    },
    {
        "type": "spatial_data",
        "source": "EPA EJScreen 2023 (bundled sample)",
        "retrieved": TODAY,
        "url": "https://gaftp.epa.gov/EJScreen/",
    },
]

_LIHTC_PROGRAM = {
    "name": "LIHTC (Low-Income Housing Tax Credit)",
    "type": "Tax Credit (State-Allocated)",
    "eligible": True,
    "eligibility_notes": (
        "60% AMI targeting satisfies income test under 26 USC 42(g)(1). "
        "Opportunity Zone location enables LIHTC + OZ tax credit stacking."
    ),
    "cfr_citation": "26 USC 42",
    "url": "https://huduser.gov/portal/datasets/lihtc.html",
    "confidence": "HIGH",
}
_HOME_PROGRAM = {
    "name": "HOME Investment Partnerships",
    "type": "Formula Grant",
    "eligible": True,
    "eligibility_notes": (
        "60% AMI targeting is below the 80% AMI cap per 24 CFR §92.214. "
        "New construction qualifies."
    ),
    "cfr_citation": "24 CFR Part 92",
    "url": "https://hud.gov/program_offices/comm_planning/home",
    "confidence": "HIGH",
}
_CDBG_PROGRAM = {
    "name": "CDBG (Community Development Block Grant)",
    "type": "Flexible Block Grant",
    "eligible": True,
    "eligibility_notes": "Census tract qualifies as LMI area. Housing eligible under 24 CFR §570.201(a).",
    "cfr_citation": "24 CFR Part 570",
    "url": "https://hud.gov/program_offices/comm_planning/cdbg",
    "confidence": "HIGH",
}
_221D4_PROGRAM_INELIGIBLE = {
    "name": "HUD 221(d)(4) FHA Mortgage Insurance",
    "type": "FHA Mortgage Insurance",
    "eligible": False,
    "eligibility_notes": "Flood zone or zoning constraints require resolution before FHA underwriting can proceed.",
    "cfr_citation": "24 CFR Part 200",
    "url": "https://hud.gov/program_offices/housing/mfh/progdesc/insured221d",
    "confidence": "MEDIUM",
}
_223F_INELIGIBLE = {
    "name": "HUD 223(f) FHA Refi/Acquisition",
    "type": "FHA Mortgage Insurance",
    "eligible": False,
    "eligibility_notes": "223(f) covers acquisition/refinancing of existing multifamily buildings 3+ years old. Not applicable to new construction.",
    "cfr_citation": "24 CFR Part 207",
    "url": "https://hud.gov/program_offices/housing/mfh/progdesc/purrefi223f",
    "confidence": "HIGH",
}
_RAD_INELIGIBLE = {
    "name": "RAD (Rental Assistance Demonstration)",
    "type": "Conversion Tool",
    "eligible": False,
    "eligibility_notes": "RAD converts existing HUD-assisted housing. Not applicable to new construction on private parcels.",
    "cfr_citation": "24 CFR Part 983",
    "url": "https://hud.gov/program_offices/public_indian_housing/programs/ph/RAD",
    "confidence": "HIGH",
}
_HOPWA_INELIGIBLE = {
    "name": "HOPWA",
    "type": "HIV/AIDS Housing",
    "eligible": False,
    "eligibility_notes": "HOPWA requires targeting to persons with HIV/AIDS per 24 CFR §574.3. Not specified for this project.",
    "cfr_citation": "24 CFR Part 574",
    "url": "https://hud.gov/program_offices/comm_planning/hopwa",
    "confidence": "HIGH",
}

# ---------------------------------------------------------------------------
# GREEN — 1200 4th St SW Washington DC 20024
# ---------------------------------------------------------------------------
DEMO_GREEN: Dict[str, Any] = {
    "address": "1200 4th St SW Washington DC 20024",
    "matched_address": "1200 4TH ST SW, WASHINGTON, DC, 20024",
    "project_type": "affordable_multifamily",
    "unit_count": 50,
    "ami_targeting": 60,
    "lat": 38.8759,
    "lng": -77.0165,
    "tract_geoid": "11001006600",
    "county_fips": "11001",
    "overall_status": "green",
    "executive_summary": (
        "This parcel presents strong feasibility for a 50-unit affordable multifamily project targeting 60% AMI. "
        "The site sits in a Qualified Opportunity Zone (GEOID 11001006600), enabling an LIHTC + OZ tax credit stacking strategy. "
        "Zoning is MU-5A (Mixed-Use Mid-High Density), permitting multifamily by right. "
        "No SFHA flood risk or blocking regulatory conflicts detected."
    ),
    "zoning": {
        "zone_code": "MU-5A",
        "zone_description": "Mixed-Use Mid-High Density — Multifamily residential permitted by right up to 90 ft",
        "city": "Washington DC",
        "zoning_code_date": "2024-11-15",
        "source": "DC DCOZ Zoning GIS — maps2.dcgis.dc.gov/dcgis/rest/services/DCOZ/Zoning/MapServer",
        "retrieved": TODAY,
    },
    "flood_zone": {
        "fld_zone": "X",
        "sfha": False,
        "zone_subtype": "0.2 PCT ANNUAL CHANCE FLOOD HAZARD",
        "firm_panel": "11001C0039F",
        "effective_date": "2020-09-04",
        "source": "FEMA NFHL Layer 28",
        "retrieved": TODAY,
        "risk_level": "MINIMAL",
    },
    "opportunity_zone": {
        "in_oz": True,
        "geoid": "11001006600",
        "source": "HUD OZ Dataset — services.arcgis.com/VTyQ9soqVukalItT/Opportunity_Zones/FeatureServer/0",
        "retrieved": TODAY,
    },
    "acs_data": {
        "median_income": 65200.0,
        "total_renters": 1842,
        "cost_burdened_renters": 574,
        "cost_burden_pct": 31.2,
        "median_rent": 1450.0,
        "total_population": 4823,
        "pre1960_units": 612,
        "vacant_units": 143,
        "tract_geoid": "11001006600",
        "source": "Census ACS 5-Year 2022",
        "retrieved": TODAY,
    },
    "brownfields": {"count": 0, "sites": [], "source": "EPA ACRES / FRS_INTERESTS MapServer/0", "retrieved": TODAY},
    "wetlands": {"present": False, "types": [], "source": "FWS National Wetlands Inventory MapServer/0", "retrieved": TODAY},
    "species": {"present": False, "species_count": 0, "species": [], "source": "FWS IPaC Location API", "retrieved": TODAY},
    "ejscreen": {
        "tract_geoid": "11001006600",
        "cancer_percentile": 45.2,
        "diesel_percentile": 61.3,
        "lead_paint_percentile": 71.8,
        "low_income_pct": 0.648,
        "justice40_designated": True,
        "version": "EJScreen 2023 (bundled sample)",
        "retrieved": TODAY,
    },
    "hud_programs": [
        _LIHTC_PROGRAM,
        _HOME_PROGRAM,
        _CDBG_PROGRAM,
        {
            "name": "HUD 221(d)(4) FHA Mortgage Insurance",
            "type": "FHA Mortgage Insurance",
            "eligible": True,
            "eligibility_notes": (
                "50-unit new construction meets 5+ unit threshold. MU-5A zone permits multifamily by right. "
                "No SFHA flood risk. Phase I ESA required for underwriting."
            ),
            "cfr_citation": "24 CFR Part 200",
            "url": "https://hud.gov/program_offices/housing/mfh/progdesc/insured221d",
            "confidence": "HIGH",
        },
        {
            "name": "NHTF (National Housing Trust Fund)",
            "type": "Formula Grant",
            "eligible": True,
            "eligibility_notes": "60% AMI targeting meets NHTF income requirements per 24 CFR §93.150. High housing cost burden in tract.",
            "cfr_citation": "24 CFR Part 93",
            "url": "https://hudexchange.info/programs/htf/",
            "confidence": "MEDIUM",
        },
        _223F_INELIGIBLE,
        {
            "name": "Section 8 / Housing Choice Voucher",
            "type": "Rental Voucher",
            "eligible": False,
            "eligibility_notes": "HCV is tenant-based rental assistance, not a development financing tool.",
            "cfr_citation": "24 CFR Part 982",
            "url": "https://hud.gov/topics/housing_choice_voucher_program_section_8",
            "confidence": "HIGH",
        },
        _RAD_INELIGIBLE,
        _HOPWA_INELIGIBLE,
    ],
    "conflicts": [],
    "zoning_analysis": (
        "The parcel is zoned MU-5A (Mixed-Use Mid-High Density) per DC Zoning Regulations (Code Version: 2024-11-15), "
        "permitting multifamily residential by right up to 90 ft. A 50-unit affordable multifamily building is consistent "
        "with by-right development under this designation. No height or density conflicts detected for a project of this scale. "
        f"Affordable housing bonus provisions under DC ZR §C-2-1455 may allow additional FAR. [Source: DC DCOZ Zoning GIS, retrieved {TODAY}]"
    ),
    "program_analysis": (
        "Five federal programs are potentially eligible. LIHTC (26 USC 42) is the primary recommendation — the Opportunity Zone "
        "location (GEOID 11001006600) enables a LIHTC + OZ stacking strategy, potentially increasing tax credit equity by 30%+ "
        "through the basis boost available in QCTs per 26 USC 42(d)(5)(B). HOME (24 CFR Part 92) provides gap financing. "
        "HUD 221(d)(4) supports construction lending. CDBG flexible funding from DC may supplement acquisition costs."
    ),
    "environmental_analysis": (
        "Environmental profile is favorable. FEMA NFHL Layer 28 confirms Zone X (FIRM Panel 11001C0039F, effective 2020-09-04) — "
        "minimal flood risk, no SFHA, no mandatory flood insurance under 42 USC 4012a. "
        "No brownfields within 500ft (EPA ACRES FRS_INTERESTS). No wetlands (FWS NWI). No endangered species (FWS IPaC). "
        "EJScreen 2023: lead paint at 72nd national percentile — pre-1960 housing stock present; standard Phase I ESA recommended."
    ),
    "recommended_next_steps": (
        "1. Engage a LIHTC syndicator to evaluate OZ + LIHTC stacking strategy (26 USC 42(d)(5)(B) basis boost).\n"
        "2. File DC zoning pre-application to confirm MU-5A by-right approval for proposed unit count and height.\n"
        "3. Contact DC DHCD for HOME and CDBG funding application timeline (FY2027 cycle).\n"
        "4. Order Phase I Environmental Site Assessment (ASTM E1527-21) — required for 221(d)(4) FHA underwriting.\n"
        "5. Commission appraisal and market study for 221(d)(4) FHA submission.\n"
        "6. Consult licensed legal counsel for regulatory interpretation before committing development capital."
    ),
    "full_report_text": "See structured analysis above.",
    "sources": [
        {"type": "geocoding", "source": "Census Geocoder", "retrieved": TODAY, "url": "https://geocoding.geo.census.gov/geocoder"},
        {
            "type": "spatial_data",
            "source": "FEMA NFHL Layer 28 — Flood Hazard Zones",
            "citation": "FIRM Panel 11001C0039F",
            "version": "Effective 2020-09-04",
            "firm_panel": "11001C0039F",
            "effective": "2020-09-04",
            "retrieved": TODAY,
            "url": "https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer",
        },
        {"type": "spatial_data", "source": "HUD Opportunity Zones", "retrieved": TODAY, "url": "https://opendata.arcgis.com/datasets/ef143299845841f8abb95969c01f88b5_13.geojson"},
        {"type": "spatial_data", "source": "HUD LIHTC Properties (LIHTCProperties MapServer/0)", "retrieved": TODAY, "url": "https://egis.hud.gov/arcgis/rest/services/gotit/LIHTCProperties/MapServer/0"},
        {"type": "demographic_data", "source": "Census ACS 5-Year 2022", "citation": "B25070, B19013, B01003", "retrieved": TODAY, "url": "https://api.census.gov/data/2022/acs/acs5"},
        {
            "type": "zoning_code",
            "jurisdiction": "Washington DC",
            "source": "DC DCOZ Zoning GIS",
            "section": "Art. 7, MU-5A District Regulations",
            "retrieved": TODAY,
            "url": "https://maps2.dcgis.dc.gov/dcgis/rest/services/DCOZ/Zoning/MapServer",
        },
        {"type": "federal_regulation", "citation": "26 USC 42 — LIHTC", "version": "Current", "retrieved": TODAY},
        {"type": "federal_regulation", "citation": "24 CFR Part 92 — HOME", "version": f"Current as of {ECFR_DATE}", "retrieved": TODAY},
        *_COMMON_SOURCES_SUFFIX,
    ],
    "human_review_recommended": False,
    "human_review_reason": None,
    "staleness_warnings": [],
    "ecfr_last_amended": ECFR_DATE,
    "disclaimer": (
        "This report is generated by an AI system for research assistance only. "
        "It does not constitute legal advice. Users must independently verify all "
        "regulatory citations before making development decisions."
    ),
}

# ---------------------------------------------------------------------------
# YELLOW — 3600 S Michigan Ave Chicago IL 60653 (density conflict)
# ---------------------------------------------------------------------------
DEMO_YELLOW: Dict[str, Any] = {
    "address": "3600 S Michigan Ave Chicago IL 60653",
    "matched_address": "3600 S MICHIGAN AVE, CHICAGO, IL, 60653",
    "project_type": "affordable_multifamily",
    "unit_count": 80,
    "ami_targeting": 60,
    "lat": 41.8302,
    "lng": -87.6231,
    "tract_geoid": "17031834100",
    "county_fips": "17031",
    "overall_status": "yellow",
    "executive_summary": (
        "This parcel shows conditional feasibility for an 80-unit affordable multifamily project. "
        "The site is in a Qualified Opportunity Zone and qualifies for LIHTC, HOME, and CDBG. "
        "However, Chicago RM-5 zoning imposes a FAR limit of 3.0, which may restrict 80 units — a zoning variance may be required. "
        "Two brownfield sites within 500ft require EPA Phase I/II assessment. Human review recommended."
    ),
    "zoning": {
        "zone_code": "RM-5",
        "zone_description": "Residential Multi-Unit (Mid-High Density) — FAR 3.0, max 5 stories",
        "city": "Chicago",
        "zoning_code_date": "2023-09-01",
        "source": "Chicago Zoning GIS — gisapps.cityofchicago.org/arcgis/rest/services/ExternalApps/Zoning/MapServer",
        "retrieved": TODAY,
    },
    "flood_zone": {
        "fld_zone": "X",
        "sfha": False,
        "zone_subtype": "AREA OF MINIMAL FLOOD HAZARD",
        "firm_panel": "17031C0283J",
        "effective_date": "2012-08-19",
        "source": "FEMA NFHL Layer 28",
        "retrieved": TODAY,
        "risk_level": "MINIMAL",
    },
    "opportunity_zone": {
        "in_oz": True,
        "geoid": "17031834100",
        "source": "HUD OZ Dataset — services.arcgis.com/VTyQ9soqVukalItT/Opportunity_Zones/FeatureServer/0",
        "retrieved": TODAY,
    },
    "acs_data": {
        "median_income": 38500.0,
        "total_renters": 2103,
        "cost_burdened_renters": 897,
        "cost_burden_pct": 42.7,
        "median_rent": 1050.0,
        "total_population": 3941,
        "pre1960_units": 1842,
        "vacant_units": 318,
        "tract_geoid": "17031834100",
        "source": "Census ACS 5-Year 2022",
        "retrieved": TODAY,
    },
    "brownfields": {
        "count": 2,
        "sites": [
            {"PRIMARY_NAME": "Former Industrial Site — 3550 S Michigan", "CITY_NAME": "Chicago", "LOCATION_ADDRESS": "3550 S Michigan Ave"},
            {"PRIMARY_NAME": "Vacant Lot Contamination — 3620 S Michigan", "CITY_NAME": "Chicago", "LOCATION_ADDRESS": "3620 S Michigan Ave"},
        ],
        "source": "EPA ACRES / FRS_INTERESTS MapServer/0",
        "retrieved": TODAY,
    },
    "wetlands": {"present": False, "types": [], "source": "FWS National Wetlands Inventory MapServer/0", "retrieved": TODAY},
    "species": {"present": False, "species_count": 0, "species": [], "source": "FWS IPaC Location API", "retrieved": TODAY},
    "ejscreen": {
        "tract_geoid": "17031834100",
        "cancer_percentile": 67.8,
        "diesel_percentile": 81.2,
        "lead_paint_percentile": 76.5,
        "low_income_pct": 0.723,
        "justice40_designated": True,
        "version": "EJScreen 2023 (bundled sample)",
        "retrieved": TODAY,
    },
    "hud_programs": [
        {
            **_LIHTC_PROGRAM,
            "eligibility_notes": (
                "60% AMI targeting satisfies 26 USC 42(g)(1). OZ location enables LIHTC + OZ stacking. "
                "NOTE: Density conflict with RM-5 zoning may limit unit count — zoning variance needed for 80 units."
            ),
        },
        _HOME_PROGRAM,
        _CDBG_PROGRAM,
        _221D4_PROGRAM_INELIGIBLE,
        {
            "name": "NHTF (National Housing Trust Fund)",
            "type": "Formula Grant",
            "eligible": True,
            "eligibility_notes": "High cost burden (42.7%) and low median income ($38,500) demonstrate acute housing need per 24 CFR §93.150.",
            "cfr_citation": "24 CFR Part 93",
            "url": "https://hudexchange.info/programs/htf/",
            "confidence": "HIGH",
        },
        _223F_INELIGIBLE,
        {
            "name": "Section 8 / Housing Choice Voucher",
            "type": "Rental Voucher",
            "eligible": False,
            "eligibility_notes": "HCV is tenant-based rental assistance, not a development financing tool.",
            "cfr_citation": "24 CFR Part 982",
            "url": "https://hud.gov/topics/housing_choice_voucher_program_section_8",
            "confidence": "HIGH",
        },
        _RAD_INELIGIBLE,
        _HOPWA_INELIGIBLE,
    ],
    "conflicts": [
        {
            "conflict_type": "density_limit",
            "description": (
                "Chicago RM-5 zoning limits FAR to 3.0 (max ~5 stories). An 80-unit project on a standard Chicago lot "
                "likely exceeds this FAR, requiring a variance or rezoning to RM-6 before LIHTC allocation can be secured."
            ),
            "local_rule": "Chicago Zoning Code §17-3-0400 — RM-5 maximum FAR 3.0",
            "federal_rule": "LIHTC requires project be financially viable as underwritten — zoning barriers affect tax credit allocation feasibility (26 USC 42)",
            "local_citation": "Chicago Zoning Code §17-3-0400 (Residential Multi-Unit Districts), Version: 2023-09-01",
            "federal_citation": "26 USC 42 — LIHTC; 24 CFR Part 92.205 (HOME density requirements)",
            "severity": "WARNING",
        }
    ],
    "zoning_analysis": (
        "The parcel is zoned RM-5 (Residential Multi-Unit, Mid-High Density) per Chicago Zoning Code §17-3-0400 "
        "(Code Version: 2023-09-01). Maximum FAR is 3.0 with a 5-story height limit. An 80-unit project may exceed "
        "the allowable FAR on a standard Bronzeville lot, requiring a variance or rezoning to RM-6 before development "
        "can proceed. Human review recommended to determine lot area and FAR calculation. "
        f"[Source: Chicago Zoning GIS, retrieved {TODAY}]"
    ),
    "program_analysis": (
        "Four federal programs are potentially eligible, but the RM-5 density conflict affects several. "
        "LIHTC (26 USC 42) is viable with the OZ stacking opportunity but depends on resolving the density conflict. "
        "HOME (24 CFR Part 92) and NHTF (24 CFR Part 93) are eligible. "
        "HUD 221(d)(4) is conditional pending brownfield clearance (Phase I/II required under 24 CFR Part 58)."
    ),
    "environmental_analysis": (
        "Two brownfield sites within 500ft detected by EPA ACRES / FRS_INTERESTS MapServer/0. "
        "An EPA Phase I/II Environmental Site Assessment is required before any HUD-funded development. "
        "FEMA Zone X (minimal flood risk, FIRM Panel 17031C0283J, effective 2012-08-19). "
        "EJScreen 2023: diesel at 81st national percentile — Bronzeville area has elevated air quality concerns. "
        "Lead paint at 76th percentile — pre-1960 housing stock is prevalent (1,842 pre-1960 units in tract). "
        "Justice40-designated tract — project qualifies for federal equity prioritization."
    ),
    "recommended_next_steps": (
        "1. Engage Chicago DPD zoning attorney to assess RM-5 variance or rezoning to RM-6 for 80-unit project (Chicago Zoning Code §17-13-0600).\n"
        "2. Order EPA Phase I Environmental Site Assessment (ASTM E1527-21) for two nearby brownfield sites.\n"
        "3. Engage LIHTC syndicator to evaluate OZ stacking strategy (26 USC 42(d)(5)(B)) — subject to zoning resolution.\n"
        "4. Submit LIHTC application to Illinois Housing Development Authority (IHDA) in next funding cycle.\n"
        "5. Contact Chicago DPH regarding lead paint remediation requirements for pre-1960 building stock nearby.\n"
        "6. Consult licensed legal counsel before committing capital."
    ),
    "full_report_text": "See structured analysis above.",
    "sources": [
        {"type": "geocoding", "source": "Census Geocoder", "retrieved": TODAY, "url": "https://geocoding.geo.census.gov/geocoder"},
        {
            "type": "spatial_data",
            "source": "FEMA NFHL Layer 28 — Flood Hazard Zones",
            "citation": "FIRM Panel 17031C0283J",
            "version": "Effective 2012-08-19",
            "firm_panel": "17031C0283J",
            "effective": "2012-08-19",
            "retrieved": TODAY,
            "url": "https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer",
        },
        {"type": "spatial_data", "source": "HUD Opportunity Zones", "retrieved": TODAY, "url": "https://opendata.arcgis.com/datasets/ef143299845841f8abb95969c01f88b5_13.geojson"},
        {"type": "spatial_data", "source": "HUD LIHTC Properties (LIHTCProperties MapServer/0)", "retrieved": TODAY, "url": "https://egis.hud.gov/arcgis/rest/services/gotit/LIHTCProperties/MapServer/0"},
        {"type": "demographic_data", "source": "Census ACS 5-Year 2022", "citation": "B25070, B19013, B01003", "retrieved": TODAY, "url": "https://api.census.gov/data/2022/acs/acs5"},
        {
            "type": "zoning_code",
            "jurisdiction": "Chicago",
            "source": "Chicago Zoning GIS",
            "section": "§17-3-0400 RM-5 Residential Multi-Unit District",
            "retrieved": TODAY,
            "url": "https://gisapps.cityofchicago.org/arcgis/rest/services/ExternalApps/Zoning/MapServer",
        },
        {"type": "federal_regulation", "citation": "26 USC 42 — LIHTC", "version": "Current", "retrieved": TODAY},
        {"type": "federal_regulation", "citation": "24 CFR Part 92 — HOME", "version": f"Current as of {ECFR_DATE}", "retrieved": TODAY},
        *_COMMON_SOURCES_SUFFIX,
    ],
    "human_review_recommended": True,
    "human_review_reason": (
        "Chicago RM-5 zoning FAR limit likely conflicts with 80-unit project scale — variance or rezoning required. "
        "Two brownfield sites within 500ft require Phase I/II assessment before HUD funding can proceed."
    ),
    "staleness_warnings": [],
    "ecfr_last_amended": ECFR_DATE,
    "disclaimer": (
        "This report is generated by an AI system for research assistance only. "
        "It does not constitute legal advice. Users must independently verify all "
        "regulatory citations before making development decisions."
    ),
}

# ---------------------------------------------------------------------------
# RED — 1900 19th St SE Washington DC 20020 (SFHA flood zone — BLOCKING)
# ---------------------------------------------------------------------------
DEMO_RED: Dict[str, Any] = {
    "address": "1900 19th St SE Washington DC 20020",
    "matched_address": "1900 19TH ST SE, WASHINGTON, DC, 20020",
    "project_type": "affordable_multifamily",
    "unit_count": 40,
    "ami_targeting": 60,
    "lat": 38.8638,
    "lng": -76.9851,
    "tract_geoid": "11001009800",
    "county_fips": "11001",
    "overall_status": "red",
    "executive_summary": (
        "This parcel has significant regulatory barriers. The site is in a FEMA Zone AE Special Flood Hazard Area "
        "(FIRM Panel 11001C0109F, effective 2020-09-04), triggering mandatory flood insurance under 42 USC 4012a "
        "and a full HUD environmental review under 24 CFR Part 58 before any federal funding can be committed. "
        "Wetlands and endangered species are present. Human review required before proceeding."
    ),
    "zoning": {
        "zone_code": "R-1-B",
        "zone_description": "Residential — Low Density (Single-Family and Two-Family)",
        "city": "Washington DC",
        "zoning_code_date": "2024-11-15",
        "source": "DC DCOZ Zoning GIS — maps2.dcgis.dc.gov/dcgis/rest/services/DCOZ/Zoning/MapServer",
        "retrieved": TODAY,
    },
    "flood_zone": {
        "fld_zone": "AE",
        "sfha": True,
        "zone_subtype": "FLOODWAY",
        "firm_panel": "11001C0109F",
        "effective_date": "2020-09-04",
        "source": "FEMA NFHL Layer 28",
        "retrieved": TODAY,
        "risk_level": "HIGH",
    },
    "opportunity_zone": {
        "in_oz": False,
        "geoid": None,
        "source": "HUD OZ Dataset — services.arcgis.com/VTyQ9soqVukalItT/Opportunity_Zones/FeatureServer/0",
        "retrieved": TODAY,
    },
    "acs_data": {
        "median_income": 42300.0,
        "total_renters": 2218,
        "cost_burdened_renters": 1071,
        "cost_burden_pct": 48.3,
        "median_rent": 1125.0,
        "total_population": 5218,
        "pre1960_units": 2103,
        "vacant_units": 427,
        "tract_geoid": "11001009800",
        "source": "Census ACS 5-Year 2022",
        "retrieved": TODAY,
    },
    "brownfields": {"count": 0, "sites": [], "source": "EPA ACRES / FRS_INTERESTS MapServer/0", "retrieved": TODAY},
    "wetlands": {
        "present": True,
        "types": ["PEM1C — Palustrine Emergent Persistent", "L2UB — Lacustrine Littoral Unconsolidated Bottom"],
        "source": "FWS National Wetlands Inventory MapServer/0",
        "retrieved": TODAY,
    },
    "species": {
        "present": True,
        "species_count": 2,
        "species": [
            "Northern Long-eared Bat (Myotis septentrionalis) — Threatened, ESA §7",
            "Monarch Butterfly (Danaus plexippus) — Candidate Species",
        ],
        "source": "FWS IPaC Location API",
        "retrieved": TODAY,
    },
    "ejscreen": {
        "tract_geoid": "11001009800",
        "cancer_percentile": 52.1,
        "diesel_percentile": 68.4,
        "lead_paint_percentile": 88.9,
        "low_income_pct": 0.781,
        "justice40_designated": True,
        "version": "EJScreen 2023 (bundled sample)",
        "retrieved": TODAY,
    },
    "hud_programs": [
        {
            **_LIHTC_PROGRAM,
            "eligible": True,
            "eligibility_notes": (
                "60% AMI satisfies 26 USC 42(g)(1). HOWEVER: SFHA location requires 24 CFR Part 58 "
                "environmental review completion before any HUD funding can be committed. LIHTC allocation is conditioned on environmental clearance."
            ),
            "confidence": "MEDIUM",
        },
        {
            **_HOME_PROGRAM,
            "eligible": True,
            "eligibility_notes": (
                "60% AMI qualifies under 24 CFR §92.214. HOWEVER: SFHA location requires 24 CFR Part 58 "
                "environmental review. HOME funds cannot be committed until NEPA clearance is obtained."
            ),
            "confidence": "MEDIUM",
        },
        {
            **_CDBG_PROGRAM,
            "eligibility_notes": "LMI census tract qualifies. SFHA location requires Part 58 environmental review before CDBG funds can be released.",
            "confidence": "MEDIUM",
        },
        _221D4_PROGRAM_INELIGIBLE,
        _223F_INELIGIBLE,
        {
            "name": "NHTF (National Housing Trust Fund)",
            "type": "Formula Grant",
            "eligible": False,
            "eligibility_notes": "SFHA location creates significant funding risk. NHTF requires environmental clearance under 24 CFR Part 93 before funds can be obligated.",
            "cfr_citation": "24 CFR Part 93",
            "url": "https://hudexchange.info/programs/htf/",
            "confidence": "LOW",
        },
        {
            "name": "Section 8 / Housing Choice Voucher",
            "type": "Rental Voucher",
            "eligible": False,
            "eligibility_notes": "HCV is tenant-based assistance. HQS standards may bar units in SFHA without flood insurance.",
            "cfr_citation": "24 CFR Part 982",
            "url": "https://hud.gov/topics/housing_choice_voucher_program_section_8",
            "confidence": "LOW",
        },
        _RAD_INELIGIBLE,
        _HOPWA_INELIGIBLE,
    ],
    "conflicts": [
        {
            "conflict_type": "sfha_hud_funding",
            "description": (
                "FEMA Zone AE Special Flood Hazard Area designation triggers mandatory federal flood insurance "
                "(42 USC 4012a) and a full HUD environmental review under 24 CFR Part 58 before any federal funding "
                "can be committed to this site. This is a BLOCKING condition — no federal housing funds may be "
                "obligated until the Part 58 review is complete and flood insurance is secured."
            ),
            "local_rule": "FEMA NFHL Zone AE — Special Flood Hazard Area (100-year floodplain)",
            "federal_rule": "24 CFR Part 58 — HUD Environmental Review; 42 USC 4012a — Mandatory Flood Insurance Purchase",
            "local_citation": "FEMA NFHL Layer 28 — FIRM Panel 11001C0109F, effective 2020-09-04",
            "federal_citation": "24 CFR Part 58.6(a) — Flood Disaster Protection; 42 USC 4012a(b) — Mandatory Flood Insurance",
            "severity": "BLOCKING",
        },
        {
            "conflict_type": "zoning_density_mismatch",
            "description": (
                "Parcel is zoned R-1-B (Low Density Residential — Single-Family/Two-Family). "
                "A 40-unit multifamily project is not permitted by right under this designation and would require "
                "a planned unit development (PUD) or rezoning to a multifamily district before any development can proceed."
            ),
            "local_rule": "DC Zoning Regulations — R-1-B district limits density to single-family and two-family uses",
            "federal_rule": "24 CFR Part 92.205 — HOME requires project be by-right or have all necessary approvals",
            "local_citation": "DC Zoning Regulations Art. 3, R-1-B District (Code Version: 2024-11-15)",
            "federal_citation": "24 CFR §92.205(e) — HOME program site and neighborhood standards",
            "severity": "BLOCKING",
        },
    ],
    "zoning_analysis": (
        "The parcel is zoned R-1-B (Residential Low Density) per DC Zoning Regulations (Code Version: 2024-11-15), "
        "permitting only single-family and two-family uses by right. A 40-unit multifamily development is not permitted "
        "under this zoning designation — a full rezoning to a multifamily district (e.g., RA-1 or MU) or a Planned Unit "
        "Development (PUD) approval would be required. Combined with the SFHA designation, this parcel faces two "
        f"independent BLOCKING conditions. [Source: DC DCOZ Zoning GIS, retrieved {TODAY}]"
    ),
    "program_analysis": (
        "While three programs show nominal eligibility (LIHTC, HOME, CDBG), all are conditioned on completion of a "
        "full HUD environmental review under 24 CFR Part 58 — which cannot be waived in SFHA locations. "
        "Federal funds cannot be committed until environmental clearance is granted. The R-1-B zoning conflict further "
        "blocks any multifamily development without prior rezoning or PUD approval."
    ),
    "environmental_analysis": (
        "CRITICAL: FEMA Zone AE SFHA designation (FIRM Panel 11001C0109F, effective 2020-09-04) — this is a 100-year "
        "floodplain. Mandatory flood insurance under 42 USC 4012a. Full NEPA environmental review required per 24 CFR Part 58. "
        "Wetlands present: PEM1C (Palustrine Emergent) and L2UB (Lacustrine Bottom) per FWS NWI — Section 404 CWA permit required. "
        "Endangered species: Northern Long-eared Bat (Threatened) and Monarch Butterfly (Candidate) per FWS IPaC — "
        "ESA Section 7 consultation required. EJScreen 2023: lead paint at 89th national percentile — highest-priority remediation concern."
    ),
    "recommended_next_steps": (
        "1. STOP — Do not commit development capital until BLOCKING conditions are resolved.\n"
        "2. Engage a HUD-certified environmental reviewer to scope 24 CFR Part 58 review — estimate 6-12 months.\n"
        "3. Obtain flood insurance quote under NFIP (42 USC 4012a) — required before any HUD funds can be obligated.\n"
        "4. Consult a USACE Section 404 CWA permitting specialist for wetlands fill authorization.\n"
        "5. Request FWS Section 7 Informal Consultation for Northern Long-eared Bat (ESA §7(a)(2)).\n"
        "6. Consult DC zoning attorney regarding R-1-B rezoning or PUD process (DC ZR Art. 11).\n"
        "7. Consider alternative sites — SFHA + R-1-B + wetlands + threatened species creates a compound barrier unlikely to clear in <18 months."
    ),
    "full_report_text": "See structured analysis above.",
    "sources": [
        {"type": "geocoding", "source": "Census Geocoder", "retrieved": TODAY, "url": "https://geocoding.geo.census.gov/geocoder"},
        {
            "type": "spatial_data",
            "source": "FEMA NFHL Layer 28 — Flood Hazard Zones",
            "citation": "FIRM Panel 11001C0109F",
            "version": "Effective 2020-09-04",
            "firm_panel": "11001C0109F",
            "effective": "2020-09-04",
            "retrieved": TODAY,
            "url": "https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer",
        },
        {"type": "spatial_data", "source": "HUD Opportunity Zones", "retrieved": TODAY, "url": "https://opendata.arcgis.com/datasets/ef143299845841f8abb95969c01f88b5_13.geojson"},
        {"type": "spatial_data", "source": "HUD LIHTC Properties (LIHTCProperties MapServer/0)", "retrieved": TODAY, "url": "https://egis.hud.gov/arcgis/rest/services/gotit/LIHTCProperties/MapServer/0"},
        {"type": "demographic_data", "source": "Census ACS 5-Year 2022", "citation": "B25070, B19013, B01003", "retrieved": TODAY, "url": "https://api.census.gov/data/2022/acs/acs5"},
        {
            "type": "zoning_code",
            "jurisdiction": "Washington DC",
            "source": "DC DCOZ Zoning GIS",
            "section": "Art. 3, R-1-B Low Density Residential District",
            "retrieved": TODAY,
            "url": "https://maps2.dcgis.dc.gov/dcgis/rest/services/DCOZ/Zoning/MapServer",
        },
        {"type": "federal_regulation", "citation": "24 CFR Part 58 — HUD Environmental Review (NEPA)", "version": f"Current as of {ECFR_DATE}", "retrieved": TODAY},
        {"type": "federal_regulation", "citation": "42 USC 4012a — Mandatory Flood Insurance Purchase", "version": "Current", "retrieved": TODAY},
        {"type": "federal_regulation", "citation": "ESA §7 — Endangered Species Act Section 7 Consultation", "version": "Current", "retrieved": TODAY},
        *_COMMON_SOURCES_SUFFIX,
    ],
    "human_review_recommended": True,
    "human_review_reason": (
        "TWO BLOCKING CONFLICTS: (1) FEMA Zone AE SFHA requires 24 CFR Part 58 environmental review before any federal "
        "funds can be committed. (2) R-1-B zoning prohibits multifamily by right — rezoning or PUD required. "
        "Wetlands and threatened species present. Do not proceed without licensed professional review."
    ),
    "staleness_warnings": [],
    "ecfr_last_amended": ECFR_DATE,
    "disclaimer": (
        "This report is generated by an AI system for research assistance only. "
        "It does not constitute legal advice. Users must independently verify all "
        "regulatory citations before making development decisions."
    ),
}


def get_demo_report(address: str) -> Dict[str, Any]:
    """
    Return the appropriate pre-built demo report based on address keyword matching.
    Injects a fresh report_generated_at timestamp.
    """
    addr_lower = address.lower()
    if "chicago" in addr_lower or "illinois" in addr_lower or " il " in addr_lower:
        data = dict(DEMO_YELLOW)
    elif (
        "1900" in addr_lower
        or "19th st" in addr_lower
        or "anacostia" in addr_lower
    ):
        data = dict(DEMO_RED)
    else:
        data = dict(DEMO_GREEN)

    # Always inject a live timestamp so the report doesn't look stale
    data["report_generated_at"] = datetime.now(timezone.utc).isoformat()
    # Reflect the user's actual input address
    data["address"] = address
    return data
