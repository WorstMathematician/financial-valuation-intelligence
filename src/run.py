"""Build the original equity-proxy analysis and six figures."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import forecast, valuation, npv, irr
ROOT=Path(__file__).resolve().parents[1]; O=ROOT/'outputs'; O.mkdir(exist_ok=True)
f=pd.read_csv(ROOT/'data/financials.csv'); a=json.loads((ROOT/'data/assumptions.json').read_text()); tr=pd.read_csv(ROOT/'data/total_return.csv')
assert f.year.is_unique and f.year.tolist()==list(range(2021,2027)) and f.notna().all().all()
assert (f[['revenue_m','operating_cash_m','cash_capex_m']]>0).all().all()
f['fcf_m']=f.operating_cash_m-f.cash_capex_m; f['cfo_margin']=f.operating_cash_m/f.revenue_m; f['capex_margin']=f.cash_capex_m/f.revenue_m; f['fcf_margin']=f.fcf_m/f.revenue_m
f['capex_to_cfo']=f.cash_capex_m/f.operating_cash_m
for c in ['revenue_m','operating_cash_m','cash_capex_m','fcf_m']: f[c+'_yoy']=f[c].pct_change()
f.to_csv(O/'historical_metrics.csv',index=False)
last=f.iloc[-1]; start=(last.revenue_m,last.cfo_margin,last.capex_margin); price=a['benchmark_price']; shares=a['shares_m']; base=a['scenarios']['base']
rows=[]; forecasts=[]
for name,s in a['scenarios'].items():
    sales,cfo,capex,cf=forecast(*start,s)
    v=valuation(cf,s['discount'],s['terminal_growth'],shares,price)
    rows.append(dict(scenario=name,**v))
    for i in range(len(cf)):
        forecasts.append(dict(scenario=name,year=a['anchor_year']+i+1,revenue_m=sales[i],cfo_m=cfo[i],capex_m=capex[i],cash_flow_proxy_m=cf[i],pv_cash_flow_m=cf[i]/(1+s['discount'])**(i+1)))
cf=forecast(*start,base,a['sbc_margin_stress'])[-1]; rows.append(dict(scenario='base_sbc_stress',**valuation(cf,base['discount'],base['terminal_growth'],shares,price)))
sc=pd.DataFrame(rows); sc.to_csv(O/'scenarios.csv',index=False); pd.DataFrame(forecasts).to_csv(O/'forecasts.csv',index=False)
cf=forecast(*start,base)[-1]
sens=pd.DataFrame({g:{r:valuation(cf,r,g,shares,price)['value_per_share'] for r in np.arange(.07,.141,.01)} for g in [.01,.02,.03,.04,.05]}); sens.index.name='discount'; sens.columns.name='terminal_growth'; sens.to_csv(O/'sensitivity.csv')
lo,hi=0.,base['cfo_margin']-.001
for _ in range(80):
    mid=(lo+hi)/2; s={**base,'capex_margin':mid}; val=valuation(forecast(*start,s)[-1],s['discount'],s['terminal_growth'],shares,price)['value_per_share']
    if val>price: lo=mid
    else: hi=mid
reverse=(lo+hi)/2; reverse_val=valuation(forecast(*start,{**base,'capex_margin':reverse})[-1],base['discount'],base['terminal_growth'],shares,price)['value_per_share']; reverse_feasible=abs(reverse_val-price)<1e-6
returns=[]
for c in tr.columns[1:]:
    flows=[-100,0,0,0,0,float(tr[c].iloc[-1])]; returns.append(dict(asset=c,ending_wealth=flows[-1],realized_index_irr=irr(flows),npv_at_10pct=npv(.10,flows),cumulative_return=flows[-1]/100-1))
pd.DataFrame(returns).to_csv(O/'historical_returns.csv',index=False)
back=[]
for i in range(3,len(f)):
    h=f.iloc[:i]; actual=f.iloc[i]; t=np.arange(len(h))
    revenue_next=h.revenue_m.iloc[-1]*(1+h.revenue_m.pct_change().dropna().median())
    preds={'naive':h.fcf_m.iloc[-1], 'linear_trend':np.polyval(np.polyfit(t,h.fcf_m,1),len(h)), 'driver_ratio':revenue_next*(h.cfo_margin.tail(3).mean()-h.capex_margin.tail(3).mean())}
    for name,pred in preds.items(): back.append(dict(year=int(actual.year),model=name,actual_m=actual.fcf_m,predicted_m=pred,error_m=pred-actual.fcf_m))
b=pd.DataFrame(back); b.to_csv(O/'backtest.csv',index=False); b.assign(abs_error=lambda x:abs(x.error_m),sq_error=lambda x:x.error_m**2).groupby('model').agg(mae_m=('abs_error','mean'),mse=('sq_error','mean')).assign(rmse_m=lambda x:np.sqrt(x.mse)).drop(columns='mse').to_csv(O/'backtest_metrics.csv')
rng=np.random.default_rng(a['simulation_seed']); sims=[]
for _ in range(a['simulation_draws']):
    shock=rng.normal(0,.025); s={**base,'growth':np.clip(np.asarray(base['growth'])+shock,-.05,.30),'cfo_margin':np.clip(rng.normal(.52,.035),.40,.64),'capex_margin':np.clip(rng.normal(.23,.045),.12,.38),'discount':np.clip(rng.normal(.10,.015),.065,.15),'terminal_growth':np.clip(rng.normal(.03,.008),.005,.05)}
    cf=forecast(*start,s)[-1]; tv=cf[-1]*(1+s['terminal_growth'])/(s['discount']-s['terminal_growth']); v=(npv(s['discount'],np.r_[0,cf])+tv/(1+s['discount'])**len(cf))/shares
    sims.append(dict(value_per_share=v,growth_shock=shock,cfo_margin=s['cfo_margin'],capex_margin=s['capex_margin'],discount=s['discount'],terminal_growth=s['terminal_growth']))
sim=pd.DataFrame(sims); sim.to_csv(O/'simulation.csv',index=False)
summary={'reverse_dcf_capex_margin':reverse if reverse_feasible else None,'reverse_dcf_feasible':bool(reverse_feasible),'simulation_p05':float(sim.value_per_share.quantile(.05)),'simulation_median':float(sim.value_per_share.median()),'simulation_p95':float(sim.value_per_share.quantile(.95)),'simulation_fraction_above_benchmark':float((sim.value_per_share>price).mean())}; (O/'summary.json').write_text(json.dumps(summary,indent=2))
investment=last.cash_capex_m-f.iloc[-2].cash_capex_m; hurdle=.10; lifetime=10; breakeven=investment/sum((1+hurdle)**(-i) for i in range(1,lifetime+1))
pd.DataFrame([dict(scenario=name,initial_outlay_m=investment,annual_net_cash_m=cf,life_years=lifetime,hurdle=hurdle,npv_m=npv(hurdle,[-investment]+[cf]*lifetime),irr=irr([-investment]+[cf]*lifetime)) for name,cf in [('low',breakeven*.75),('break_even',breakeven),('high',breakeven*1.25)]]).to_csv(O/'capital_budget.csv',index=False)
plt.style.use('seaborn-v0_8-whitegrid')
def save(name): plt.tight_layout(); plt.savefig(O/name,dpi=160); plt.close()
plt.figure(figsize=(9,5))
for c,label in [('operating_cash_m','Operating cash'),('cash_capex_m','Cash capex'),('fcf_m','Free cash flow')]: plt.plot(f.year,f[c]/1000,marker='o',label=label)
plt.ylabel('USD billions'); plt.title('Reported cash flows and derived free cash flow'); plt.legend(); save('cash_flows.png')
plt.figure(figsize=(9,5))
for c in tr.columns[1:]: plt.plot(tr.year,tr[c],marker='o',label=c)
plt.ylabel('Reinvested wealth per $100'); plt.title('Reported total-return benchmarks'); plt.legend(); save('total_returns.png')
plt.figure(figsize=(8,5)); plt.bar(sc.scenario,sc.value_per_share); plt.axhline(price,linestyle='--',label='FY-end price reference'); plt.ylabel('USD per share'); plt.xticks(rotation=15); plt.legend(); plt.title('Conditional equity cash-flow proxy valuation'); save('scenarios.png')
plt.figure(figsize=(8,5)); plt.imshow(sens.values,aspect='auto'); plt.colorbar(label='USD per share'); plt.xticks(range(len(sens.columns)),[f'{x:.0%}' for x in sens.columns]); plt.yticks(range(len(sens.index)),[f'{x:.0%}' for x in sens.index]); plt.xlabel('Terminal growth'); plt.ylabel('Discount rate'); plt.title('Base cash-flow sensitivity'); save('sensitivity.png')
plt.figure(figsize=(8,5)); plt.hist(sim.value_per_share,bins=60); plt.axvline(price,linestyle='--',label='FY-end price reference'); plt.xlabel('USD per share'); plt.ylabel('Scenario draws'); plt.title('Judgmental Monte Carlo valuation'); plt.legend(); save('simulation.png')
plt.figure(figsize=(8,5)); plt.plot(b.year.unique(),b.groupby('year').actual_m.first()/1000,marker='o',label='Actual')
for name,g in b.groupby('model'): plt.plot(g.year,g.predicted_m/1000,marker='o',label=name)
plt.ylabel('USD billions'); plt.title('Expanding-window one-step FCF forecasts'); plt.legend(); save('backtest.png')
print(sc[['scenario','value_per_share','npv_per_share','projected_irr','terminal_pv_share']].to_string(index=False)); print(summary)
