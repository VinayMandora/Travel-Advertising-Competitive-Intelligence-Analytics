# Travel Advertising & Competitive Intelligence Analytics

**End-to-end portfolio case study | Python · SQL · SQLite · statistical inference · interactive Plotly BI**

> Independent simulation, inspired by real online travel marketplace decisions. Not affiliated with Expedia Group. All bundled data is synthetic; findings are demonstrations, not real commercial outcomes.

![Dashboard preview](docs/dashboard-preview.png)

## Start here

**Fastest demo:** unzip the release, open `outputs/dashboard.html` in a modern browser (Chrome, Edge, Firefox or Safari). It contains its own chart library and data; no API keys, network, database server or Python required for the prebuilt dashboard. If your browser blocks local files, from the project folder run `python -m http.server 8000 --bind 127.0.0.1` and visit `http://127.0.0.1:8000/outputs/dashboard.html`.

**Rebuild everything:** Python 3.11–3.13 required; internet is needed once for dependency installation unless packages are already installed. From the folder containing `run.py`:

```bash
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.\.venv\Scripts\Activate.ps1`. Alternatively run commands with `.venv\Scripts\python.exe` without activating.
- macOS/Linux: `source .venv/bin/activate`

```bash
python -m pip install -r requirements.txt
python run.py
python -m pytest -q
```

The default run regenerates the deterministic five CSV source extracts, validates them, creates the SQLite warehouse, calculates results and writes `outputs/dashboard.html` and `outputs/executive_brief.md`. To keep existing schema-compatible files, use `python run.py --reuse-data`. To change the scenario, use `python run.py --seed 27 --days 84 --sessions-per-market-day 60`. The default fixture is designed to be rebuilt as-is; other seeds may give different conclusions. All files are written relative to the repository, not the current terminal location. The optional editable install (`python -m pip install -e .`) also exposes `travel-intelligence --root .` from the repository directory.

## Business problem

An online travel marketplace needs to understand whether its hotel inventory is competitively priced, which paid-media channels are commercially efficient, and whether ranking hotels for bookings rather than clicks improves business results without materially harming engagement. This case study provides decision support for commercial, partner supply and product stakeholders.

| Question | Analytical approach | Decision |
|---|---|---|
| Which markets or properties are overpriced relative to comparable competitors? | Equal-weighted hotel-day price index, coverage, parity bands | Prioritise a rate-parity audit |
| Where is paid-media efficiency strongest? | Ratio-of-sums CTR, CVR, CPC, CPA, platform and gross-value ROAS | Prioritise capped incrementality experiments |
| Is relative price associated with conversion after controlling for observable factors? | Grouped-binomial logistic regression with hotel-cluster robust SE | Investigate pricing; do not claim causation |
| Does booking-focused ranking outperform click-focused ranking? | Randomized session-level simulation, fixed-horizon difference in proportions, confidence intervals and SRM | Proceed only if booking lift and click guardrail pass |
| Can business partners trust the data? | Schema, key, foreign-key, funnel, currency and coverage checks; join reconciliation | Reject malformed extracts before reporting |

## Architecture

```mermaid
flowchart LR
    H[Hotel master] --> Q[Validation]
    P[Own rates and competitor quotes] --> Q
    A[Paid media facts] --> Q
    S[Search-session experiment] --> Q
    Q --> W[(SQLite warehouse)]
    W --> K[Weighted KPIs and price benchmark]
    W --> E[A/B inference and binomial regression]
    K --> O[Opportunity rules]
    E --> R[Executive brief and dashboard]
    O --> R
```

The SQL layer builds one hotel-day benchmark **before** joining to the two independent facts. It never joins ad fact rows directly to search-session rows. This avoids many-to-many fanout and double counting. The dashboard filters advertising by market, device, channel and week; prices by market and week; search by market, device and week. The regression, experiment inference and opportunity queue are intentionally full-period results, clearly labelled as such.

## Default demonstration

Dates: 6 January–30 March 2025. GBP; six markets; 48 fictional hotels; 4,032 hotel-days; 11,003 competitor quotes; 24,192 ad fact rows; 30,240 search sessions. Simulated ad events and search events represent distinct populations, not additive bookings.

