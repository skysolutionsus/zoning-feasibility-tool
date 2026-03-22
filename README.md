# Housing Regulatory Intelligence Platform

**Sky Solutions | Federal AI Hackathon — March 2026**

An AI-powered platform for housing regulatory analysis and development feasibility intelligence. Condenses 3–6 weeks of manual research into under 3 minutes.

## Two Modes

### 1. Regulatory Intelligence (Primary)
Compare zoning environments across any US city for a standard multifamily project. Ten major cities are pre-seeded for instant results; additional cities are extracted live by Claude AI on first use. Powered by Claude AI constraint extraction with per-field confidence scores.

- **Regulatory Impact Score (RIS)** — 0–100 composite score per jurisdiction (density, height, parking, FAR, by-right approval)
- **Cross-Jurisdiction Comparison** — side-by-side analysis with peer ranking
- **What-If Policy Simulator** — adjust parking minimums, height limits, density caps, and FAR; instantly see unit yield and cost/unit impact
- **Cached extractions** — Claude extracts constraints from official zoning codes and caches results (30-day staleness threshold; manual Refresh available)

### 2. Parcel Analysis (Secondary)
Enter a parcel address and project type — receive a full feasibility report in under 3 minutes.

- FEMA flood zone check
- HUD Opportunity Zone + LIHTC eligibility
- EPA Brownfields flags
- FWS species/wetlands review
- Local zoning vs. program requirement conflict detection
- eCFR Title 24 regulatory citations

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- An [Anthropic API key](https://console.anthropic.com)

### Setup

```bash
# 1. Clone / navigate to project
cd "Zoning Feasibility"

# 2. Copy env file and add your Anthropic API key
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

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/compare` | Cross-jurisdiction comparison (any US city; 10 pre-seeded) |
| POST | `/api/simulate` | What-if policy simulation |
| POST | `/api/jurisdictions/{city}/refresh` | Force re-extract zoning constraints via Claude |
| POST | `/api/feasibility` | Parcel-level feasibility analysis |
| POST | `/api/auth/login` | JWT authentication |

## Demo Scenarios

### Regulatory Intelligence

1. Open the **Regulatory Intelligence** tab
2. Enter: 50-unit affordable multifamily, 60% AMI, 1-acre lot → **Compare Cities**
3. Result: Denver (RIS ~95) > Chicago (RIS ~86) > DC (RIS ~67)
4. Click **What-If** on Chicago: reduce parking 0.33 → 0.0 → see unit delta and cost savings
5. Click **What-If** on DC: note height limit is the binding constraint

### Parcel Analysis

| Scenario | Address | Expected Result |
|---|---|---|
| Green Light | 1200 4th St SW Washington DC 20024 | Feasible — OZ + LIHTC eligible |
| Yellow — Conflict | 3600 S Michigan Ave Chicago IL 60653 | Density conflict warning |
| Red Flag | 1900 19th St SE Washington DC 20020 | SFHA flood zone — blocking |

## Architecture

See [docs/architecture-diagram.md](docs/architecture-diagram.md) for the full system diagram.

```
React 18 Frontend (Vite + Tailwind)
    ↓ HTTPS / JWT
FastAPI Backend (Python 3.11)
    ├── Regulatory Intelligence Pipeline
    │     ├── jurisdiction_data.py  ← Claude extracts + caches zoning constraints
    │     ├── impact_score.py       ← Calculates RIS (5 components × 20pts)
    │     └── feasibility_model.py  ← Unit yield, parking footprint, cost/unit
    └── Parcel Analysis Pipeline
          ├── FEMA / HUD / Census / EPA / FWS / eCFR
          ├── conflict_detector.py
          └── claude_report.py
```

## Regulatory Impact Score Methodology

Five components, each scored 0–20 points (total: 0–100, higher = more permissive):

| Component | Max | Key Breakpoint |
|---|---|---|
| Density (units/acre) | 20 | ≥60 u/ac = 20 pts |
| Height (ft) | 20 | ≥100 ft = 20 pts |
| Parking (spaces/unit) | 20 | 0 spaces = 20 pts |
| FAR | 20 | ≥5.0 = 20 pts |
| By-Right Approval | 20 | By-right in all zones = 20 pts |

Full methodology: [docs/scoring-methodology.md](docs/scoring-methodology.md)

## Data Sources

### Regulatory Intelligence
| Source | Data |
|---|---|
| DC Office of Zoning — MU-4 | Pre-seeded, high confidence |
| Chicago Zoning Ordinance Ch. 17-6 — RM-5 | Pre-seeded, high confidence |
| Denver Zoning Code Art. 4 — U-MX-3 | Pre-seeded, high confidence |
| NYC Zoning Resolution — R8 | Pre-seeded, high confidence |
| LA LAMC — RD3 | Pre-seeded, high confidence |
| Houston Development Regs (no formal zoning) | Pre-seeded, high confidence |
| Phoenix Zoning Ordinance — R-4 | Pre-seeded, medium confidence |
| Philadelphia Code Title 14 — RM-1 | Pre-seeded, high confidence |
| San Antonio UDC — MF-33 | Pre-seeded, medium confidence |
| Dallas Development Code — MF-2(A) | Pre-seeded, medium confidence |
| Any other US city | Extracted live by Claude AI on first use |
| RSMeans 2024 City Cost Index | Regional construction cost estimates |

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

## Governance

- **Source citation on every output** — JSON sources block + AI model version on all outputs
- **Per-field confidence scores** — high/medium/low on every Claude-extracted constraint
- **Conflict detection** — local zoning vs. federal program requirements
- **Human review routing** — BLOCKING conflicts and low-confidence fields trigger banner
- **Staleness warnings** — zoning cache >30 days, other data >90 days
- **Audit log** — append-only JSONL at `backend/audit_logs/` for every report and simulation
- **Legal disclaimer** — appears on every report
- **No normative judgments** — RIS measures restrictiveness; it does not prescribe policy

See [docs/responsible-ai.md](docs/responsible-ai.md) for full AI governance documentation.

## Documentation

| Document | Description |
|---|---|
| [docs/architecture-diagram.md](docs/architecture-diagram.md) | Full system architecture and data flow |
| [docs/scoring-methodology.md](docs/scoring-methodology.md) | RIS formula, weights, breakpoints, assumptions |
| [docs/responsible-ai.md](docs/responsible-ai.md) | AI governance, confidence disclosure, limitations |
| [docs/agency-pilot-briefing.md](docs/agency-pilot-briefing.md) | Path to HUD PD&R agency pilot |

## Disclaimer

This tool is for research assistance only. It does not constitute legal advice. All AI-extracted constraints should be independently verified before making development, policy, or funding decisions.
