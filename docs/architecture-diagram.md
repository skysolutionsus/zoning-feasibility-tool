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
│  │ Claude API  │  │ City Zoning  │  │ Federal Data APIs          │  │
│  │ (Anthropic) │  │ GIS Sources  │  │                            │  │
│  │             │  │              │  │ FEMA NFHL MapServer        │  │
│  │ claude-     │  │ DC: maps2.   │  │ HUD eGIS (OZ, LIHTC)      │  │
│  │ sonnet-4-6  │  │  dcgis.dc.gov│  │ Census ACS 5-Year API      │  │
│  │             │  │              │  │ eCFR Title 24 API          │  │
│  │ Uses:       │  │ Chicago:     │  │ EPA ACRES / FRS MapServer  │  │
│  │ - Constraint│  │  gisapps.    │  │ FWS IPaC + NWI             │  │
│  │   extraction│  │  chicago.gov │  │ Census Geocoder            │  │
│  │ - Feasibility│  │             │  │ Nominatim (fallback)       │  │
│  │   narrative │  │ Denver:      │  │                            │  │
│  │ - Parcel    │  │  services1.  │  │                            │  │
│  │   analysis  │  │  arcgis.com  │  │                            │  │
│  └─────────────┘  └──────────────┘  └────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Regulatory Intelligence Pipeline

```
User submits ComparisonRequest
      │
      ▼
For each jurisdiction (DC / Chicago / Denver):
  ├─ Check jurisdiction_cache.json
  │   ├─ HIT (fresh): return cached constraints
  │   └─ MISS or STALE: Claude extraction
  │       ├─ Fetch zoning context (pre-loaded per city)
  │       ├─ Claude prompt → structured JSON + confidence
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
Claude 2-sentence AI summary (claude-sonnet-4-6, 200 tokens)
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
| AI | Claude claude-sonnet-4-6 (Anthropic) | Extraction + analysis |
| Auth | JWT (python-jose) + bcrypt | Secure login |
| Cache | JSON file (jurisdiction_cache.json) | Zoning constraint cache |
| Audit Log | Append-only JSONL | Governance / traceability |
| Deployment | Docker Compose | Container orchestration |
| CI/CD | GitHub Actions | Automated build + deploy |
