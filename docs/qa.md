# Release quality assurance

## Verified in the build environment

- Python 3.13.5; NumPy 2.3.5; pandas 2.2.3; SciPy 1.17.0; statsmodels 0.14.6; Plotly 6.5.2; pytest 9.0.2.
- `python run.py`: completed default seeded build; 48 source checks passed; 48 hotel clusters, GLM converged; 24,192 ad facts and 30,240 search sessions retained after SQL joins.
- `python -m pytest -q`: 24 tests passed. Includes deterministic data, key/funnel/currency/rating checks, missing quotes, SQL execution and reconciliation, weighted KPIs, SRM, guardrail, and integration build.
- Chromium Playwright browser smoke: chart creation, default KPI reconciliation, market/week/device/channel filtering, filter independence and reset passed; no page errors. A direct file URL was blocked by the sandbox's Chromium policy, so the same self-contained HTML was loaded into Chromium in memory. The HTML itself contains all required JS/data; ordinary browsers can open locally or via `python -m http.server` if policy requires it.

## Limits / decisions

- No external database, API, live Expedia data or credentials required. Data is generated; all results are illustrative and depend on planted assumptions.
- A single assistant implemented and reviewed the workstreams; independent agent or human peer review was not performed.
- Python versions 3.11–3.13 are targeted, but only 3.13.5 was actually executed in the build environment. CI configuration is present but not yet executed on GitHub. Windows/macOS not directly tested.
- Dependencies are bounded for compatibility, not fully locked; the tested versions above are provided. Installation from a fresh internet-connected environment was not performed; dependencies were already installed here.
- Dashboard is Plotly HTML rather than Tableau, chosen for self-contained demonstration. No Tableau artifact or deployment is claimed.
- Repository is prepared for upload, not published to a GitHub account.
- Original project implementation; Plotly.js is embedded in the generated HTML and carries its own MIT notice and bundled third-party notices. Installed dependencies have separate licenses.
