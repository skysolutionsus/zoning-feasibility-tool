# System Architecture

**Sky Solutions | AI-Powered Housing Regulatory & Development Feasibility Intelligence**
**Federal AI Hackathon March 2026**

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         User Browser                                 │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │  React 18 + Vite + Tailwind CSS                             │    │
│  │                                                             │    │
│  │  ┌──────────────────┐    ┌──────────────────────────────┐  │    │
│  │  │  Tab: Regulatory  │    │  Tab: Parcel Analysis         │  │    │
│  │  │  Intelligence     │    │  (original feature)           │  │    │
│  │  │                   │    │                              │  │    │
│  │  │  ComparisonForm   │    │  AddressForm                 │  │    │
│  │  │  JurisdictionComp │    │  FeasibilityReport           │  │    │
│  │  │  RegulatoryScore  │    │  FindingCard (expandable)    │  │    │
│  │  │  WhatIfSimulator  │    │  ConflictBanner              │  │    │
│  │  └──────────────────┘    └──────────────────────────────┘  │    │
│  └─────────────────────────────────────────────────────────────┘    │
└──────────────────────────┬──────────────────────────────────────────┘
                           │ HTTPS / JWT Bearer
┌──────────────────────────▼──────────────────────────────────────────┐
│                    FastAPI Backend (Python 3.11)                     │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │  API Routes                                                  │    │
│  │  POST /api/compare          ← Cross-jurisdiction comparison  │    │
│  │  POST /api/simulate         ← What-if policy simulation      │    │
│  │  POST /api/jurisdictions/{city}/refresh  ← Force re-extract  │    │
│  │  GET  /api/cities           ← List all 1,428 known cities    │    │
│  │  POST /api/feasibility      ← Parcel-level analysis          │    │
│  │  POST /api/auth/login       ← JWT authentication             │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  ┌──────────────────┐  ┌────────────────┐  ┌─────────────────────┐ │
│  │ Regulatory Intel │  │ Parcel Pipeline │  │ Shared Services     │ │
│  │                  │  │                 │  │                     │ │
│  │ impact_score.py  │  │ geocoder.py     │  │ audit_log.py        │ │
│  │ feasibility_     │  │ fema.py         │  │ claude_report.py    │ │
│  │  model.py        │  │ hud.py          │  │ ecfr.py             │ │
│  │ jurisdiction_    │  │ census.py       │  │ auth_service.py     │ │
│  │  data.py         │  │ epa.py          │  │                     │ │
│  │ (+ cache.json)   │  │ fws.py          │  │                     │ │
│  │                  │  │ zoning.py       │  │                     │ │
│  │                  │  │ conflict_       │  │                     │ │
│  │                  │  │  detector.py    │  │                     │ │
│  │                  │  │ program_        │  │                     │ │
│  │                  │  │  matcher.py     │  │                     │ │
│  └────────┬─────────┘  └────────────────┘  └─────────────────────┘ │
│           │                                                          │
└───────────┼──────────────────────────────────────────────────────────┘
            │
┌───────────▼──────────────────────────────────────────────────────────┐
│                    External Services                                  │
│                                                                      │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────────────┐  │
│  │ AI Engine   │  │ City Zoning  │  │ Federal Data APIs          │  │
│  │             │  │ Sources      │  │                            │  │
│  │             │  │              │  │ FEMA NFHL MapServer        │  │
│  │ Uses:       │  │ 1,428 cities │  │ HUD eGIS (OZ, LIHTC)      │  │
│  │ - Constraint│  │ via URL db + │  │ Census ACS 5-Year API      │  │
│  │   extraction│  │ live fetch   │  │ eCFR Title 24 API          │  │
│  │ - Feasibility│  │             │  │ EPA ACRES / FRS MapServer  │  │
│  │   narrative │  │ DC / Chicago │  │ FWS IPaC + NWI             │  │
│  │ - Parcel    │  │ / Denver GIS │  │ Census Geocoder            │  │
│  │   analysis  │  │ (pre-seeded) │  │ Nominatim (fallback)       │  │
│  │             │  │              │  │                            │  │
│  └─────────────┘  └──────────────┘  └────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Regulatory Intelligence Pipeline

```
User submits ComparisonRequest
      │
      ▼
For each jurisdiction:
  ├─ Check jurisdiction_cache.json
  │   ├─ HIT (fresh): return cached constraints
  │   └─ MISS or STALE: AI extraction (3-tier)
  │       ├─ Tier 1: pre-seeded regulatory text (10 cities)
  │       ├─ Tier 2: live fetch from city_zoning_urls.json (1,428 cities)
  │       ├─ Tier 3: AI training knowledge (fallback)
  │       └─ Save to cache with timestamp
  │
  ├─ calculate_ris(constraints) → RegulatoryImpactScore
  │   └─ 5 components × 20pts: density, height, parking, FAR, by-right
  │
  └─ calculate_model_result(constraints, lot_sqft, city)
      └─ Unit yield (density/FAR/height cap), parking footprint, cost/unit
            │
            ▼
assign_peer_ranks() → "most permissive" / "middle" / "most restrictive"
            │
            ▼
AI 2-sentence summary of comparison findings
            │
            ▼
Build SourceCitation list + write audit log
            │
            ▼
Return ComparisonResponse to frontend
```

---

## What-If Simulation Pipeline

```
User adjusts sliders → clicks "Run Simulation"
      │
      ▼
POST /api/simulate { jurisdiction, what_if: {field: new_value}, lot_sqft }
      │
      ▼
Load base constraints from jurisdiction_cache.json
      │
      ▼
Apply what_if overrides → modified_constraints (deep copy)
      │
      ├─ calculate_model_result(base_constraints) → base_result
      ├─ calculate_model_result(modified_constraints) → sim_result
      ├─ calculate_ris(base) → base_ris
      └─ calculate_ris(modified) → sim_ris
            │
            ▼
Compute deltas: unit_delta, cost_delta_per_unit, ris_delta
            │
            ▼
Write to audit log (type: "simulation")
            │
            ▼
Return SimulationResult to frontend → display before/after cards
```

---

## Infrastructure

```
Docker Compose
├── backend (Python 3.11 + FastAPI + Uvicorn)
│   ├── Port 8000
│   ├── Volume: backend_logs (audit JSONL)
│   └── Volume: backend/data (jurisdiction_cache.json)
└── frontend (React 18 + Vite, Node 20)
    ├── Port 5173
    └── VITE_BACKEND_URL=http://backend:8000

CI/CD: GitHub Actions
├── On push to main: build Docker images
├── Push to ghcr.io/skysolutionsllc/*
└── Deploy to VM via SCP
```

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React 18 + Vite | SPA UI |
| Styling | Tailwind CSS | Utility-first CSS |
| Maps | Leaflet.js + react-leaflet | Parcel map visualization |
| HTTP Client | Axios | API calls from frontend |
| Backend | FastAPI + Python 3.11 | REST API |
| Async HTTP | httpx | Parallel API fetches |
| AI | LLM (configurable via API key) | Extraction + analysis |
| Auth | JWT (python-jose) + bcrypt | Secure login |
| Cache | JSON file (jurisdiction_cache.json) | Zoning constraint cache |
| Audit Log | Append-only JSONL | Governance / traceability |
| Deployment | Docker Compose | Container orchestration |
| CI/CD | GitHub Actions | Automated build + deploy |
