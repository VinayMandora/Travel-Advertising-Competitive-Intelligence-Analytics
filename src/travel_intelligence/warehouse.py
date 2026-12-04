"""SQLite warehouse; deliberately avoids joining ad and search fact tables together."""
import sqlite3
import pandas as pd


def build_warehouse(root, frames):
    out=root/'outputs'; out.mkdir(exist_ok=True)
    path=out/'warehouse.sqlite'
    if path.exists(): path.unlink()
    with sqlite3.connect(path) as con:
        for name, frame in frames.items():
            frame.to_sql(name,con,index=False,if_exists='replace')
        con.executescript((root/'sql'/'01_views.sql').read_text())
        ad=pd.read_sql_query('SELECT * FROM ad_enriched',con)
        price=pd.read_sql_query('SELECT * FROM competitive_daily',con)
        search=pd.read_sql_query('SELECT * FROM search_enriched',con)
    assert len(ad)==len(frames['advertising']), 'Ad join fanout or dropped rows'
    assert len(search)==len(frames['search_sessions']), 'Search join fanout or dropped rows'
    assert len(price)==len(frames['offers']), 'Price join fanout or dropped rows'
    return ad,price,search
