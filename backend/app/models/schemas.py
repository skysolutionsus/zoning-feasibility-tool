from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class ProjectType(str, Enum):
    affordable_multifamily = "affordable_multifamily"
    market_rate_multifamily = "market_rate_multifamily"
    mixed_use = "mixed_use"
    single_family = "single_family"
    rehab = "rehab"
    mixed_income = "mixed_income"


class FeasibilityStatus(str, Enum):
    green = "green"
    yellow = "yellow"
    red = "red"


class FeasibilityRequest(BaseModel):
    address: str = Field(..., description="Full street address")
    project_type: ProjectType = Field(..., description="Type of proposed development")
    unit_count: Optional[int] = Field(None, ge=1, le=2000, description="Number of units proposed")
    ami_targeting: Optional[int] = Field(None, ge=20, le=120, description="AMI % targeting (e.g. 60 for 60% AMI)")
    notes: Optional[str] = Field(None, max_length=500)
    demo: bool = Field(False, description="Return pre-built demo data (bypasses live API calls)")


class GeocodeResult(BaseModel):
    lat: float
    lng: float
    matched_address: str
    county_fips: Optional[str] = None
    state_fips: Optional[str] = None
    tract_geoid: Optional[str] = None
    source: str = "Census Geocoder"
    retrieved: str


class FloodZoneResult(BaseModel):
    fld_zone: Optional[str] = None
    sfha: bool = False
    zone_subtype: Optional[str] = None
    firm_panel: Optional[str] = None
    effective_date: Optional[str] = None
    source: str = "FEMA NFHL Layer 28"
    retrieved: str
    risk_level: str = "UNKNOWN"


class OpportunityZoneResult(BaseModel):
    in_oz: bool = False
    geoid: Optional[str] = None
    source: str = "HUD OZ Dataset"
    retrieved: str


class LIHTCNearbyResult(BaseModel):
    count: int = 0
    properties: List[Dict[str, Any]] = []
    source: str = "HUD LIHTC Properties (LIHTCProperties MapServer/0)"
    retrieved: str


class HUDDataResult(BaseModel):
    opportunity_zone: OpportunityZoneResult
    lihtc_nearby: LIHTCNearbyResult
    fmr: Optional[Dict[str, Any]] = None
    income_limits: Optional[Dict[str, Any]] = None
    retrieved: str


class ACSDataResult(BaseModel):
    median_income: Optional[float] = None
    total_renters: Optional[int] = None
    cost_burdened_renters: Optional[int] = None
    cost_burden_pct: Optional[float] = None
    median_rent: Optional[float] = None
    total_population: Optional[int] = None
    pre1960_units: Optional[int] = None
    vacant_units: Optional[int] = None
    tract_geoid: Optional[str] = None
    source: str = "Census ACS 5-Year 2022"
    retrieved: str


class BrownfieldResult(BaseModel):
    count: int = 0
    sites: List[Dict[str, Any]] = []
    source: str = "EPA ACRES / FRS_INTERESTS MapServer/0"
    retrieved: str


class WetlandResult(BaseModel):
    present: bool = False
    types: List[str] = []
    source: str = "FWS National Wetlands Inventory MapServer/0"
    retrieved: str


class SpeciesResult(BaseModel):
    present: bool = False
    species_count: int = 0
    species: List[str] = []
    source: str = "FWS IPaC Location API"
    retrieved: str


class EJScreenResult(BaseModel):
    tract_geoid: Optional[str] = None
    cancer_percentile: Optional[float] = None
    diesel_percentile: Optional[float] = None
    lead_paint_percentile: Optional[float] = None
    low_income_pct: Optional[float] = None
    justice40_designated: Optional[bool] = None
    version: str = "EJScreen 2023"
    retrieved: str


class ZoningResult(BaseModel):
    zone_code: Optional[str] = None
    zone_description: Optional[str] = None
    city: Optional[str] = None
    zoning_code_date: Optional[str] = None
    code_url: Optional[str] = None
    source: str
    retrieved: str
    raw_data: Optional[Dict[str, Any]] = None


class MatchedProgram(BaseModel):
    name: str
    type: str
    eligible: bool
    eligibility_notes: str
    cfr_citation: str
    url: str
    confidence: str = "HIGH"


class RegConflict(BaseModel):
    conflict_type: str
    description: str
    local_rule: str
    federal_rule: str
    local_citation: str
    federal_citation: str
    severity: str = "WARNING"  # WARNING or BLOCKING


