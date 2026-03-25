# Responsible AI Considerations

**Sky Solutions | Federal AI Hackathon March 2026**
**AI-Powered Housing Regulatory & Development Feasibility Intelligence**

---

## 1. AI Role and Limitations

This system uses AI as a **research assistant**, not a legal or regulatory authority.

Every AI-generated output is explicitly framed as:
- A research aid to support human planners, not a decision-making system
- Subject to independent verification before any development, policy, or funding decision
- Disclosed as AI-generated with the extraction date visible on every output

**What the AI does:**
- Extracts structured regulatory constraints from zoning code text
- Generates plain-English summaries of cross-jurisdiction comparisons
- Produces feasibility narratives with source citations

**What the AI does NOT do:**
- Make legal determinations or regulatory interpretations
- Certify zoning compliance or permit eligibility
- Replace licensed land-use attorneys, planners, or surveyors

---

## 2. LLM Extraction Confidence Disclosure

Every zoning constraint extracted by AI includes a **per-field confidence score**:

| Level | Meaning |
|---|---|
| **High** | Value is explicitly stated as a number or clear categorical rule in the source text |
| **Medium** | Value is inferred from context, typical district standards, or partially explicit language |
| **Low** | Value is approximated or not found in the primary source — cross-check required |

Confidence scores are displayed in the UI on every field in the "AI Extraction Details" panel. Users can see exactly which fields have high vs. low confidence before acting on a comparison.

---

## 3. Modeling Assumptions — Disclosed

The feasibility model makes the following explicit assumptions, displayed on every simulation result:

| Assumption | Value | Source |
|---|---|---|
| Average unit size | 850 sq ft | HUD affordable housing cost studies |
| Building efficiency | 82% net/gross | Industry standard for mid-rise multifamily |
| Parking stall footprint | 330 sq ft | VTPI (includes drive aisle) |
| Lot coverage | 70% | Conservative urban assumption |
| Height-to-floors conversion | 12 ft/floor | Standard floor-to-floor height |
| DC construction cost | $320/sq ft | RSMeans 2024 City Cost Index |
| Chicago construction cost | $280/sq ft | RSMeans 2024 City Cost Index |
| Denver construction cost | $300/sq ft | RSMeans 2024 City Cost Index |

These assumptions are planning-level estimates. Site-specific feasibility requires professional pro forma analysis.

---

## 4. Avoidance of Normative Policy Judgments

The system is designed to **quantify** regulatory impact, not prescribe policy outcomes.

- The Regulatory Impact Score measures restrictiveness relative to peer cities — it does not label any score as "good" or "bad"
- The What-If Simulator shows the projected impact of regulatory changes without advocating for specific reforms
- AI narrative summaries describe findings in neutral, factual language
- No output includes recommendations to adopt or reject specific zoning policies

Zoning regulations serve important planning purposes. The system's role is to make their development impact measurable and transparent, not to argue for deregulation.

---

## 5. Data Freshness and Staleness Controls

| Data Type | Staleness Threshold | Action |
|---|---|---|
| Zoning constraints (cached) | 30 days | Display warning; offer Refresh button |
| eCFR Title 24 federal regs | 24 hours | Always fetched fresh at report time |
| ACS demographic data | 90 days | Display staleness warning |
| FEMA flood zone data | 90 days | Display staleness warning |

Every data point displayed includes a retrieval timestamp. Users can force re-extraction of zoning constraints at any time via the Refresh button on each city card.

---

## 6. Audit Trail and Traceability

Every report and simulation result is logged to an append-only audit log (`backend/audit_logs/`) containing:
- Timestamp
- Input parameters (jurisdiction, project type, what-if variables)
- AI model used (LLM extraction)
- Key outputs (RIS scores, unit deltas)

This log supports federal data governance requirements for public agency deployment and enables post-hoc review of AI-generated outputs.

---

## 7. No Proprietary Data

All data sources are publicly accessible:
- City zoning codes (official municipal portals)
- FEMA NFHL (hazards.fema.gov)
- HUD eGIS and LIHTC datasets (egis.hud.gov)
- Census ACS 5-Year (api.census.gov)
- eCFR Title 24 (ecfr.gov)
- EPA ACRES Brownfields (geodata.epa.gov)
- FWS NWI and IPaC (fwspublicservices.wim.usgs.gov)
- RSMeans cost data (public summary figures only)

No proprietary MLS data, private transaction data, or confidential regulatory information is used.

---

## 8. Human Review Triggers

The system automatically flags outputs for human review when:

1. Any AI-extracted constraint has confidence = "low"
2. A BLOCKING regulatory conflict is detected (e.g., SFHA flood zone + HUD funding)
3. The AI narrative includes an ambiguous regulatory interpretation
4. Zoning constraint data is older than 30 days

When flagged, a "Human Review Recommended" banner is displayed with an explanation of the specific ambiguity.

---

## 9. Limitations for Federal Deployment

Before deploying in a federal agency context, the following enhancements would be required:

1. **Nationwide coverage** — MVP pre-seeds 10 cities with curated regulatory text; 1,428 cities served via live URL fetch
2. **Professional review workflow** — integration with licensed planner sign-off
3. **FedRAMP compliance** — cloud infrastructure certification
4. **Section 508 accessibility** — WCAG 2.1 AA implemented in MVP; full audit required before agency deployment
5. **PIA/SORN** — Privacy Impact Assessment for user data handling
6. **Model card** — formal documentation of AI model capabilities and limitations per NIST AI RMF
