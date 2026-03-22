# Regulatory Impact Score (RIS) — Scoring Methodology v1.0

**Sky Solutions | Federal AI Hackathon March 2026**

---

## Purpose

The Regulatory Impact Score (RIS) is a composite 0–100 score that quantifies how permissive a jurisdiction's zoning environment is for multifamily affordable housing development. A higher score indicates fewer regulatory barriers.

The score is designed to be:
- **Transparent** — every component is disclosed with its weight and breakpoints
- **Explainable** — each sub-score can be traced to a specific regulatory variable
- **Comparable** — enables cross-jurisdiction ranking on a common scale
- **Updatable** — constraints are extracted from live regulatory sources and cached with timestamps

---

## Scoring Components (5 × 20 points = 100 total)

### 1. Density Score (0–20 pts)
Measures the maximum residential units allowed per acre.

| Max Units/Acre | Score |
|---|---|
| ≥ 60 | 20 |
| 40–59 | 15 |
| 25–39 | 10 |
| 15–24 | 5 |
| < 15 | 0 |

**Rationale:** LIHTC viability generally requires ≥ 20 units/acre. HUD 221(d)(4) efficiency thresholds are density-sensitive. Higher density = more units on constrained urban sites.

### 2. Height Score (0–20 pts)
Measures the maximum building height in feet.

| Max Height (ft) | Score |
|---|---|
| ≥ 100 | 20 |
| 75–99 | 16 |
| 50–74 | 12 |
| 40–49 | 6 |
| < 40 | 0 |

**Rationale:** Height limits directly cap unit counts on small lots. The DC Heights Act (1910) is a well-documented case of a height limit suppressing supply — most DC zones are capped at 50–90 ft.

### 3. Parking Score (0–20 pts)
Measures minimum parking spaces required per residential unit.

| Min Spaces/Unit | Score |
|---|---|
| 0.0 | 20 |
| 0.01–0.49 | 15 |
| 0.5–0.99 | 10 |
| 1.0–1.49 | 5 |
| ≥ 1.5 | 0 |

**Rationale:** Each surface parking space consumes ~330 sq ft of land including drive aisle (VTPI 2024). At 1.0 spaces/unit, parking can consume 20–30% of buildable area on a 1-acre multifamily site, directly reducing unit yield. Denver's 2023 elimination of parking minimums in urban zones is reflected in its score.

### 4. Floor Area Ratio Score (0–20 pts)
Measures the maximum ratio of total floor area to lot area.

| Max FAR | Score |
|---|---|
| ≥ 5.0 | 20 |
| 3.5–4.99 | 15 |
| 2.0–3.49 | 10 |
| 1.0–1.99 | 5 |
| < 1.0 | 0 |

**Rationale:** FAR directly caps buildable floor area regardless of height. A FAR of 1.0 on a 1-acre site allows only 43,560 sq ft of floor area — approximately 50 units at 850 sq ft average. A FAR of 5.0 allows 250+ units.

### 5. By-Right Approval Score (0–20 pts)
Measures whether multifamily housing is allowed without discretionary review.

| Approval Type | Score |
|---|---|
| By-right in all zones | 20 |
| By-right in most zones | 15 |
| By-right in some zones | 10 |
| Special permit required | 5 |
| Prohibited or variance required | 0 |

**Rationale:** Discretionary review adds 6–18 months and $50k–$500k in pre-development costs (Furth & Gray, Mercatus Center 2019). By-right approval certainty enables smaller developers and nonprofits to compete.

---

## Data Sources

| Jurisdiction | Zone | Primary Source | Extraction Method |
|---|---|---|---|
| Washington DC | MU-4 | DC Zoning Regs (dcoz.dc.gov) | Claude claude-sonnet-4-6 |
| Chicago IL | RM-5 | Chicago Zoning Ordinance Ch. 17-6 | Claude claude-sonnet-4-6 |
| Denver CO | U-MX-3 | Denver Zoning Code Art. 4, Div. 4.4 | Claude claude-sonnet-4-6 |

Constraints are extracted by Claude from official zoning code text. Each field includes a confidence level (high/medium/low) based on how explicitly the value is stated in the source.

---

## Pilot City Scores (March 2026)

| City | Zone | Density | Height | Parking | FAR | By-Right | **Total RIS** |
|---|---|---|---|---|---|---|---|
| Denver | U-MX-3 | 20 | 20 | 20 | 20 | 15 | **95** |
| Chicago | RM-5 | 20 | 16 | 15 | 20 | 15 | **86** |
| DC | MU-4 | 15 | 12 | 15 | 15 | 10 | **67** |

*Note: Scores reflect representative multifamily zones. Other zones in each city may score differently.*

---

## Limitations and Assumptions

1. **Representative zone only.** Each city is characterized by one representative multifamily zone. Cities have many zone types; this score reflects the zone most likely to host affordable multifamily in each city's core.

2. **Constraints are extracted, not surveyed.** AI extraction achieves high confidence for explicit numerical limits but medium confidence for categorical rules like by-right approval.

3. **No permitting complexity overlay.** Processing times, fee schedules, and community review processes are not yet scored. These are real barriers not captured in the current RIS.

4. **Context matters.** A high RIS does not guarantee project viability — land costs, infrastructure availability, community opposition, and market conditions are outside the scope of this model.

5. **Equal weighting.** All five components are weighted equally at 20 points. Alternative weighting schemes (e.g., prioritizing parking, which is currently most actionable for reform) are possible and would be refined in production use.

---

## References

- Furth, S. & Gray, C. (2019). *Regulation and the High Cost of Housing.* Mercatus Center.
- Harvard JCHS (2023). *The State of the Nation's Housing.* Cross-city zoning benchmarks.
- HUD OHPE (2022). *Regulatory Barriers Clearinghouse.* Federal regulatory burden framework.
- Victoria Transport Policy Institute (2024). *Parking Requirements and Land Use.*
- Denver Community Planning (2023). *Denver Zoning Code Amendment — Parking Minimums.*
