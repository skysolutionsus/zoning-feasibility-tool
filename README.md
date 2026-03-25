# Housing Regulatory Intelligence Platform

**Sky Solutions | Federal AI Hackathon — March 2026**

An AI-powered platform for housing regulatory analysis and development feasibility intelligence. Condenses 3–6 weeks of manual research into under 3 minutes.

---

## What It Does

Policymakers, planners, and housing agencies need tools to quantify regulatory burden, compare development feasibility across jurisdictions, and model the impact of potential policy changes. This platform delivers exactly that — using LLMs to extract structured constraints from zoning codes and a transparent scoring model to make regulatory impact measurable and comparable.

**Two modes:**

### 1. Regulatory Intelligence (Primary)

Compare zoning environments across any US city for a standard multifamily project. Ten major cities are pre-seeded for instant results; additional cities are extracted live by AI on first use.

- **Regulatory Impact Score (RIS)** — 0–100 composite score per jurisdiction (density, height, parking, FAR, by-right approval)
- **Cross-Jurisdiction Comparison** — side-by-side analysis with peer ranking and bar chart
- **What-If Policy Simulator** — adjust parking minimums, height limits, density caps, and FAR; instantly see unit yield delta and cost/unit impact
- **Per-field confidence scores** — high/medium/low on every AI-extracted constraint, displayed in the UI

### 2. Parcel Analysis (Secondary)

Enter a parcel address and project type — receive a full feasibility report in under 3 minutes.

- FEMA flood zone check (NFHL MapServer)
- HUD Opportunity Zone + LIHTC eligibility
- EPA Brownfields flags
- FWS species/wetlands review
- Local zoning vs. program requirement conflict detection
- eCFR Title 24 regulatory citations

---

## MVP Requirements Alignment

This platform addresses all five required MVP capabilities:

| Requirement | Implementation | Key Files |
|---|---|---|
| **1. Regulatory Extraction (LLM)** | AI extracts structured constraints from zoning regulatory text; three-tier pipeline (see below) | `jurisdiction_data.py` |
| **2. Development Feasibility Modeling** | Unit yield under density/FAR/height constraints; parking footprint; cost/unit by region; what-if scenario simulation | `feasibility_model.py` |
| **3. Regulatory Impact Score** | 5-component composite score (0–100); transparent breakpoints; comparative peer ranking | `impact_score.py`, `docs/scoring-methodology.md` |
| **4. Cross-Jurisdiction Dashboard** | Side-by-side RIS comparison, bar chart, what-if sliders, winner banner | `JurisdictionComparison.jsx`, `WhatIfSimulator.jsx` |
| **5. Responsible AI & Transparency** | Per-field confidence scores, audit log, staleness warnings, human review triggers, source citations, legal disclaimer | `responsible-ai.md`, `audit_logs/` |

---

## How LLM Extraction Works

The platform uses a three-tier extraction pipeline:

### Tier 1 — Pre-Seeded Cities (10 major US cities)

For DC, Chicago, Denver, NYC, LA, Houston, Phoenix, Philadelphia, San Antonio, and Dallas:

1. Pre-collected regulatory text summaries were sourced from each city's official zoning code (e.g., DC Zoning Regulations MU-4, Chicago Ordinance Ch. 17-6, Denver Zoning Code Art. 4)
2. The AI receives this regulatory text and extracts a structured JSON schema of development constraints (min lot size, height, density, parking, FAR, setback, by-right status)
3. Each extracted field includes a confidence score (high/medium/low)
4. Results are cached for 30 days; a **Refresh** button triggers a live fetch of the source URL to supplement extraction with current page content

### Tier 2 — URL-Backed Cities (1,428 US cities)

For any US city in `backend/data/city_zoning_urls.json`:
1. The backend looks up the city's official zoning code URL
2. Fetches and strips the page content at request time
3. AI extracts constraints from the live document — treated as document-backed extraction
4. Results cached identically; Refresh re-fetches the source URL

### Tier 3 — Any Other US City (fallback)

For cities with no known URL:
1. AI identifies the most representative multifamily/mixed-use zoning district for that city
2. Extracts constraints from training knowledge, with confidence scores reflecting data currency
3. Results cached identically; Refresh re-runs extraction

### Extraction Prompt Design

The extraction prompt instructs the AI to return a structured JSON schema with `null` for unknown values and explicit confidence ratings. This converts unstructured zoning prose into machine-readable constraints without requiring a predefined schema per city.

### City URL Database

