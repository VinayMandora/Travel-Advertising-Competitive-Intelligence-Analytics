# Analytical methodology

## Simulation and assumptions

Seeded NumPy generator constructs fictional hotel master records, daily demand and own rates. Three independent competitor quotes are generated with missingness. Prices, channel/device and hotel characteristics influence click and booking probabilities via logistic functions. Media spend is simulated per click, gross booking value per booking approximates stay value, and platform revenue assumes a 14% commission. The channel and price effects are deliberately planted; recovering them demonstrates analytical technique, not discovery of real Expedia outcomes.

A separate search experiment randomly assigns each unique session with 50/50 probability. Two fictional candidate hotels are sampled from the market. The click policy selects the candidate with highest simulated click probability; booking policy selects the highest product of click and conditional-book probability. Only the selected top result's click/booking is simulated. The policies use the simulator's probabilities (an oracle), not trained models; this is not a full ranking model or offline evaluation of a real recommender. It isolates the analytics of a randomized policy comparison. No repeat users, interference, peeking or sequential stopping are modelled.

## KPI definitions

| Metric | Formula / grain |
|---|---|
| CTR | sum(ad clicks) / sum(ad impressions) |
| Click-to-book CVR | sum(ad bookings) / sum(ad clicks) |
| CPC | sum(spend) / sum(clicks) |
| CPA | sum(spend) / sum(bookings) |
| GBV ROAS | sum(traveler gross booking value) / sum(ad spend) |
| Platform ROAS | sum(hypothetical platform commission) / sum(ad spend) |
| Contribution proxy | platform revenue − ad spend; excludes costs and is not profit |
| Price index | 100 × own rate / mean of at least two competitors |
| Quote coverage | covered hotel-days / all hotel-days |
| Above-market share | hotel-days with index >105 / covered hotel-days |
| Experiment CTR | clicked sessions / assigned sessions |
| Experiment booking rate | booked sessions / assigned sessions |
| GBV/session | gross booking value / assigned sessions |

Ratios of sums are used, never unweighted averages of subgroup rates. Zero denominator yields missing/undefined (dashboard displays an em dash). Price index uses an equal-weighted mean over covered hotel-days.

## Experiment decision protocol

The illustrative protocol is defined in code independent of results: primary booking rate per assigned session; treatment minus control in percentage points; two-sided pooled proportions z-test at alpha .05 and Newcombe 95% interval. The engagement guardrail uses the lower bound of the two-sided 95% interval and a −2 pp allowable loss (a conservative noninferiority screen). GBV/session is secondary, using Welch mean difference and interval; its p-value is exploratory and not multiplicity-adjusted. The sample ratio mismatch test is chi-square against 50/50 at p < .01. A rollout candidate requires positive lower bound on booking effect, guardrail lower bound ≥ −2 pp and no SRM flag. If failed, do not interpret a nonsignificant result as equivalence. On real data, preregister the guardrail and power/MDE, account for repeat users/clustering, validate instrumentation, plan duration and assess heterogeneous effects before rollout. The synthetic results are independent of filtered dashboard views, which are descriptive only.

## Regression

Outcome: paid attributed booking conditional on an ad click. Model: grouped-binomial logistic GLM using counts of bookings and nonbooking clicks, not a linear regression on percentages. Predictor: price index in 10-point increments centered at 100. Controls: guest rating, stars, channel, device, market, week and weekend. Cluster-robust SE by hotel (48 clusters by default). Exclude unknown price index or no clicks; report exclusions and convergence. Exponentiated coefficient = odds ratio, not percentage-point effect. This is an adjusted observational association conditional on click; unmeasured confounding, click selection, measurement error and the planted generator effects prevent causal interpretation. It is a descriptive commercial model, not a predictive model, so no unsupported claims about out-of-sample accuracy.

## Opportunity rules

Market/channel cohorts: minimum 100 bookings, market quote coverage ≥90%. If platform ROAS <1 and >35% of covered hotel-days are above market, audit rate and campaign costs; if ROAS <1 otherwise audit bids/targeting. If ≥1.25 flag for a capped randomized budget experiment. Otherwise monitor and test creative. Rules are illustrative business thresholds, not empirical optimum. Market quote share is a contextual market metric, not channel-specific competitor price. Real incremental return requires randomized holdout or credible causal design; average attributed ROAS cannot establish marginal ROI. No budget is automatically allocated.

## Real-data deployment plan

Replace the five CSVs with authorised feeds conforming to contracts; validate attribution window, refunds, fees, availability, observation timestamp, currencies, and experiment assignment logs. Extend schema to persistent campaign IDs, user-level experiment unit, lookback windows and deduplication. Use licensed and permissioned rates, not unauthorized scraping. Estimate real effects and compare intervals. Use monitoring for data drift, missing quote coverage and spend anomalies. The historical Expedia Kaggle competition is a possible search-data exercise, but it does not directly establish ad spend/commission or this experiment; do not combine unrelated datasets as if their events matched.
