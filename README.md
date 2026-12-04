# Travel Advertising & Competitive Intelligence Analytics

**Author: Vinay Mandora**

End-to-end data science and business intelligence case study for an online travel marketplace.

![Python](https://img.shields.io/badge/Python-3.11--3.13-3776AB?logo=python&logoColor=white) ![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white) ![Plotly](https://img.shields.io/badge/BI-Plotly-3F4F75?logo=plotly&logoColor=white) ![Data](https://img.shields.io/badge/Data-Synthetic-lightgrey)

## Project overview

Travel marketplaces must balance competitive hotel prices, efficient advertising spend, and a search experience that converts traveller interest into bookings. A high click-through rate does not necessarily translate into more bookings, and a high return on advertising spend does not necessarily indicate incremental revenue.

This project builds a reproducible analytics pipeline that integrates hotel inventory, competitor price quotes, advertising performance and randomized search-session data. It uses SQL, Python, statistical inference and interactive visualization to identify commercial opportunities and support decisions for advertising, partner supply and product teams.

The objective is to turn fragmented data into reliable, actionable insights rather than simply report metrics.

> **Data disclosure:** This is an independent, AI-assisted portfolio case study using reproducible synthetic data. It is not affiliated with Expedia Group and does not use proprietary Expedia data. Findings demonstrate analytical methodology and decision-making; they are not actual industry results.

## Dashboard preview

![Interactive travel intelligence dashboard](docs/dashboard-preview.png)

The interactive dashboard covers advertising efficiency, market trends, competitor pricing, ranking experiment results and commercial opportunities. Advertising views support market, channel, device and week filters; pricing views support market and week; search views support market, device and week. Statistical inference and opportunity recommendations are clearly labelled as full-period results.

## Business problems and questions

| Business problem | Business question | Analytical solution | Decision supported |
|---|---|---|---|
| Inefficient advertising spend | Which channels and markets deliver the strongest returns and lowest acquisition costs? | Funnel analysis, aggregated CTR, CVR, CPC, CPA and ROAS | Identify campaigns for audit and controlled incremental-budget tests |
| Weak price competitiveness | Which destinations and hotels are overpriced against comparable competitor offers? | Hotel-day price index, parity bands, competitor quote coverage and market benchmarking | Prioritize hotel rate-parity and supply investigations |
| Uncertain conversion drivers | Is a higher relative hotel price associated with lower booking conversion after adjusting for other factors? | Grouped-binomial logistic regression with hotel-cluster robust standard errors | Identify pricing-related conversion risks without claiming causation |
| Clicks versus bookings | Does booking-focused hotel ranking improve booking conversion without materially harming engagement? | Randomized A/B simulation, proportion tests, confidence intervals and guardrail evaluation | Decide whether a ranking change is a rollout candidate |
| Fragmented and unreliable data | Can insights be trusted when multiple sources are combined? | Schema validation, referential integrity, funnel constraints, coverage checks and join reconciliation | Prevent misleading KPIs and reject invalid extracts |

## Data and analytical scope

The default simulation covers 6 January–30 March 2025 (84 days) across London, Paris, Barcelona, Rome, Amsterdam and Lisbon. All financial values are denominated in GBP.

| Source | Records | Purpose |
|---|---:|---|
| `hotels.csv` | 48 | Fictional hotel attributes and market information |
| `offers.csv` | 4,032 | Daily hotel prices and offer attributes |
| `competitor_quotes.csv` | 11,003 | Comparable competitor prices |
| `advertising.csv` | 24,192 | Impressions, clicks, bookings, spend and attributed revenue |
| `search_sessions.csv` | 30,240 | Randomized ranking experiment assignments and outcomes |

The advertising data represents over 18 million simulated impressions. The advertising and search experiment datasets represent separate populations and their bookings must not be added together.

See the [data dictionary](docs/data_dictionary.md) for table definitions and the [methodology](docs/methodology.md) for simulation assumptions.

## Technology stack

| Technology | Application |
|---|---|
| Python | Modular ETL, pipeline orchestration and analytics |
| Pandas | Cleaning, transformations, aggregation and data manipulation |
| NumPy | Seeded data generation and probability-based simulation |
| SQL / SQLite | Relational warehouse, joins, analytical views and business queries |
| SciPy | Statistical hypothesis testing and sample-ratio mismatch checks |
| Statsmodels | Logistic regression, statistical inference and confidence intervals |
| Plotly | Interactive, offline HTML dashboard |
| Pytest | Automated unit, integration and invalid-input tests |
| Playwright / Chromium | Optional browser-level dashboard smoke testing |
| GitHub Actions | Configured CI workflow for automated pipeline and tests |

## Analytical techniques

### 1. Data engineering and quality assurance

Five source tables are generated deterministically, validated and loaded into SQLite. SQL aggregates competitor quotes to a single hotel-day benchmark before joining them to advertising and search data. This prevents many-to-many join fanout and inflated bookings or revenue.

Validation covers duplicate keys, missing values, referential integrity, valid prices, currencies, funnel consistency and competitor coverage. Invalid extracts fail before analytical reporting.

### 2. Advertising performance and funnel analysis

KPIs are calculated using ratios of sums, not averages of subgroup ratios. Undefined ratios are reported as missing rather than zero.

| KPI | Formula |
|---|---|
| Click-through rate (CTR) | Clicks / impressions |
| Click-to-book conversion rate (CVR) | Bookings / clicks |
| Cost per click (CPC) | Advertising spend / clicks |
| Cost per acquisition (CPA) | Advertising spend / bookings |
| Gross booking value ROAS | Attributed gross booking value / spend |
| Platform ROAS | Attributed platform revenue / spend |
| Contribution proxy | Platform revenue − advertising spend (not profit) |

Performance is segmented by market, channel, device and week to identify commercial opportunities. Historical attributed ROAS is not interpreted as causal incrementality.

### 3. Competitive intelligence and price benchmarking

The competitive price index is calculated as:

`Price index = 100 × own hotel rate / mean comparable competitor rate`

An index of 100 indicates parity. Values below 95 indicate below-market prices; values above 105 indicate above-market prices. At least two comparable competitor quotes are required; missing coverage is treated as unknown, not parity. Market indices are equal-weighted averages of covered hotel-days.

### 4. Regression analysis

A grouped-binomial logistic generalized linear model estimates the association between relative hotel price and the probability of booking conditional on an advertising click. The model adjusts for market, channel, device, week, weekend, hotel stars and guest rating, with cluster-robust standard errors at hotel level.

The model reports odds ratios, confidence intervals, convergence and exclusions. It is an explanatory association model, not a causal pricing experiment or a production prediction model.

### 5. A/B testing and statistical inference

The experiment simulates randomly assigned search sessions under two ranking policies:

- **Control:** choose the hotel with the highest simulated click probability.
- **Treatment:** choose the hotel with the highest simulated booking probability (click probability multiplied by conditional booking probability).

The primary outcome is bookings per assigned session. The analysis uses a two-sided proportions z-test, Newcombe 95% confidence intervals, a chi-square sample-ratio mismatch check, and a click-rate guardrail allowing a maximum 2 percentage-point loss. Gross booking value per session is a secondary outcome evaluated using Welch inference.

A rollout candidate must demonstrate a positive lower confidence bound for booking lift, pass the click-rate guardrail and have no sample-ratio mismatch flag. The ranking policies use simulated probabilities, not trained ranking models.

## Architecture

```mermaid
flowchart LR
    H[Hotel inventory] --> V[Python validation]
    P[Own and competitor rates] --> V
    A[Advertising data] --> V
    S[Search experiment] --> V
    V --> W[(SQLite warehouse)]
    W --> K[SQL KPIs and price benchmarks]
    W --> M[Statistical inference and regression]
    K --> O[Commercial opportunity rules]
    M --> D[Plotly dashboard and executive brief]
    O --> D
```

## Key findings and business recommendations

The following results are from the default seeded simulation, not actual commercial performance.

| Finding | Simulated result | Recommended action |
|---|---|---|
| Advertising efficiency | £1.74M spend, £3.56M attributed platform revenue, 2.05× overall platform ROAS | Use the dashboard to screen opportunities for incremental-budget testing |
| Channel performance | Metasearch ROAS 2.32× versus Display 1.89× | Test a capped Metasearch budget increase with a randomized holdout; audit Display targeting and costs |
| Competitive pricing | Amsterdam price index 108.7; 75.1% of covered hotel-days above market | Review comparable hotel offers and availability with supply partners |
| Price and conversion | Odds ratio 0.764 per 10-point price index increase (95% CI 0.752–0.776) | Investigate price competitiveness; do not infer a causal effect |
| Ranking conversion | Booking rate increased from 5.24% to 6.20% (+0.96 pp; +18.3% relative; p = 0.000326) | Recognize positive booking lift but evaluate the engagement guardrail |
| Ranking guardrail | Click rate decreased by 2.01 pp (95% CI −3.13 to −0.90 pp) | **Do not roll out yet**: the lower confidence bound fails the −2 pp guardrail |

The central business insight is that optimizing a single metric can lead to poor decisions. The ranking treatment improves bookings in the simulation, but fails the engagement constraint; high historical ROAS similarly does not prove incremental returns.

A generated [executive brief](outputs/executive_brief.md) provides the full set of findings and recommendations.

## Getting started

### Quick demo

If using the downloadable project release, extract the archive and open `outputs/dashboard.html` in a browser. The prebuilt dashboard embeds its data and chart library and can run offline.

### Rebuild from source

Requirements: Python 3.11–3.13. Open a terminal in the repository root (the directory containing `run.py`).

```bash
python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

Install dependencies, execute the pipeline and run tests:

```bash
python -m pip install -r requirements.txt
python run.py
python -m pytest -q
```

No database server, API credentials or external data downloads are required. The pipeline generates source CSVs, validates them, builds the SQLite warehouse, executes the analyses and writes the dashboard and executive report.

Open `outputs/dashboard.html` after execution. If local browser restrictions prevent opening it directly, serve the repository locally:

```bash
python -m http.server 8000 --bind 127.0.0.1
```

Visit <http://127.0.0.1:8000/outputs/dashboard.html>.

To preserve existing schema-compatible input data, run `python run.py --reuse-data`. To generate an alternative scenario, run `python run.py --seed 27 --days 84 --sessions-per-market-day 60`. Results may differ from the default scenario.

## Repository structure

```text
travel-intelligence/
├── README.md
├── LICENSE
├── requirements.txt
├── pyproject.toml
├── run.py
├── src/travel_intelligence/
│   ├── generate.py       # Synthetic source data generation
│   ├── quality.py        # Data contracts and validation
│   ├── warehouse.py      # SQLite warehouse and reconciliation
│   ├── analytics.py      # KPIs, regression, A/B testing and recommendations
│   ├── dashboard.py      # Interactive HTML dashboard
│   ├── report.py         # Executive reporting
│   └── pipeline.py       # End-to-end orchestration
├── sql/                  # Analytical views and business queries
├── data/raw/             # Generated source CSVs
├── outputs/              # Generated dashboard, warehouse and reports
├── tests/                # Automated unit and integration tests
├── scripts/              # Browser smoke tests
├── docs/                 # Methodology, data dictionary and dashboard preview
└── .github/workflows/    # CI workflow
```

Large generated files (raw CSVs, warehouse and HTML dashboard) are excluded from ordinary Git commits. Rebuild them using `python run.py`, or distribute the prebuilt outputs through a release archive.

## Testing and reproducibility

The packaged reference build passed 24 automated tests and 48 source data validation checks. SQL join counts reconciled, the regression converged, and dashboard smoke tests in Chromium reported zero page errors.

```bash
python -m pytest -q
```

Optional browser verification after rebuilding the default scenario:

```bash
python -m pip install playwright
python -m playwright install chromium
python scripts/browser_smoke.py
```

GitHub Actions is configured but has not been verified on a published repository. See [QA notes](docs/qa.md) for the tested environment and known limitations.

## Skills demonstrated

- Data extraction, relational integration, SQL filtering, joins and aggregation.
- Descriptive statistics, probability, regression and experiment measurement.
- Travel advertising analytics, competitive pricing and commercial decision support.
- Dashboard design, stakeholder communication and actionable recommendations.
- Code documentation, data quality assurance, automated testing and reproducibility.

## Limitations and future development

This portfolio project deliberately uses synthetic source data with planted relationships. Real deployment would require authorized competitor rate feeds, reliable attribution and commission data, currency and refund handling, and actual randomized experiments with appropriate user-level assignment, power calculations and instrumentation. The opportunity rules are screening heuristics, not an automated budget optimizer. The results do not establish real-world price causality or advertising incrementality.

## References and inspiration

The implementation is an original AI-assisted case study inspired by the analytical concepts in these public projects, rather than a copy or merge of their source code:

- [Hotel Ranking Optimization — Click vs. Booking Trade-off Analysis](https://github.com/MIHIRY/Hotel-Ranking-Optimization-Click-vs.-Booking-Trade-off-Analysis)
- [Digital Advertising Campaign Performance Analytics](https://github.com/shreyas1520/Digital-Advertising-Campaign-Performance-Analytics)
- [Hotel Price Analyzer](https://github.com/Buffonite/hotel-price-analyzer)

The [Expedia Personalized Hotel Search competition dataset](https://www.kaggle.com/competitions/expedia-personalized-sort/data) is a potential extension for search analytics; it is not used or redistributed in this project.

## Author and license

**Vinay Mandora** — Data Science Portfolio Project

AI-assisted development and documentation. Distributed under the [MIT License](LICENSE).