`backend/data/city_zoning_urls.json` contains official zoning code URLs for 1,428 US cities across all 50 states + DC, covering every city with a population over 25,000. Generated and verified using AI web search; spot-checked with `backend/scripts/verify_zoning_urls.py`.

See [`backend/app/services/jurisdiction_data.py`](backend/app/services/jurisdiction_data.py) for the full extraction prompt and three-tier logic.

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- An AI API key (set as `ANTHROPIC_API_KEY` in `.env`)

### Setup

```bash
# 1. Clone / navigate to project
cd "Zoning Feasibility"

# 2. Copy env file and add your API key
cp .env.example .env
# Edit .env — add ANTHROPIC_API_KEY

# 3. Start backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 4. Start frontend (new terminal)
cd ../frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

### Docker (alternative)

```bash
docker-compose up --build
```

---

## Demo Scenarios

### Regulatory Intelligence

1. Open the **Regulatory Intelligence** tab
2. Enter: 50-unit affordable multifamily, 60% AMI, 1-acre lot → **Compare Cities**
3. Result: Denver (RIS ~95) > Chicago (RIS ~86) > DC (RIS ~67)
4. Click **What-If** on Chicago: reduce parking from 0.33 → 0.0 → see unit delta and cost savings
5. Click **What-If** on DC: note height limit is the binding constraint

### Parcel Analysis

| Scenario | Address | Expected Result |
|---|---|---|
| Green Light | 1200 4th St SW Washington DC 20024 | Feasible — OZ + LIHTC eligible |
| Yellow — Conflict | 3600 S Michigan Ave Chicago IL 60653 | Density conflict warning |
| Red Flag | 1900 19th St SE Washington DC 20020 | SFHA flood zone — blocking |

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/compare` | Cross-jurisdiction comparison (any US city; 10 pre-seeded) |
| POST | `/api/simulate` | What-if policy simulation |
| POST | `/api/jurisdictions/{city}/refresh` | Force re-extract zoning constraints via AI (fetches live source) |
| POST | `/api/feasibility` | Parcel-level feasibility analysis |
| GET | `/api/cities` | List all 1,428 known US cities from the zoning URL database |
| POST | `/api/auth/login` | JWT authentication |

---

## Architecture

See [docs/architecture-diagram.md](docs/architecture-diagram.md) for the full system diagram.

```
React 18 Frontend (Vite + Tailwind)
    ↓ HTTPS / JWT
FastAPI Backend (Python 3.11)
    ├── Regulatory Intelligence Pipeline
    │     ├── jurisdiction_data.py  ← Three-tier AI extraction + 30-day cache
    │     ├── city_zoning_urls.json ← Official zoning URLs for 1,428 US cities
    │     ├── impact_score.py       ← RIS calculator (5 components × 20pts)
    │     └── feasibility_model.py  ← Unit yield, parking footprint, cost/unit
    └── Parcel Analysis Pipeline
          ├── FEMA / HUD / Census / EPA / FWS / eCFR APIs
          ├── conflict_detector.py  ← Local zoning vs. federal program conflicts
          └── ai_report.py          ← AI synthesis with source citations
```

---

## Regulatory Impact Score Methodology

Five components, each scored 0–20 points (total: 0–100, higher = more permissive):

| Component | Max | Key Breakpoint | Rationale |
|---|---|---|---|
| Density (units/acre) | 20 | ≥60 u/ac = 20 pts | HUD OHPE research threshold |
| Height (ft) | 20 | ≥100 ft = 20 pts | Mid-rise urban multifamily threshold |
| Parking (spaces/unit) | 20 | 0 spaces = 20 pts | Parking elimination = max buildable area |
| FAR | 20 | ≥5.0 = 20 pts | Harvard JCHS high-density benchmark |
| By-Right Approval | 20 | By-right in all zones = 20 pts | Discretionary review adds 6–18 months |

Scoring methodology is fully transparent and explainable — no black box. Full documentation: [docs/scoring-methodology.md](docs/scoring-methodology.md)

---

## Data Sources

