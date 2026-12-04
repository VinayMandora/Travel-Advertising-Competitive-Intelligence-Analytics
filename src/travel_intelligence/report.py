"""Generate an executive brief from actual run outputs (not hard-coded results)."""
import json
import pandas as pd
from .analytics import ad_kpis,price_kpis


def write_report(out,ad,price,search,channels,markets,exp,meta,reg,reg_meta,opp,checks):
    a=ad_kpis(ad,[]).iloc[0]; hi=channels.sort_values('platform_roas',ascending=False).iloc[0]; low=channels.sort_values('platform_roas').iloc[0]
    p=markets.sort_values('mean_price_index',ascending=False).iloc[0]; rr=reg.loc[reg.term.eq('price_10pt')].iloc[0]; e=exp.iloc[0]; g=exp.iloc[1]; v=exp.iloc[2]
    candidate=opp.loc[opp.recommended_action.eq('Candidate for capped budget experiment')]
    action=(f"Test a capped incremental budget in {candidate.iloc[0].market} / {candidate.iloc[0].channel}; use a randomized holdout and measure incremental platform revenue less spend." if len(candidate) else 'No cohort meets the capped-budget screening threshold; review targeting and pricing first.')
    text=f'''# Executive brief — Travel marketplace intelligence

**Data:** synthetic demonstration, {ad.date.min()} to {ad.date.max()}. These are not Expedia results. GBP throughout.\n
## Commercial overview
- {int(a.impressions):,} ad impressions, {int(a.clicks):,} ad clicks and {int(a.bookings):,} ad-attributed bookings; {len(search):,} separate randomized search sessions.
- Spend £{a.spend_gbp:,.2f}; platform revenue £{a.platform_revenue_gbp:,.2f}; platform ROAS {a.platform_roas:.2f}x; revenue less ad spend £{a.contribution_proxy_gbp:,.2f} (not profit).
- {hi.channel} leads on platform ROAS ({hi.platform_roas:.2f}x); {low.channel} is lowest ({low.platform_roas:.2f}x). Historical average returns are not marginal or incremental returns.

## Competitive intelligence
- {p.market} has the highest mean price index ({p.mean_price_index:.1f}; parity = 100). {p.above_market_pct:.1f}% of covered hotel-days are more than 5% above competitors.
- Quote coverage: {100*price.price_index.notna().mean():.1f}% of hotel-days; require at least two comparable quotes. Unknown is not parity.
- Adjusted price association: a 10-point higher index corresponds to odds ratio {rr.odds_ratio:.3f} (95% CI {rr.ci_low:.3f}–{rr.ci_high:.3f}) for booking conditional on an ad click. This is not causal; selection and unmeasured confounding remain.

## Ranking experiment
- Booking-focused vs click-focused: booking rate {e.control:.2f}% → {e.treatment:.2f}%, difference {e.difference:+.2f} pp (95% CI {e.ci_low:+.2f} to {e.ci_high:+.2f}; p={e.p_value:.4g}).
- Click-rate guardrail: {g.difference:+.2f} pp (95% CI {g.ci_low:+.2f} to {g.ci_high:+.2f}); allowable loss is 2 pp. GBV/session difference £{v.difference:+.2f} (95% CI £{v.ci_low:+.2f} to £{v.ci_high:+.2f}).
- Sample-ratio mismatch p={meta['srm_p_value']:.4f}. Decision: **{meta['decision']}**. This is a simulated A/B experiment, not an online Expedia experiment.

## Recommended next actions
1. Partner / supply: review like-for-like rate gaps in {p.market}; investigate availability and parity before contacting hotels.
2. Advertising: {action} Audit {low.channel} spend and targeting; do not shift budget solely on average ROAS.
3. Product analytics: follow experiment decision above; validate on a real pre-registered experiment with user-level randomization if repeat users are present.
4. Data engineering: maintain quote coverage, enforce funnel checks and monitor attribution quality.

## Assurance and limitations
{len(checks)} validation checks passed. GLM convergence: {reg_meta['converged']}; {reg_meta['hotel_clusters']} hotel clusters. All sources are generated with seeded assumptions. No causal ad incrementality, live market prices, real customers, taxes, refunds, commission contracts or cross-channel deduplication are represented. Search and ad funnels have different denominators and must never be added together. The opportunity rules are screening heuristics, not optimization or a forecast.
'''
    (out/'executive_brief.md').write_text(text,encoding='utf-8')
