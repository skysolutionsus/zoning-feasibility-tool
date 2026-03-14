# Zoning & Federal Program Feasibility Co-Pilot

**Sky Solutions | Federal AI Hackathon — March 2026**

An AI-powered tool that lets a HUD program officer or affordable housing developer input a parcel address and proposed project type, then instantly receive a comprehensive feasibility report — condensing 3-6 weeks of manual research into under 3 minutes.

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

## Demo Scenarios

| Scenario | Address | Expected Result |
|---|---|---|
| ✅ Green Light | 1200 4th St SW Washington DC 20024 | Feasible — OZ + LIHTC eligible |
| ⚠️ Yellow — Conflict | 3600 S Michigan Ave Chicago IL 60653 | Density conflict warning |
| 🚫 Red Flag | 1900 19th St SE Washington DC 20020 | SFHA flood zone — blocking |

## Architecture

```
User Input (address + project type)
    ↓
Census Geocoder → lat/lng + FIPS codes
    ↓
Parallel Data Fetch (async):
  ├── FEMA NFHL (flood zone + FIRM date)
  ├── HUD eGIS (OZ, LIHTC nearby)
  ├── Census ACS (demographics)
  ├── EPA ACRES (brownfields)
  ├── FWS IPaC + NWI (species, wetlands)
  ├── City Zoning GIS (DC/Chicago/Denver)
  └── eCFR API (Title 24 version)
    ↓
Rule-based: Program Matching + Conflict Detection
    ↓
Claude API (claude-sonnet-4-6) → Feasibility Report
    ↓
Audit Log → Display with Citations + Disclaimer
```

## Data Sources (All Verified March 2026)

| Source | URL | Auth |
|---|---|---|
| Census Geocoder | geocoding.geo.census.gov/geocoder | None |
| FEMA NFHL | hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer | None |
| HUD eGIS | egis.hud.gov/arcgis/rest/services | None |
| HUD OZ | services.arcgis.com/VTyQ9soqVukalItT/.../Opportunity_Zones | None |
| HUD USER API | huduser.gov/hudapi/public | Bearer token (free) |
| Census ACS | api.census.gov/data | API key (free) |
| EPA ACRES | geodata.epa.gov/arcgis/rest/services/OEI/FRS_INTERESTS | None |
| FWS IPaC | ipac.ecosphere.fws.gov/location/api/resources | None |
| FWS NWI | fwspublicservices.wim.usgs.gov/.../Wetlands/MapServer | None |
| eCFR | ecfr.gov/api/versioner/v1 | None |

## Federal Governance Compliance (Issue 4)

- **Source citation on every output** — JSON sources block in every Claude response
- **Regulation version/date tracking** — retrieval timestamps logged with every API call
- **Conflict detection** — rule-based: local density/height vs. program minimums
- **Human review routing** — BLOCKING conflicts trigger "Human Review Recommended" banner
- **Staleness warnings** — data >90 days triggers inline warning
- **Legal disclaimer** — appears on every report
- **eCFR freshness** — Title 24 amendment date pulled fresh at report generation time (never cached >24h)
- **Audit log** — append-only JSONL log of every report, all sources, all timestamps

## Disclaimer

This tool is for research assistance only. It does not constitute legal advice. Users must independently verify all regulatory citations before making development decisions.