### Regulatory Intelligence
| Source | Data | Confidence |
|---|---|---|
| DC Office of Zoning — MU-4 | Pre-seeded regulatory text | High |
| Chicago Zoning Ordinance Ch. 17-6 — RM-5 | Pre-seeded regulatory text | High |
| Denver Zoning Code Art. 4 — U-MX-3 | Pre-seeded regulatory text | High |
| NYC Zoning Resolution — R8 | Pre-seeded regulatory text | High |
| LA LAMC — RD3 | Pre-seeded regulatory text | High |
| Houston Development Regs | Pre-seeded regulatory text | High |
| Phoenix Zoning Ordinance — R-4 | Pre-seeded regulatory text | Medium |
| Philadelphia Code Title 14 — RM-1 | Pre-seeded regulatory text | High |
| San Antonio UDC — MF-33 | Pre-seeded regulatory text | Medium |
| Dallas Development Code — MF-2(A) | Pre-seeded regulatory text | Medium |
| 1,428 US cities (city_zoning_urls.json) | Live-fetched from official zoning code URLs | Medium/High |
| Any other US city | AI training knowledge (fallback) | Medium/Low |
| RSMeans 2024 City Cost Index | Regional construction cost estimates | High |

### Parcel Analysis
| Source | Auth |
|---|---|
| Census Geocoder | None |
| FEMA NFHL MapServer | None |
| HUD eGIS (OZ, LIHTC) | None |
| Census ACS 5-Year | API key (free) |
| EPA ACRES Brownfields | None |
| FWS IPaC + NWI | None |
| eCFR Title 24 | None |

All data sources are publicly accessible. No proprietary or MLS data is used.

---

## Governance

- **Source citation on every output** — JSON sources block with extraction date on all outputs
- **Per-field confidence scores** — high/medium/low on every AI-extracted constraint, visible in UI
- **Conflict detection** — local zoning vs. federal program requirements (DC and Chicago in MVP)
- **Human review routing** — BLOCKING conflicts and low-confidence fields trigger a review banner
- **Staleness warnings** — zoning cache >30 days, other data >90 days
- **Audit log** — append-only JSONL at `backend/audit_logs/` for every report and simulation
- **Legal disclaimer** — appears on every report and comparison output
- **No normative judgments** — RIS measures restrictiveness; it does not prescribe policy
- **Modeling assumptions disclosed** — all feasibility model constants documented in responsible-ai.md

See [docs/responsible-ai.md](docs/responsible-ai.md) for full AI governance documentation.

---

## Expansion Path

### Phase 1 — Policy & Planning Pilot (6 months, ~$800K)
- Expand pre-seeded regulatory text coverage beyond 10 major cities
- Automated staleness monitoring and zoning amendment detection
- Permitting complexity overlay (permit volume, timeline data)
- FedRAMP Moderate authorization
- Full Section 508 / WCAG 2.1 AA accessibility audit (WCAG AA already implemented in MVP)
- Integration into HUD PD&R grant evaluation workflow

### Phase 2 — Enterprise Regulatory Intelligence Platform (18 months, ~$3.5M)
- 500+ municipalities with continuous regulatory ingestion pipeline
- Real-time zoning amendment monitoring via municipal RSS/API feeds
- Development timeline prediction modeling
- Infrastructure and environmental overlay integration (transit, schools, utilities)
- API access for housing stakeholders and state housing finance agencies
- Nationwide zoning database with ground-truth validation from agency pilot users

---

## Limitations & Known Gaps

| Limitation | Impact | Mitigation |
|---|---|---|
| Pre-seeded cities use representative zones only | Doesn't capture full intra-city variation | RIS covers the most common multifamily zone; stated in methodology |
| Cities outside pre-seeded 10 use live URL fetch or AI training knowledge | Data may not reflect recent amendments | Three-tier confidence scoring; staleness warnings in UI |
| Conflict detection covers DC + Chicago only in MVP | Incomplete for other cities | Noted in docs; extension path defined |
| No permitting complexity index | RIS doesn't capture process friction | Documented gap; Phase 1 target |
| Feasibility model uses regional cost averages | City-specific variation not captured | RSMeans CCI used; assumptions disclosed |

---

## Documentation

| Document | Description |
|---|---|
| [docs/architecture-diagram.md](docs/architecture-diagram.md) | Full system architecture and data flow |
| [docs/scoring-methodology.md](docs/scoring-methodology.md) | RIS formula, weights, breakpoints, assumptions, citations |
| [docs/responsible-ai.md](docs/responsible-ai.md) | AI governance, confidence disclosure, limitations, review triggers |
| [docs/agency-pilot-briefing.md](docs/agency-pilot-briefing.md) | Path to HUD PD&R agency pilot — problem, solution, ask |

---

## Disclaimer

This tool is for research assistance only. It does not constitute legal advice. All AI-extracted constraints should be independently verified against official zoning code sources before making development, policy, or funding decisions.
