"""Optional SEC Company Facts retrieval. Never silently replace the curated snapshot."""
import argparse, datetime as dt, hashlib, json, os, re, time
from pathlib import Path
import requests
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
TAGS={'revenue_m':['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet'], 'operating_cash_m':['NetCashProvidedByUsedInOperatingActivities'], 'cash_capex_m':['PaymentsToAcquirePropertyPlantAndEquipment']}
CIKS={'MSFT':'0000789019','GOOGL':'0001652044','AMZN':'0001018724'}

def annual_facts(payload, as_of):
    """Use only 10-K/10-K-A annual duration facts available by cutoff; key by period end, not filing fiscal year."""
    cutoff=dt.date.fromisoformat(as_of)
    concepts=payload['facts']['us-gaap']; output=[]
    for metric, tags in TAGS.items():
        selected={}
        for priority, tag in enumerate(tags):
            for f in concepts.get(tag,{}).get('units',{}).get('USD',[]):
                if f.get('form') not in ('10-K','10-K/A') or not all(k in f for k in ('start','end','filed','val','accn')): continue
                start,end,filed=map(dt.date.fromisoformat,[f['start'],f['end'],f['filed']])
                if not 330 <= (end-start).days <= 390 or not end<=filed<=cutoff: continue
                key=f['end']; rank=(f['filed'],-priority,f['accn'])
                if key not in selected or rank>selected[key][0]:
                    selected[key]=(rank,dict(period_end=key,metric=metric,value_m=f['val']/1e6,tag=tag,filed=f['filed'],accession=f['accn'],start=f['start']))
        output.extend(x[1] for x in selected.values())
    return pd.DataFrame(output,columns=['period_end','metric','value_m','tag','filed','accession','start'])

def fetch(ticker, user_agent, as_of, out):
    if not re.search(r'[^\s@]+@[^\s@]+\.[^\s@]+',user_agent): raise ValueError('Provide SEC_USER_AGENT with real contact email')
    url=f'https://data.sec.gov/api/xbrl/companyfacts/CIK{CIKS[ticker]}.json'
    r=requests.get(url,headers={'User-Agent':user_agent,'Accept':'application/json'},timeout=30); r.raise_for_status()
    payload=r.json(); out.mkdir(parents=True,exist_ok=True)
    (out/f'{ticker}.json').write_bytes(r.content)
    facts=annual_facts(payload,as_of); facts.insert(0,'ticker',ticker)
    facts.to_csv(out/f'{ticker}_facts.csv',index=False)
    (out/f'{ticker}_manifest.json').write_text(json.dumps({'url':url,'as_of':as_of,'sha256':hashlib.sha256(r.content).hexdigest(),'retrieved_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'records':len(facts)},indent=2))
    time.sleep(.2)
    return facts

def main():
    p=argparse.ArgumentParser(); p.add_argument('--as-of',default='2026-12-20'); p.add_argument('--out',type=Path,default=ROOT/'data'/'sec_cache'); p.add_argument('--tickers',nargs='+',choices=CIKS,default=list(CIKS)); a=p.parse_args()
    for t in a.tickers: print(t,len(fetch(t,os.environ.get('SEC_USER_AGENT',''),a.as_of,a.out)))
if __name__=='__main__': main()
