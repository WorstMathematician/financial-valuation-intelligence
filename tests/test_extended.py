import sys,json,sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from enterprise import capm,wacc,fcff,fcfe,run_enterprise
from analytics import chain_returns,backtest,portfolio,comparables
from sec_etl import annual_facts
from fastapi.testclient import TestClient
from api import app

def test_finance_identities():
    assert capm(.04,1.2,.05)==pytest.approx(.10)
    assert wacc(.10,.05,80,20,.2)==pytest.approx(.088)
    assert fcff(100,.25,10,20,5)==60
    assert fcfe(60,8,.25,3)==57

def test_wacc_invalid():
    with pytest.raises(ValueError):wacc(.1,.04,-1,0,.2)

def test_etl_asof_duration_and_revision():
    f={'start':'2024-07-01','end':'2025-06-30','filed':'2025-07-30','val':1000000,'accn':'1','form':'10-K'}
    rows=[f,{**f,'val':2000000,'filed':'2026-07-30','accn':'2'},{**f,'val':3000000,'start':'2025-04-01'},{**f,'val':4000000,'form':'10-Q'}]
    payload={'facts':{'us-gaap':{'Revenues':{'units':{'USD':rows}}}}}
    assert annual_facts(payload,'2025-12-31').iloc[0].value_m==1
    assert annual_facts(payload,'2026-12-20').iloc[0].value_m==2

def returns():return chain_returns(pd.read_csv(ROOT/'data/returns_segments.csv'))
def test_returns_chain():
    r=returns();assert list(r.index)==list(range(2016,2027));assert r.loc[2021,'MSFT']==pytest.approx(206.72/153.8-1)

def test_enterprise_bridge():
    a=json.loads((ROOT/'data/enterprise_inputs.json').read_text()); e,f,x=run_enterprise(a,returns()); assert len(f)==15; assert np.allclose(e.enterprise_value_m-e.net_debt_m,e.fcff_equity_value_m); assert (e.terminal_share<1).all();assert x['historical_fcff_proxy_m']>0
    assert np.allclose(f.fcfe_m,f.fcff_m-f.interest_m*(1-x['tax'])+f.net_borrowing_m)

def test_ml_no_future_leakage():
    h=pd.read_csv(ROOT/'data/history_extended.csv'); b,m=backtest(h); h.loc[h.year==2026,'operating_cash_m']*=10; b2,_=backtest(h); assert np.allclose(b.predicted_m,b2.predicted_m);assert (b.train_end<b.year).all();assert len(m)==5

def test_portfolio_constraints():
    f,a,b=portfolio(returns()); cols=['MSFT','SP500','NASDAQ_Computer'];assert np.allclose(a[cols].sum(axis=1),1);assert (a[cols]>=-1e-7).all().all();assert len(f)==40;assert len(b)==24

def test_peers():
    p,c,i=comparables(pd.read_csv(ROOT/'data/peers.csv'),pd.read_csv(ROOT/'data/market_caps.csv'));assert len(c)==3;assert len(i)==2;assert c.loc[c.ticker=='MSFT','fundamentals_lag_days'].iloc[0]==184

def test_api_and_db():
    with TestClient(app) as c:
        assert c.get('/health').status_code==200;assert len(c.get('/data/enterprise_scenarios').json())==3;assert c.get('/data/invalid').status_code==404;assert c.get('/capital-budget?years=0').status_code==422;assert c.get('/').status_code==200
        x=c.get('/capital-budget?investment=100&cash=110&rate=.1&years=1').json();assert x['npv_m']==pytest.approx(0);assert x['irr']==pytest.approx(.1)
    with sqlite3.connect(ROOT/'outputs/valuation.sqlite') as c:assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