| Finding | Default run | Implication |
|---|---|---|
| Platform ROAS | 2.05× overall; Metasearch 2.32×, Display 1.89× | Screen metasearch for incremental budget testing, review Display |
| Price competitiveness | Amsterdam mean index 108.7; 75.1% of covered days above market | Investigate comparable supply and availability |
| Adjusted conversion association | Odds ratio 0.764 per +10 index points; 95% CI 0.752–0.776 | Price competitiveness is associated with conversion in this simulation |
| Ranking primary | 5.24% to 6.20% booking rate; +0.96 pp; 95% CI +0.44 to +1.48 | Positive simulated booking lift |
| Ranking guardrail | Click-rate change −2.01 pp; 95% CI −3.13 to −0.90 | **Do not roll out yet**; lower bound fails −2 pp margin |

These figures are generated from the default seeded scenario. They are not evidence about Expedia, actual travellers, or causal pricing effects. See the dynamically generated `outputs/executive_brief.md` for complete results and caveats.

## Repository guide

```text
travel-intelligence/
├── run.py                         # Rebuild the entire project
├── requirements.txt               # Dependencies, including tests
├── pyproject.toml                  # Package and CLI configuration
├── src/travel_intelligence/
│   ├── generate.py                # Reproducible source-system simulator
│   ├── quality.py                 # Fail-fast data contracts
│   ├── warehouse.py               # SQLite load, SQL views and join reconciliation
│   ├── analytics.py               # KPIs, A/B test, regression, actions
│   ├── dashboard.py               # Offline interactive HTML generator
│   ├── report.py                  # Run-derived stakeholder brief
│   └── pipeline.py                # Orchestration and manifest
├── sql/                            # Warehouse views + business queries
├── tests/                          # Unit, integration, negative tests
├── scripts/browser_smoke.py        # Optional browser integration test
├── data/raw/                       # Five generated source CSVs (release only)
├── outputs/                        # Dashboard, SQLite, CSVs, report, manifest
├── docs/                           # Data dictionary, methods, JD mapping, demo guide, QA
└── .github/workflows/ci.yml         # Automated pipeline and pytest workflow
```

## Testing / reproducibility

- `python -m pytest -q`: 24 automated checks (including parameterized corruption cases) in the release build.
- Default pipeline: 48 passed source contract checks; join row counts reconciled; GLM converged.
- Browser smoke: optional `python -m pip install playwright`, `python -m playwright install chromium`, then `python scripts/browser_smoke.py` after rebuilding with default parameters. It checks generated charts, reconciled KPIs, filter independence and reset. See `docs/qa.md` for exact tested environment and limitations.
- CI is configured, not yet executed on GitHub. Generated CSVs and large dashboard/database are intentionally gitignored for normal development; regenerate them locally. The ZIP includes them so the demo is immediately available.

## Sources and extension to real data

This is an original implementation combining the **ideas** of the following public projects, not a copy or merge of their code:

1. [Hotel Ranking Optimization — Click vs. Booking Trade-off Analysis](https://github.com/MIHIRY/Hotel-Ranking-Optimization-Click-vs.-Booking-Trade-off-Analysis)
2. [Digital Advertising Campaign Performance Analytics](https://github.com/shreyas1520/Digital-Advertising-Campaign-Performance-Analytics)
3. [Hotel Price Analyzer](https://github.com/Buffonite/hotel-price-analyzer)

Potential external dataset: [Personalize Expedia Hotel Searches (ICDM 2013)](https://www.kaggle.com/competitions/expedia-personalized-sort/data) includes search impressions and price competitiveness. It does **not** provide the full paid-media cost and commission data needed here, and observational ranks are not a randomized test of these policies. Review access and reuse terms; this release does not download, redistribute or claim to analyse that dataset. A production version would need licensed partner pricing feeds, reliable campaign attribution, booking/refund events and actual randomized assignments. See `docs/methodology.md`.

## Publish on GitHub

1. Create a new empty repository named `travel-advertising-competitive-intelligence` in your own account.
2. From this extracted folder, run:

```bash
git init
git add .
git commit -m "Build travel marketplace intelligence case study"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/travel-advertising-competitive-intelligence.git
git push -u origin main
```

3. Replace the placeholder with your actual repository URL. Add an About description and topics such as `python`, `sql`, `data-science`, `competitive-intelligence`, `marketing-analytics`, `ab-testing`.
4. Attach the ZIP or prebuilt dashboard to a GitHub Release if you want recruiters to download the runnable demo. The screenshot remains visible in the README. Do not commit credentials, customer data or restricted datasets.
5. Review, run and explain the project yourself before including it on a CV; disclose the synthetic data and AI assistance where relevant.

See `docs/demo_and_cv.md` for a five-minute interview demonstration and CV wording. See `docs/jd_alignment.md` for the workstream handover and role requirements.
