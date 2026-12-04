# Executive brief — Travel marketplace intelligence

**Data:** synthetic demonstration, 2025-01-06 to 2025-03-30. These are not Expedia results. GBP throughout.

## Commercial overview
- 18,012,626 ad impressions, 964,999 ad clicks and 73,363 ad-attributed bookings; 30,240 separate randomized search sessions.
- Spend £1,739,378.28; platform revenue £3,559,479.96; platform ROAS 2.05x; revenue less ad spend £1,820,101.68 (not profit).
- Metasearch leads on platform ROAS (2.32x); Display is lowest (1.89x). Historical average returns are not marginal or incremental returns.

## Competitive intelligence
- Amsterdam has the highest mean price index (108.7; parity = 100). 75.1% of covered hotel-days are more than 5% above competitors.
- Quote coverage: 97.6% of hotel-days; require at least two comparable quotes. Unknown is not parity.
- Adjusted price association: a 10-point higher index corresponds to odds ratio 0.764 (95% CI 0.752–0.776) for booking conditional on an ad click. This is not causal; selection and unmeasured confounding remain.

## Ranking experiment
- Booking-focused vs click-focused: booking rate 5.24% → 6.20%, difference +0.96 pp (95% CI +0.44 to +1.48; p=0.0003257).
- Click-rate guardrail: -2.01 pp (95% CI -3.13 to -0.90); allowable loss is 2 pp. GBV/session difference £+3.39 (95% CI £+1.58 to £+5.20).
- Sample-ratio mismatch p=0.9084. Decision: **Do not roll out yet; booking lift or click guardrail not established**. This is a simulated A/B experiment, not an online Expedia experiment.

## Recommended next actions
1. Partner / supply: review like-for-like rate gaps in Amsterdam; investigate availability and parity before contacting hotels.
2. Advertising: Test a capped incremental budget in London / Metasearch; use a randomized holdout and measure incremental platform revenue less spend. Audit Display spend and targeting; do not shift budget solely on average ROAS.
3. Product analytics: follow experiment decision above; validate on a real pre-registered experiment with user-level randomization if repeat users are present.
4. Data engineering: maintain quote coverage, enforce funnel checks and monitor attribution quality.

## Assurance and limitations
48 validation checks passed. GLM convergence: True; 48 hotel clusters. All sources are generated with seeded assumptions. No causal ad incrementality, live market prices, real customers, taxes, refunds, commission contracts or cross-channel deduplication are represented. Search and ad funnels have different denominators and must never be added together. The opportunity rules are screening heuristics, not optimization or a forecast.
