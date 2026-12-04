"""Fail fast on bad primary keys, malformed records and broken business invariants."""
import numpy as np
import pandas as pd
from .generate import MARKETS, CHANNELS, DEVICES, COMPETITORS

KEYS = {'hotels':['hotel_id'], 'offers':['date','hotel_id'], 'competitor_quotes':['date','hotel_id','competitor'], 'advertising':['campaign_id'], 'search_sessions':['session_id']}
SCHEMA = {
 'hotels': ['hotel_id','market','stars','guest_rating'],
 'offers': ['date','hotel_id','our_price_gbp','currency','rate_plan','nights'],
 'competitor_quotes': ['date','hotel_id','competitor','price_gbp','currency','rate_plan','nights'],
 'advertising': ['campaign_id','date','hotel_id','channel','device','impressions','clicks','bookings','spend_gbp','gross_booking_value_gbp','platform_revenue_gbp'],
 'search_sessions': ['session_id','date','hotel_id','device','variant','clicked','booked','gross_booking_value_gbp']}


def validate(frames):
    checks=[]
    def check(name, ok, detail=''):
        checks.append({'check':name,'passed':bool(ok),'detail':str(detail)})
        if not ok:
            raise ValueError(f'Data quality failure: {name}: {detail}')
    for name, cols in SCHEMA.items():
        f=frames[name]
        check(f'{name}: required columns',set(cols)==set(f.columns))
        check(f'{name}: nonempty',len(f)>0,len(f))
        check(f'{name}: no nulls',not f.isna().any().any())
        check(f'{name}: unique key',not f.duplicated(KEYS[name]).any())
        if 'date' in f:
            parsed=pd.to_datetime(f.date,format='%Y-%m-%d',errors='coerce')
            check(f'{name}: ISO dates',parsed.notna().all() and parsed.dt.strftime('%Y-%m-%d').eq(f.date).all())
    h,o,q,a,s=(frames[x] for x in ['hotels','offers','competitor_quotes','advertising','search_sessions'])
    check('known markets',h.market.isin(MARKETS).all())
    check('valid ratings',h.stars.isin([1,2,3,4,5]).all() and h.guest_rating.between(1,5).all())
    for name,f in [('offers',o),('quotes',q),('ads',a),('sessions',s)]:
        check(f'{name}: hotel foreign keys',f.hotel_id.isin(h.hotel_id).all())
    offer_keys=pd.MultiIndex.from_frame(o[['date','hotel_id']])
    for name,f in [('quotes',q),('ads',a),('sessions',s)]:
        check(f'{name}: offer foreign keys',pd.MultiIndex.from_frame(f[['date','hotel_id']]).isin(offer_keys).all())
    for f,col,name in [(o,'our_price_gbp','offers'),(q,'price_gbp','quotes')]:
        check(f'{name}: comparable rate plan',f.currency.eq('GBP').all() and f.rate_plan.eq('standard_refundable_room_only').all() and f.nights.eq(1).all())
        check(f'{name}: positive finite prices',np.isfinite(f[col]).all() and f[col].gt(0).all())
    check('known competitors',q.competitor.isin(COMPETITORS).all())
    check('known advertising categories',a.channel.isin(CHANNELS).all() and a.device.isin(DEVICES).all())
    counts=a[['impressions','clicks','bookings']].to_numpy()
    check('ad counts nonnegative integers',np.isfinite(counts).all() and (counts>=0).all() and (counts==np.floor(counts)).all())
    check('ad funnel monotonic',(a.impressions>=a.clicks).all() and (a.clicks>=a.bookings).all())
    money=a[['spend_gbp','gross_booking_value_gbp','platform_revenue_gbp']].to_numpy()
    check('ad money finite and nonnegative',np.isfinite(money).all() and (money>=0).all())
    check('ad revenue consistent with bookings',a.loc[a.bookings.eq(0),['gross_booking_value_gbp','platform_revenue_gbp']].eq(0).all().all() and (a.platform_revenue_gbp<=a.gross_booking_value_gbp).all())
    check('ad click-billed spend consistency',a.loc[a.clicks.eq(0),'spend_gbp'].eq(0).all())
    check('ad grain unique',not a.duplicated(['date','hotel_id','channel','device']).any())
    check('session categories',s.device.isin(DEVICES).all() and s.variant.isin(['Click-focused','Booking-focused']).all())
    check('session funnel binary',s.clicked.isin([0,1]).all() and s.booked.isin([0,1]).all() and (s.clicked>=s.booked).all())
    check('session booking value',np.isfinite(s.gross_booking_value_gbp).all() and s.gross_booking_value_gbp.ge(0).all() and s.loc[s.booked.eq(0),'gross_booking_value_gbp'].eq(0).all())
    return checks


def read_sources(root):
    return {name:pd.read_csv(root/'data'/'raw'/f'{name}.csv') for name in SCHEMA}
