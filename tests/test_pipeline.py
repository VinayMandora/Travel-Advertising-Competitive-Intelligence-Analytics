from pathlib import Path
import shutil
import sqlite3
import pandas as pd
import pytest
from travel_intelligence.generate import generate
from travel_intelligence.quality import validate,read_sources
from travel_intelligence.warehouse import build_warehouse
from travel_intelligence.pipeline import run
from travel_intelligence.analytics import ad_kpis

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture(scope='module')
def sample(tmp_path_factory):
    root=tmp_path_factory.mktemp('source'); shutil.copytree(ROOT/'sql',root/'sql')
    generate(root,seed=42,days=7,sessions_per_market_day=15)
    return root


def test_generated_valid(sample):
    f=read_sources(sample); assert all(x['passed'] for x in validate(f)); assert len(f['hotels'])==48


def test_seed_reproducible(sample,tmp_path):
    generate(tmp_path,seed=42,days=7,sessions_per_market_day=15)
    for name in read_sources(sample): assert (sample/'data/raw'/f'{name}.csv').read_bytes()==(tmp_path/'data/raw'/f'{name}.csv').read_bytes()

@pytest.mark.parametrize('table,column,value,match',[
 ('advertising','bookings',10**9,'ad funnel monotonic'),
 ('advertising','impressions',-1,'ad counts nonnegative'),
 ('advertising','spend_gbp',-1,'ad money'),
 ('advertising','clicks',0.5,'ad counts nonnegative'),
 ('competitor_quotes','price_gbp',0,'positive finite prices'),
 ('competitor_quotes','currency','EUR','comparable rate plan'),
 ('search_sessions','hotel_id','MISSING','hotel foreign keys'),
 ('search_sessions','date','2025-99-99','ISO dates'),
 ('search_sessions','variant','invalid','session categories'),
 ('search_sessions','clicked',2,'session funnel binary'),
 ('hotels','guest_rating',9,'valid ratings'),
])
def test_corruption_rejected(sample,table,column,value,match):
    f=read_sources(sample)
    if value==0.5: f[table][column]=f[table][column].astype(float)
    f[table].loc[0,column]=value
    with pytest.raises(ValueError,match=match): validate(f)


def test_duplicate_rejected(sample):
    f=read_sources(sample); f['offers']=pd.concat([f['offers'],f['offers'].iloc[:1]],ignore_index=True)
    with pytest.raises(ValueError,match='unique key'): validate(f)


def test_sql_no_fanout_and_missing_quote_preserved(sample):
    f=read_sources(sample); o=f['offers'].iloc[0]; q=f['competitor_quotes']; mask=q.date.eq(o.date)&q.hotel_id.eq(o.hotel_id)
    f['competitor_quotes']=q.loc[~mask].copy(); validate(f)
    a,p,s=build_warehouse(sample,f)
    assert len(a)==len(f['advertising']); assert a.bookings.sum()==f['advertising'].bookings.sum()
    assert a.spend_gbp.sum()==pytest.approx(f['advertising'].spend_gbp.sum())
    assert len(s)==len(f['search_sessions']); assert s.booked.sum()==f['search_sessions'].booked.sum()
    assert len(p)==len(f['offers'])
    row=p.loc[p.date.eq(o.date)&p.hotel_id.eq(o.hotel_id)].iloc[0]
    assert row.quote_count==0 and row.price_band=='Unknown' and pd.isna(row.price_index)


def test_sql_business_queries_execute(sample):
    f=read_sources(sample); build_warehouse(sample,f)
    with sqlite3.connect(sample/'outputs/warehouse.sqlite') as con:
        queries=(ROOT/'sql/02_business_queries.sql').read_text().split(';')
        for q in queries:
            if q.strip(): assert len(con.execute(q).fetchall())>0


def test_end_to_end(sample):
    m=run(sample,reuse=True)
    assert m['quality_checks_passed']==48 and m['regression']['converged']
    out=sample/'outputs'; assert (out/'dashboard.html').stat().st_size>1_000_000
    assert (out/'executive_brief.md').exists()
    assert pd.read_csv(out/'advertising_overall.csv').bookings.iloc[0]==read_sources(sample)['advertising'].bookings.sum()
    assert pd.read_csv(out/'experiment_arms.csv').sessions.sum()==len(read_sources(sample)['search_sessions'])
    assert 'synthetic' in (out/'executive_brief.md').read_text().lower()
