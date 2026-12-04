"""Entry point: generate or ingest → validate → SQL → analyse → export dashboard."""
import argparse
import json
from pathlib import Path
import pandas as pd
from .generate import generate
from .quality import read_sources,validate
from .warehouse import build_warehouse
from .analytics import ad_kpis,price_kpis,experiment,price_regression,opportunities
from .report import write_report
from .dashboard import build_dashboard


def run(root, seed=42, days=84, sessions_per_market_day=60, reuse=False):
    root=Path(root).resolve(); out=root/'outputs'; out.mkdir(parents=True,exist_ok=True)
    if not reuse: generate(root,seed,days,sessions_per_market_day)
    frames=read_sources(root); checks=validate(frames)
    ad,price,search=build_warehouse(root,frames)
    channels=ad_kpis(ad,['channel']); markets=price_kpis(price,['market'])
    arms,ex,meta=experiment(search); reg,reg_meta=price_regression(ad)
    opp=opportunities(ad,price)
    tables={'advertising_overall':ad_kpis(ad,[]),'advertising_channels':channels,'advertising_market_channel':ad_kpis(ad,['market','channel']),
            'advertising_price_bands':ad_kpis(ad,['price_band']),'competitive_markets':markets,'competitive_hotel_days':price,
            'experiment_arms':arms,'experiment_inference':ex,'price_regression':reg,'opportunities':opp,'quality_checks':pd.DataFrame(checks)}
    for name,table in tables.items(): table.to_csv(out/f'{name}.csv',index=False)
    manifest={'data_mode':'synthetic demo / schema-compatible inputs' if reuse else 'synthetic demo','seed':None if reuse else seed,
              'dates':[str(ad.date.min()),str(ad.date.max())],'source_rows':{k:len(v) for k,v in frames.items()},'quality_checks_passed':len(checks),
              'experiment':meta,'regression':reg_meta}
    (out/'run_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    write_report(out,ad,price,search,channels,markets,ex,meta,reg,reg_meta,opp,checks)
    build_dashboard(out,ad,price,search,ex,meta,reg,opp,manifest)
    return manifest


def main(default_root=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=default_root or Path.cwd())
    p.add_argument('--seed',type=int,default=42); p.add_argument('--days',type=int,default=84)
    p.add_argument('--sessions-per-market-day',type=int,default=60)
    p.add_argument('--reuse-data',action='store_true',help='Use the five existing CSV extracts rather than regenerate them. Demo schema and assumptions required.')
    a=p.parse_args(); manifest=run(a.root,a.seed,a.days,a.sessions_per_market_day,a.reuse_data)
    print(json.dumps(manifest['source_rows'],indent=2)); print(f"PASS: {manifest['quality_checks_passed']} data quality checks")
    print(f"Open {(a.root/'outputs'/'dashboard.html').resolve()} in a browser.")