class SourceCitation(BaseModel):
    type: str
    source: Optional[str] = None
    citation: Optional[str] = None
    jurisdiction: Optional[str] = None
    section: Optional[str] = None
    version: Optional[str] = None
    retrieved: Optional[str] = None
    url: Optional[str] = None
    firm_panel: Optional[str] = None  # for spatial_data / FEMA sources
    effective: Optional[str] = None   # for spatial_data effective date


# ---------------------------------------------------------------------------
# Regulatory Intelligence Platform — New Models
# ---------------------------------------------------------------------------

class RegulatoryConstraints(BaseModel):
    min_lot_size_sqft: Optional[float] = None
    max_height_ft: Optional[float] = None
    max_density_units_per_acre: Optional[float] = None
    parking_min_spaces_per_unit: Optional[float] = None
    max_far: Optional[float] = None
    setback_ft: Optional[float] = None
    # "all" | "most" | "some" | "special_permit" | "prohibited"
    by_right_multifamily: Optional[str] = None
    confidence: Dict[str, str] = {}  # field -> "high"/"medium"/"low"
    extraction_method: str = "manual"
    source: str = ""
    retrieved: str = ""


class RegulatoryImpactScore(BaseModel):
    total_score: float
    density_score: float
    height_score: float
    parking_score: float
    far_score: float
    by_right_score: float
    peer_rank: str = ""   # "most permissive" / "middle" / "most restrictive"
    methodology_version: str = "v1.0"


class FeasibilityModelResult(BaseModel):
    max_units: int
    buildable_area_sqft: float
    parking_footprint_pct: float
    cost_per_unit: float
    total_estimated_cost: float
    lot_sqft: float


class JurisdictionAnalysis(BaseModel):
    city: str
    state: str
    representative_zone: str
    constraints: RegulatoryConstraints
    impact_score: RegulatoryImpactScore
    feasibility: FeasibilityModelResult
    extracted_at: Optional[str] = None
    is_stale: bool = False


class ComparisonRequest(BaseModel):
    project_type: ProjectType = ProjectType.affordable_multifamily
    unit_count: int = Field(50, ge=1, le=2000)
    ami_targeting: int = Field(60, ge=20, le=120)
    lot_size_sqft: float = Field(43560.0, gt=0)  # 1 acre default
    jurisdictions: List[str] = Field(["DC", "Chicago", "Denver"], min_length=2, max_length=5)


class ComparisonResponse(BaseModel):
    jurisdictions: List[JurisdictionAnalysis]
    ranked: List[str]   # cities ordered best→worst RIS
    ai_summary: str
    sources: List[SourceCitation]
    generated_at: str
    methodology_note: str


class SimulationRequest(BaseModel):
    jurisdiction: str
    what_if: Dict[str, float]  # e.g. {"parking_min_spaces_per_unit": 0.0}
    lot_size_sqft: float = Field(43560.0, gt=0)


class SimulationResult(BaseModel):
    jurisdiction: str
    base: FeasibilityModelResult
    simulated: FeasibilityModelResult
    unit_delta: int
    unit_delta_pct: float
    cost_delta_per_unit: float
    ris_delta: float
    changes_applied: Dict[str, Any]
    methodology_note: str


class FeasibilityReport(BaseModel):
    # Input
    address: str
    matched_address: str
    project_type: str
    unit_count: Optional[int]
    ami_targeting: Optional[int]

    # Core location data
    lat: float
    lng: float
    tract_geoid: Optional[str]
    county_fips: Optional[str]

    # Status
    overall_status: FeasibilityStatus
    executive_summary: str

    # Sections
    zoning: Optional[ZoningResult]
    flood_zone: FloodZoneResult
    opportunity_zone: OpportunityZoneResult
    acs_data: Optional[ACSDataResult]
    brownfields: BrownfieldResult
    wetlands: WetlandResult
    species: SpeciesResult
    hud_programs: List[MatchedProgram]
    conflicts: List[RegConflict]

    # AI-generated sections
    zoning_analysis: str
    program_analysis: str
    environmental_analysis: str
    recommended_next_steps: str
    full_report_text: str

    # Environmental justice
    ejscreen: Optional[EJScreenResult] = None

    # Governance
    sources: List[SourceCitation]
    human_review_recommended: bool
    human_review_reason: Optional[str]
    staleness_warnings: List[str]
    ecfr_last_amended: Optional[str]
    report_generated_at: str
    disclaimer: str = (
        "This report is generated by an AI system for research assistance only. "
        "It does not constitute legal advice. Users must independently verify all "
        "regulatory citations before making development decisions."
    )
