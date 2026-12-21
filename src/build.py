"""Deterministic offline release pipeline."""
import json, sqlite3, subprocess, sys, hashlib
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from analytics import chain_returns, backtest, portfolio, comparables
from enterprise import run_enterprise
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'data'; O=ROOT/'outputs'

def build():
    O.mkdir(exist_ok=True); subprocess.run([sys.executable,str(ROOT/'src/run.py')],check=True)
    h=pd.read_csv(D/'history_extended.csv'); assert h.year.is_unique and h.year.tolist()==list(range(2015,2027)); assert (h[['revenue_m','operating_cash_m','cash_capex_m']]>0).all().all()
    orig=pd.read_csv(D/'financials.csv'); pd.testing.assert_frame_equal(h[h.year>=2021].reset_index(drop=True),orig)
    h['fcf_m']=h.operating_cash_m-h.cash_capex_m; h['fcf_margin']=h.fcf_m/h.revenue_m
    r=chain_returns(pd.read_csv(D/'returns_segments.csv')); a=json.loads((D/'enterprise_inputs.json').read_text()); e,ef,anchor=run_enterprise(a,r)
    from model import npv
    base_forecast=ef[ef.scenario=='base'].fcff_m.to_numpy(); terminal_cf=float(e.loc[e.scenario=='base','terminal_fcff_m'].iloc[0]); net_debt=float(e.net_debt_m.iloc[0]); stress=pd.DataFrame([{'wacc':rate,'terminal_growth_fixed':.03,'fcff_per_share':(npv(rate,[0,*base_forecast])+terminal_cf/(rate-.03)/(1+rate)**len(base_forecast)-net_debt)/a['shares_m']} for rate in [.06,.08,.10,.12,.14]])
    b,m=backtest(h); frontier,alloc,pb=portfolio(r,a['risk_free_assumed']); p,c,implied=comparables(pd.read_csv(D/'peers.csv'),pd.read_csv(D/'market_caps.csv'))
    tables={'enterprise_rate_stress':stress,'history_extended':h,'annual_returns':r.reset_index(),'enterprise_scenarios':e,'enterprise_forecast':ef,'ml_backtest':b,'ml_metrics':m,'efficient_frontier':frontier,'portfolio_allocations':alloc,'portfolio_backtest':pb,'peer_metrics':p,'peer_multiples':c,'peer_implied_valuation':implied}
    for name,df in tables.items(): df.to_csv(O/f'{name}.csv',index=False)
    (O/'enterprise_anchor.json').write_text(json.dumps(anchor,indent=2))
    plt.style.use('seaborn-v0_8-whitegrid')
    def save(name): plt.tight_layout(); plt.savefig(O/f'{name}.png',dpi=160); plt.close()
    plt.figure(figsize=(9,5)); plt.plot(h.year,h.fcf_m/1000,marker='o'); plt.title('Microsoft: historical cash free cash flow'); plt.ylabel('USD billions'); save('history_extended')
    plt.figure(figsize=(9,5)); plt.plot(b.groupby('year').actual_m.first()/1000,label='Actual',marker='o')
    for name,g in b.groupby('model'): plt.plot(g.year,g.predicted_m/1000,label=name,marker='.')
    plt.legend(ncol=2); plt.title('Expanding-window ML and baseline comparison'); plt.ylabel('USD billions'); save('ml_backtest')
    plt.figure(figsize=(8,5)); x=np.arange(len(e)); plt.bar(x-.18,e.fcff_per_share,.36,label='FCFF'); plt.bar(x+.18,e.fcfe_per_share,.36,label='FCFE'); plt.xticks(x,e.scenario); plt.axhline(a['price'],ls='--',label='FY-end reference'); plt.ylabel('USD per share'); plt.legend(); save('enterprise_dcf')
    plt.figure(figsize=(8,5)); plt.scatter(frontier.volatility,frontier.expected_return,c=frontier.expected_return); plt.scatter(alloc.volatility,alloc.expected_return,marker='x',s=80); plt.xlabel('Sample annual volatility'); plt.ylabel('Sample annual mean return'); plt.title('Long-only minimum variance by target'); save('efficient_frontier')
    plt.figure(figsize=(9,5))
    for name,g in pb.groupby('strategy'): plt.plot(g.year,g.wealth,label=name,marker='o')
    plt.title('Walk-forward portfolio illustration (no fees)'); plt.ylabel('Wealth per $100'); plt.legend(); save('portfolio_backtest')
    plt.figure(figsize=(8,5))
    for name,g in p.groupby('ticker'): plt.plot(g.year,g.fcf_margin*100,label=name,marker='o')
    plt.ylabel('Cash FCF / revenue (%)'); plt.title('Cloud-exposed peer group (consolidated)'); plt.legend(); save('peer_comparison')
    db=O/'valuation.sqlite'; tmp=O/'valuation.tmp.sqlite'; tmp.unlink(missing_ok=True)
    with sqlite3.connect(tmp) as conn:
        for file in sorted(O.glob('*.csv')):
            pd.read_csv(file).to_sql(file.stem,conn,index=False,if_exists='replace')
        conn.execute('CREATE UNIQUE INDEX history_year ON history_extended(year)'); conn.execute('CREATE UNIQUE INDEX peer_key ON peer_metrics(ticker,year)'); conn.execute('CREATE UNIQUE INDEX scenario_year ON enterprise_forecast(scenario,year)')
    tmp.replace(db)
    manifest={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(D.glob('*')) if f.is_file()}; (O/'data_manifest.json').write_text(json.dumps(manifest,indent=2))
    print(e.to_string(index=False)); print(m.to_string(index=False)); print(alloc.to_string(index=False)); print(implied.to_string(index=False)); print(anchor)
if __name__=='__main__': build()
