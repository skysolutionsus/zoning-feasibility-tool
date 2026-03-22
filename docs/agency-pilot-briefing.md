# Path to Agency Pilot — 5-Minute Briefing

**Sky Solutions | AI-Powered Housing Regulatory & Development Feasibility Intelligence**
**Federal AI Hackathon March 2026**

---

## The Problem (30 seconds)

Today, determining where to site affordable housing — and understanding the regulatory barriers involved — requires 3–6 weeks and $25,000–$50,000 in consultant fees. HUD program officers, state housing finance agencies, and planning departments are making billion-dollar grant and policy decisions based on manual research that is:

- **Inconsistent** — different analysts reach different conclusions from the same zoning codes
- **Slow** — pre-development feasibility timelines delay housing by months
- **Inaccessible** — smaller nonprofits and CDFIs can't afford the same research capacity as large developers

**The result:** capital flows to the path of least resistance, not the highest need.

---

## What We Built (60 seconds)

A **Housing Regulatory Intelligence Platform** that does three things:

**1. Quantifies Regulatory Burden**
We extract zoning constraints from official city codes using Claude AI, then compute a **Regulatory Impact Score (0–100)** per jurisdiction across five dimensions: density, height, parking, FAR, and by-right approval. Every constraint includes an AI confidence score and source citation.

**2. Enables Cross-Jurisdiction Comparison**
In under 3 minutes, a federal program officer can compare DC, Chicago, and Denver for a standard 50-unit LIHTC project — seeing which city has the lowest barriers, at what cost per unit, and why.

**3. Models Policy Change**
The What-If Simulator lets a municipal planning director move a slider — say, reducing parking minimums from 1.5 to 0 — and instantly see the projected impact: +18 units per acre, -$9,400 per unit in cost.

---

## Why This Is Different (30 seconds)

Three things set this apart from existing tools:

1. **AI extracts constraints from prose.** Zoning codes are PDFs and web pages, not structured data. We use Claude to extract and structure the data, with confidence scores disclosed on every field.

2. **Transparency is built in.** Every RIS score shows its components. Every AI finding links to its source. The scoring methodology is a public document. Judges can click to verify every number.

3. **It's honest about what AI can and can't do.** The system flags low-confidence extractions, displays data retrieval timestamps, and shows "Human Review Recommended" when findings are ambiguous. AI acts as a research tool, not an oracle.

---

## The Agency Pilot Path (90 seconds)

### Phase 0 — Proof of Concept (Complete)
- ✅ DC, Chicago, Denver covered with full pipeline
- ✅ Regulatory Impact Score with transparent methodology
- ✅ What-If Simulator for parking, height, density, FAR
- ✅ Parcel-level feasibility analysis with FEMA/HUD/EPA integration
- ✅ Full governance: sources, audit log, confidence scores, disclaimer

### Phase 1 — Agency Pilot (6 months, ~$800k)
**Target agency:** HUD Office of Policy Development and Research (PD&R) or a State Housing Finance Agency

**Deliverables:**
- Expand to 20 cities (top 10 HUD grant recipients by volume + 10 secondary markets)
- Add permitting complexity layer (average review times from HUD BUILD data)
- API endpoint for HUD grant scoring workflow integration
- FedRAMP Moderate authorization process initiated
- Section 508 accessibility compliance audit

**Staffing:** 2 engineers, 1 policy analyst, 1 UX researcher

**Success metrics:**
- 100 analyst-hours saved per quarter per agency user
- RIS scores cited in ≥3 grant evaluation memos
- < 5% error rate on constraint extraction vs. manual review

### Phase 2 — Enterprise Platform (18 months, ~$3.5M)
- Nationwide coverage: 500+ municipalities
- Real-time zoning amendment monitoring (webhook from city code publishers)
- Development timeline prediction model (permit → certificate of occupancy)
- Infrastructure overlay: transit access, school quality, utility capacity
- Multi-tenant SaaS with agency-level access controls
- White-label for State Housing Finance Agencies

---

## Why Now (30 seconds)

The federal government is deploying significant capital through the Inflation Reduction Act, CHIP and Science Act housing provisions, and HUD's annual $60B+ appropriation. The allocation of this capital is increasingly data-driven — but the underlying regulatory data is not yet quantified at scale.

A pilot at HUD PD&R could establish the first federal regulatory burden index for multifamily housing, enabling evidence-based "pro-housing" incentive programs and directly supporting the Administration's housing supply agenda.

The technology is ready. The data sources are public. The governance framework is built. The question is whether the agency is ready to pilot it.

---

## Ask

- 90-day evaluation pilot with HUD PD&R or one State HFA
- Access to 2–3 program officer users for feedback
- Data sharing agreement for ground-truth validation of AI extractions

**Contact:** Sky Solutions LLC | Federal AI Hackathon March 2026

---

*This briefing is for demonstration purposes. Cost estimates are indicative. Technology stack, API endpoints, and scoring methodology are documented in the technical deliverables.*
