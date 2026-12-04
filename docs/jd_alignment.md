# Role alignment and engineering handover

Target: Expedia Group Data Scientist I, Competitive Intelligence, Yield and Analytics, based on the supplied JD. This is a portfolio mapping, not an assessment by Expedia.

| Workstream | Assigned scope / deliverable | Acceptance evidence |
|---|---|---|
| Data engineering | Seeded source generator, CSV contracts, SQL warehouse, date joins | 48 data checks, join row reconciliation, deterministic generation test |
| Competitive intelligence | Comparable rates, coverage, index, price-band and hotel watchlist | Missing-quote and denominator tests; market dashboard |
| Advertising analytics | CTR, CVR, CPC, CPA, ROAS, market/channel action triage | Ratio-of-sums unit tests; source-to-output reconciliation |
| Statistical analysis | A/B primary & guardrail, SRM, grouped-binomial regression | A/B decision tests, convergence and intervals, documented limitations |
| BI & stakeholder storytelling | Offline dashboard, executive brief, demo guide | Chromium smoke checks, filter scope, full-period inference labels |
| Senior integration/QA | Contract reviews, negative tests, default pipeline, GitHub packaging | 24 passed automated tests; reproducible CLI, CI definition, QA record |

The division is a workstream design; implementation and integration were completed by one AI assistant, not separate autonomous junior agents. Human review and independent reproduction are encouraged.

| Supplied JD competency | Where to demonstrate it |
|---|---|
| Extract, structure and combine multiple sources | `generate.py`, `quality.py`, `warehouse.py`, `sql/01_views.sql` |
| Descriptive statistics, probability and basic methods | `analytics.py`, `outputs/experiment_inference.csv` |
| Regression and measurement | `price_regression()`; explain odds ratios and selection bias |
| Clear charts and dashboards | `outputs/dashboard.html`; filters, price and funnel charts |
| Quality checks, documented code, peer review readiness | `tests/`, QA record, data dictionary, SQL comments |
| Business domain and stakeholder communication | `outputs/executive_brief.md`, opportunity queue, interview guide |
| Tableau willingness | Plotly is used here for portability; CSVs can be imported into Tableau. No Tableau workbook is claimed. |

Suggested peer-review questions: Are facts joined at the right grain? Are missing competitor quotes handled honestly? Are advertising and ranking denominators distinct? Is the guardrail specified independently of the results? Are causal claims supported? Are recommendations feasible and appropriately qualified?
