# Demonstration and interview guide

## Five-minute walkthrough

**0:00–0:45 — business context.** Explain that an online travel marketplace has three related questions: relative hotel price, paid-media efficiency, and ranking quality. This is an independent simulation of those problems, not an Expedia dataset. Open the prebuilt dashboard and show the date range, 18 million simulated impressions and 30,240 separate search sessions.

**0:45–1:40 — paid media.** Show ROAS by channel; clarify the difference between traveler GBV and hypothetical platform revenue. Explain why ratios are based on summed numerators and denominators. Filter to Amsterdam and Display; show channel metrics change while the price benchmark and search facts remain independent. Do not call average ROAS incremental profit.

**1:40–2:30 — competitive intelligence.** Reset filters and show Amsterdam at index 108.7. Explain comparable rate conditions and minimum two quotes; unknown is not parity. Show the hotel watchlist. Explain the regression odds ratio (~0.764 for +10 index points) and why the result is non-causal.

**2:30–3:40 — experiment.** Booking-focused policy improved simulated booking rate from 5.24% to 6.20%, but click rate declined by 2.01 pp and its interval fails the guardrail. State the recommendation: do not roll out yet. Explain the randomization unit, SRM, confidence interval and why the inference stays full-period while filters show descriptive slices.

**3:40–4:30 — engineering.** Show `sql/01_views.sql` and explain preaggregating competitor quotes prevents fanout. Show `quality.py`, tests, and run manifest. Explain the distinct facts and the 48 checks. Run `python -m pytest -q` live if the environment is installed.

**4:30–5:00 — actions.** Propose a rate-parity audit, capped randomized paid-media experiment, and ranking iteration. Discuss the production data needed and the simulation's limitations.

## CV entry (use only after running, reviewing, and understanding it)

**Travel Advertising & Competitive Intelligence Analytics | Python, SQL, SQLite, Plotly, Statsmodels**

- Developed and validated an end-to-end simulated travel marketplace analytics pipeline integrating five source tables across 48 hotels, six markets and 30,240 randomized search sessions.
- Built interactive BI reporting for CTR, CPA, ROAS and competitive rate positioning; implemented 48 data-quality checks and 24 automated tests to validate data contracts and analytical logic.
- Applied grouped-binomial logistic regression and A/B inference to assess booking conversion and ranking trade-offs, identifying a simulated +0.96 percentage-point booking lift that failed the click-rate guardrail and recommending against immediate rollout.

Do not imply these were real commercial results, actual employment at Expedia or an original unassisted effort if you did not build it yourself. Adjust the wording after making your own changes and reproduce the numbers. A credible interview requires you to explain and defend the code.

## Likely interview questions

- **Why use SQLite?** Portable relational analysis with no server; demonstrates SQL joins and aggregation. In a larger warehouse, use partitions and incremental models.
- **Why not average daily ROAS?** A small campaign and large campaign would receive equal weight; ratio of total revenue to total cost is the correct overall measure.
- **What if only one competitor quote exists?** Flag unknown; don't infer parity. Track coverage separately and audit missingness.
- **What does odds ratio 0.764 mean?** Estimated odds of booking after a click are multiplied by 0.764 per 10 additional price-index points, conditional on model covariates. It is not a 23.6 percentage-point change or causal effect.
- **Why not launch when booking lift is significant?** The pre-defined click guardrail failed. Product engagement could deteriorate; iterate and test again.
- **How would you test incremental ROAS?** Pre-register a randomization unit and holdout, measure incremental platform revenue and spend, check spillovers and assignment, account for conversions/refunds and evaluate uncertainty.
- **How would you improve this?** Real licensed inputs; reliable attribution; user-level randomization; real quotes with timestamps, taxes and cancellation conditions; preplanned power; Tableau implementation if required.
