"""Read-only local valuation API. Bind to loopback for local use."""
import math, sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from model import npv, irr
ROOT=Path(__file__).resolve().parents[1]; DB=ROOT/'outputs'/'valuation.sqlite'
app=FastAPI(title='Financial Valuation Intelligence',version='2.0.0')
TABLES={'history_extended','enterprise_scenarios','enterprise_rate_stress','enterprise_forecast','ml_metrics','ml_backtest','peer_metrics','peer_multiples','peer_implied_valuation','portfolio_allocations','portfolio_backtest','efficient_frontier','capital_budget','scenarios','annual_returns'}
@app.get('/health')
def health():
    if not DB.exists(): raise HTTPException(503,'Run python src/build.py first')
    return {'status':'ok','mode':'offline_snapshot'}
@app.get('/data/{table}')
def data(table:str,limit:int=Query(100,ge=1,le=1000)):
    if table not in TABLES: raise HTTPException(404,'Unknown table')
    if not DB.exists(): raise HTTPException(503,'Build database first')
    with sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True) as con:
        con.row_factory=sqlite3.Row; return [dict(r) for r in con.execute(f'SELECT * FROM "{table}" LIMIT ?', (limit,))]
@app.get('/capital-budget')
def budget(investment:float=Query(51397,gt=0,le=1e12),cash:float=Query(8365,ge=0,le=1e12),rate:float=Query(.1,ge=0,le=1),years:int=Query(10,ge=1,le=50)):
    if not all(math.isfinite(x) for x in (investment,cash,rate)): raise HTTPException(422,'Finite inputs required')
    flows=[-investment]+[cash]*years; factor=sum((1+rate)**(-t) for t in range(1,years+1))
    try: ret=irr(flows)
    except ValueError: ret=None
    return {'npv_m':npv(rate,flows),'irr':ret,'break_even_m':investment/factor}
@app.get('/',response_class=HTMLResponse)
def home(): return (ROOT/'dashboard'/'index.html').read_text()
