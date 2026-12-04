import numpy as np
import pandas as pd
import pytest
from travel_intelligence.analytics import ad_kpis,price_kpis,experiment,ratio,opportunities


def test_ratio_zero_is_unknown():
    assert np.isnan(ratio(5,0))
    assert np.isnan(ratio(pd.Series([5]),pd.Series([0])).iloc[0])


def test_weighted_kpis_not_average_of_ratios():
    a=pd.DataFrame({'impressions':[100,900],'clicks':[10,90],'bookings':[2,9],'spend_gbp':[10,90],'gross_booking_value_gbp':[200,900],'platform_revenue_gbp':[28,126]})
    k=ad_kpis(a,[]).iloc[0]
    assert k.ctr_pct==pytest.approx(10)
    assert k.cvr_pct==pytest.approx(11)
    assert k.cpa_gbp==pytest.approx(100/11)
    assert k.platform_roas==pytest.approx(1.54)
    assert k.gbv_roas==pytest.approx(11)
    assert k.contribution_proxy_gbp==54


def test_unknown_quote_not_in_parity_denominator():
    p=pd.DataFrame({'hotel_id':['A','B','C'],'market':['X']*3,'price_index':[110,90,np.nan],'price_band':['Above market','Below market','Unknown']})
    k=price_kpis(p,['market']).iloc[0]
    assert k.mean_price_index==100
    assert k.coverage_pct==pytest.approx(200/3)
    assert k.above_market_pct==50


def make_experiment(n=2000,control_click=1000,treatment_click=1000,control_book=100,treatment_book=180):
    rows=[]
    for label,click,book in [('Click-focused',control_click,control_book),('Booking-focused',treatment_click,treatment_book)]:
        for i in range(n): rows.append({'session_id':f'{label}{i}','variant':label,'clicked':int(i<click),'booked':int(i<book),'gross_booking_value_gbp':200*int(i<book)})
    return pd.DataFrame(rows)


def test_experiment_uses_assigned_sessions_and_treatment_minus_control():
    _,r,m=experiment(make_experiment())
    assert r.iloc[0].control==5
    assert r.iloc[0].treatment==9
    assert r.iloc[0].difference==pytest.approx(4)
    assert r.iloc[0].ci_low>0
    assert m['srm_p_value']==1


def test_guardrail_blocks_rollout():
    _,r,m=experiment(make_experiment(treatment_click=800))
    assert r.iloc[0].ci_low>0
    assert r.iloc[1].ci_low < -2
    assert m['decision'].startswith('Do not roll out')


def test_srm_blocks_rollout():
    s=make_experiment(); s=s.drop(s[s.variant.eq('Click-focused')].index[:500]); _,_,m=experiment(s)
    assert m['srm_p_value']<.01
    assert m['decision']=='Investigate assignment imbalance'


def test_rollout_when_both_conditions_met():
    _,_,m=experiment(make_experiment(n=10000,control_click=5000,treatment_click=5200,control_book=500,treatment_book=900))
    assert m['decision'].startswith('Candidate')
