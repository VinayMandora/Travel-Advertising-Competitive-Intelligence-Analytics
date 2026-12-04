"""Commercial KPI definitions, experiment inference and observational regression."""
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep
from patsy import dmatrix

AD_SUMS=['impressions','clicks','bookings','spend_gbp','gross_booking_value_gbp','platform_revenue_gbp']


def ratio(n,d):
    return n / d.replace(0,np.nan) if isinstance(d,pd.Series) else (n/d if d else np.nan)


def ad_kpis(ad, groups):
    f=ad.groupby(groups,dropna=False,as_index=False)[AD_SUMS].sum() if groups else pd.DataFrame([ad[AD_SUMS].sum()])
    f['ctr_pct']=100*ratio(f.clicks,f.impressions)
    f['cvr_pct']=100*ratio(f.bookings,f.clicks)
    f['cpc_gbp']=ratio(f.spend_gbp,f.clicks)
    f['cpa_gbp']=ratio(f.spend_gbp,f.bookings)
    f['platform_roas']=ratio(f.platform_revenue_gbp,f.spend_gbp)
    f['gbv_roas']=ratio(f.gross_booking_value_gbp,f.spend_gbp)
    f['contribution_proxy_gbp']=f.platform_revenue_gbp-f.spend_gbp
    return f


def price_kpis(price, groups):
    f=price.assign(covered=price.price_index.notna().astype(int),above=price.price_band.eq('Above market').astype(int),below=price.price_band.eq('Below market').astype(int))
    g=f.groupby(groups,as_index=False).agg(hotel_days=('hotel_id','size'),covered_days=('covered','sum'),above_days=('above','sum'),below_days=('below','sum'),mean_price_index=('price_index','mean'))
    g['coverage_pct']=100*ratio(g.covered_days,g.hotel_days)
    g['above_market_pct']=100*ratio(g.above_days,g.covered_days)
    return g


def experiment(search):
    """Randomization unit = search session. Fixed-horizon, unadjusted primary test."""
    arms=['Click-focused','Booking-focused']; c,t=[search.loc[search.variant.eq(x)] for x in arms]
    if min(len(c),len(t))<2: raise ValueError('Experiment requires two nonempty arms.')
    summary=search.groupby('variant',as_index=False).agg(sessions=('session_id','size'),clicks=('clicked','sum'),bookings=('booked','sum'),gbv_gbp=('gross_booking_value_gbp','sum'))
    summary['ctr_pct']=100*summary.clicks/summary.sessions
    summary['booking_rate_pct']=100*summary.bookings/summary.sessions
    summary['gbv_per_session_gbp']=summary.gbv_gbp/summary.sessions
    results=[]
    for col,label in [('booked','Booking rate (primary)'),('clicked','Click rate (guardrail)')]:
        x1,x0=int(t[col].sum()),int(c[col].sum()); n1,n0=len(t),len(c)
        _,p=proportions_ztest([x1,x0],[n1,n0])
        lo,hi=confint_proportions_2indep(x1,n1,x0,n0,method='newcomb',compare='diff')
        results.append(dict(metric=label,unit='percentage points',control=100*x0/n0,treatment=100*x1/n1,difference=100*(x1/n1-x0/n0),ci_low=100*lo,ci_high=100*hi,p_value=float(p)))
    a=t.gross_booking_value_gbp; b=c.gross_booking_value_gbp
    se=np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b)); diff=a.mean()-b.mean()
    v1=a.var(ddof=1)/len(a); v0=b.var(ddof=1)/len(b)
    df=(v1+v0)**2/(v1**2/(len(a)-1)+v0**2/(len(b)-1)) if se else np.inf
    margin=stats.t.ppf(.975,df)*se
    p=stats.ttest_ind(a,b,equal_var=False).pvalue
    results.append(dict(metric='Gross booking value per session (secondary)',unit='GBP',control=b.mean(),treatment=a.mean(),difference=diff,ci_low=diff-margin,ci_high=diff+margin,p_value=float(p)))
    srm=float(stats.chisquare([len(c),len(t)]).pvalue)
    r=pd.DataFrame(results)
    primary=r.iloc[0]; guard=r.iloc[1]
    decision=('Investigate assignment imbalance' if srm<.01 else
              'Candidate for staged rollout with monitoring' if primary.ci_low>0 and guard.ci_low>=-2 else
              'Do not roll out yet; booking lift or click guardrail not established')
    meta={'srm_p_value':srm,'guardrail_margin_pp':-2,'alpha':.05,'srm_threshold':.01,'decision':decision,'unit':'search session','primary':'booking rate per assigned session'}
    return summary,r,meta


def price_regression(ad):
    """Grouped-binomial GLM, hotel-cluster robust SE; association only, not causality."""
    f=ad.loc[ad.price_index.notna() & ad.clicks.gt(0)].copy()
    f['price_10pt']=(f.price_index-100)/10
    f['rating_centered']=f.guest_rating-4
    f['weekend']=pd.to_datetime(f.date).dt.dayofweek.ge(4).astype(int)
    design=dmatrix('price_10pt + rating_centered + C(stars) + C(channel) + C(device) + C(market) + C(week) + weekend',f,return_type='dataframe')
    y=np.column_stack([f.bookings,f.clicks-f.bookings])
    fit=sm.GLM(y,design,family=sm.families.Binomial()).fit(cov_type='cluster',cov_kwds={'groups':f.hotel_id})
    ci=fit.conf_int()
    result=pd.DataFrame({'term':fit.params.index,'coefficient':fit.params.values,'odds_ratio':np.exp(fit.params.values),'ci_low':np.exp(ci[0].values),'ci_high':np.exp(ci[1].values),'p_value':fit.pvalues.values})
    return result,{'rows':len(f),'clicks':int(f.clicks.sum()),'hotel_clusters':int(f.hotel_id.nunique()),'converged':bool(fit.converged),'excluded_rows':int(len(ad)-len(f)),'formula':'Booking / ad click ~ price index (+10 points) + rating + stars + channel + device + market + week + weekend','interpretation':'Adjusted association; no causal claim. Hotel-cluster robust standard errors; 48 clusters in default simulation.'}


def opportunities(ad, price, minimum_bookings=100):
    """Triage market/channel cohorts; no forecast of marginal ROAS."""
    f=ad_kpis(ad,['market','channel'])
    p=price_kpis(price,['market'])[['market','coverage_pct','mean_price_index','above_market_pct']]
    f=f.merge(p,on='market',validate='many_to_one')
    def action(r):
        if r.bookings<minimum_bookings: return 'Collect more data'
        if r.coverage_pct<90: return 'Investigate quote coverage'
        if r.platform_roas<1 and r.above_market_pct>35: return 'Audit price competitiveness and campaign cost'
        if r.platform_roas<1: return 'Audit bidding / targeting'
        if r.platform_roas>=1.25: return 'Candidate for capped budget experiment'
        return 'Monitor and test creative'
    f['recommended_action']=f.apply(action,axis=1)
    return f.sort_values(['platform_roas','spend_gbp'],ascending=[False,False])
