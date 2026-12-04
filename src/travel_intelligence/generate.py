"""Deterministic simulation of three independent source systems. No real customer data."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit

MARKETS = ['London', 'Paris', 'Barcelona', 'Rome', 'Amsterdam', 'Lisbon']
CHANNELS = ['Sponsored search', 'Display', 'Metasearch']
DEVICES = ['Mobile', 'Desktop']
COMPETITORS = ['OTA A', 'OTA B', 'OTA C']
START = '2025-01-06'


def generate(root: Path, seed: int = 42, days: int = 84, sessions_per_market_day: int = 60):
    """Write dimension, offer, competitor, advertising and search-session CSV extracts."""
    if days < 7 or sessions_per_market_day < 10:
        raise ValueError('Use at least 7 days and 10 sessions per market-day.')
    rng = np.random.default_rng(seed)
    hotels = []
    for i, market in enumerate(MARKETS):
        for j in range(8):
            hotels.append((f'H{i*8+j+1:03}', market, int(rng.integers(3, 6)),
                           round(float(rng.uniform(3.5, 4.9)), 2),
                           round(float(rng.uniform(90, 210) * [1.3, 1.15, .94, .95, 1.1, .84][i]), 2),
                           float(rng.normal(0, .23))))
    hotels = pd.DataFrame(hotels, columns=['hotel_id','market','stars','guest_rating','base_price_gbp','latent_appeal'])
    dates = pd.date_range(START, periods=days)
    offers, quotes, ads, sessions = [], [], [], []
    for k, dt in enumerate(dates):
        date = dt.strftime('%Y-%m-%d')
        weekend = int(dt.dayofweek >= 4)
        day_rows = []
        for h in hotels.itertuples(index=False):
            m = MARKETS.index(h.market)
            demand = 1 + .12 * weekend + .10 * np.sin(k/9 + m) + .002 * k
            benchmark = h.base_price_gbp * demand
            # Market-specific pricing gaps; compare identical refundable room-only offers.
            own = round(benchmark * np.exp([.065, -.025, .035, -.06, .09, -.04][m] + rng.normal(0,.045)), 2)
            offers.append((date,h.hotel_id,own,'GBP','standard_refundable_room_only',1))
            observed = []
            for c, bias in zip(COMPETITORS, [-.025,.015,.045]):
                if rng.random() < .09:
                    continue  # missing quotes are unknown, not zero prices
                p = round(benchmark*np.exp(bias+rng.normal(0,.035)),2)
                quotes.append((date,h.hotel_id,c,p,'GBP','standard_refundable_room_only',1))
                observed.append(p)
            # Actual simulated consumer response uses underlying market price, not missing quote availability.
            rel = own/benchmark
            day_rows.append((h, own, rel))
            for ci, channel in enumerate(CHANNELS):
                for di, device in enumerate(DEVICES):
                    impressions = int(rng.poisson([550, 1050, 370][ci] * demand * [1.3,.7][di]))
                    ctr = expit([-2.55,-3.65,-2.85][ci]+.30*(di==0)+.40*(h.guest_rating-4.2)-1.9*(rel-1)+h.latent_appeal)
                    clicks = int(rng.binomial(impressions,ctr))
                    cvr = expit([-2.63,-3.15,-2.28][ci]+.40*(di==1)+.48*(h.guest_rating-4.2)-3.4*(rel-1)+.35*h.latent_appeal)
                    bookings = int(rng.binomial(clicks,cvr))
                    spend = round(clicks * [1.95,1.25,2.25][ci]*rng.uniform(.80,1.20),2)
                    gbv = round(bookings*own*rng.uniform(1.65,2.25),2)
                    # Platform commission is a simplifying assumption, not Expedia's economics.
                    revenue = round(gbv*.14,2)
                    ads.append((f'{date}_{h.hotel_id}_{ci}_{di}',date,h.hotel_id,channel,device,impressions,clicks,bookings,spend,gbv,revenue))
        for market in MARKETS:
            candidates = [x for x in day_rows if x[0].market == market]
            for _ in range(sessions_per_market_day):
                device = DEVICES[int(rng.random() > .65)]
                arm = 'Booking-focused' if rng.random()<.5 else 'Click-focused'
                pair = rng.choice(len(candidates),size=2,replace=False)
                scores = []
                for ix in pair:
                    h, own, rel = candidates[ix]
                    pclick = expit(-.65+.80*(h.guest_rating-4.2)+.20*(h.stars-4)-1.6*(rel-1)+h.latent_appeal+.35*(device=='Mobile'))
                    pbook_if_click = expit(-2.15+1.0*(h.guest_rating-4.2)-.55*(h.stars-4)-5.2*(rel-1)+.45*(device=='Desktop')-.005*(own-130))
                    score = pclick if arm=='Click-focused' else pclick*pbook_if_click
                    scores.append((score,h,own,pclick,pbook_if_click))
                _, h, own, pc, pb = max(scores,key=lambda x:x[0])
                click = int(rng.random()<pc)
                book = int(click and rng.random()<pb)
                gbv = round(book*own*rng.uniform(1.6,2.4),2)
                sessions.append((f'S{len(sessions)+1:07}',date,h.hotel_id,device,arm,click,book,gbv))
    raw = root/'data'/'raw'; raw.mkdir(parents=True,exist_ok=True)
    frames = {
        'hotels':hotels.drop(columns=['latent_appeal','base_price_gbp']),
        'offers':pd.DataFrame(offers,columns=['date','hotel_id','our_price_gbp','currency','rate_plan','nights']),
        'competitor_quotes':pd.DataFrame(quotes,columns=['date','hotel_id','competitor','price_gbp','currency','rate_plan','nights']),
        'advertising':pd.DataFrame(ads,columns=['campaign_id','date','hotel_id','channel','device','impressions','clicks','bookings','spend_gbp','gross_booking_value_gbp','platform_revenue_gbp']),
        'search_sessions':pd.DataFrame(sessions,columns=['session_id','date','hotel_id','device','variant','clicked','booked','gross_booking_value_gbp'])}
    for name, frame in frames.items():
        frame.to_csv(raw/f'{name}.csv',index=False)
    return frames
