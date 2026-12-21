import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor

ASSETS=['MSFT','SP500','NASDAQ_Computer']

def chain_returns(segments):
    rows=[]
    for name,grp in segments.groupby('segment',sort=False):
        g=grp.sort_values('year').set_index('year')[ASSETS]
        if not np.all(np.diff(g.index)==1) or (g<=0).any().any(): raise ValueError('Noncontiguous or invalid return segment')
        rows.append(g.pct_change().dropna())
    r=pd.concat(rows); r=r[~r.index.duplicated(keep='first')].sort_index()
    if not np.all(np.diff(r.index)==1): raise ValueError('Missing annual returns')
    return r

def backtest(history):
    h=history.sort_values('year').copy(); h['fcf']=h.operating_cash_m-h.cash_capex_m; h['fcf_margin']=h.fcf/h.revenue_m; h['rev_growth']=h.revenue_m.pct_change(); h['capex_margin']=h.cash_capex_m/h.revenue_m
    X=h[['fcf','fcf_margin','rev_growth','capex_margin']].shift(1); y=h.fcf
    rows=[]
    for i in range(7,len(h)):
        past=h.iloc[:i]; tr=X.iloc[2:i]; target=y.iloc[2:i]; test=X.iloc[[i]]; t=np.arange(i)
        preds={'naive':past.fcf.iloc[-1], 'linear_trend':np.polyval(np.polyfit(t,past.fcf,1),i), 'driver_ratio':past.revenue_m.iloc[-1]*(1+past.rev_growth.tail(3).median())*past.fcf_margin.tail(3).mean()}
        for name,model in [('ridge',make_pipeline(StandardScaler(),Ridge(alpha=10))),('random_forest',RandomForestRegressor(n_estimators=200,min_samples_leaf=2,max_depth=3,random_state=42,n_jobs=1))]:
            model.fit(tr,target); preds[name]=model.predict(test)[0]
        for name,p in preds.items(): rows.append({'year':int(h.year.iloc[i]),'model':name,'actual_m':y.iloc[i],'predicted_m':float(p),'error_m':float(p-y.iloc[i]),'train_end':int(h.year.iloc[i-1]),'train_n':i-2 if name in ('ridge','random_forest') else i})
    b=pd.DataFrame(rows); metrics=b.assign(a=lambda x:x.error_m.abs(),s=lambda x:x.error_m**2).groupby('model').agg(mae_m=('a','mean'),rmse_m=('s',lambda x:np.sqrt(x.mean())),n=('s','size')).sort_values('mae_m').reset_index()
    return b,metrics

def weights(r,method='min_variance',rf=.04,target=None):
    mu=r.mean().to_numpy(); cov=r.cov().to_numpy(); n=len(mu); init=np.ones(n)/n
    def risk(w): return float(np.sqrt(max(w@cov@w,1e-15)))
    if method=='min_variance': fun=lambda w:risk(w)
    elif method=='max_sharpe': fun=lambda w:-(w@mu-rf)/risk(w)
    else: raise ValueError('Unknown optimization method')
    constraints=[{'type':'eq','fun':lambda w:w.sum()-1}]
    if target is not None: constraints.append({'type':'eq','fun':lambda w:w@mu-target})
    ans=minimize(fun,init,method='SLSQP',bounds=[(0,1)]*n,constraints=constraints,options={'ftol':1e-11,'maxiter':500})
    if not ans.success or abs(ans.x.sum()-1)>1e-6 or min(ans.x)<-1e-7: raise ValueError(ans.message)
    return ans.x

def portfolio(r,rf=.04):
    mu=r.mean().to_numpy(); cov=r.cov().to_numpy(); front=[]
    for target in np.linspace(mu.min(),mu.max(),40):
        w=weights(r,target=target); front.append(dict(expected_return=w@mu,volatility=np.sqrt(w@cov@w),**dict(zip(ASSETS,w))))
    alloc=[]
    for name in ['equal_weight','min_variance','max_sharpe']:
        w=np.ones(len(ASSETS))/len(ASSETS) if name=='equal_weight' else weights(r,name,rf)
        sd=np.sqrt(w@cov@w); alloc.append(dict(strategy=name,expected_return=w@mu,volatility=sd,sharpe=(w@mu-rf)/sd,**dict(zip(ASSETS,w))))
    rows=[]
    for i in range(5,len(r)):
        train=r.iloc[:i]; actual=r.iloc[i].to_numpy()
        for name in ['equal_weight','min_variance','max_sharpe','SP500_only']:
            w=np.ones(3)/3 if name=='equal_weight' else np.array([0,1,0]) if name=='SP500_only' else weights(train,name,rf)
            rows.append(dict(year=int(r.index[i]),strategy=name,return_realized=w@actual,**dict(zip(ASSETS,w))))
    b=pd.DataFrame(rows); b['wealth']=b.groupby('strategy').return_realized.transform(lambda s:100*(1+s).cumprod())
    return pd.DataFrame(front),pd.DataFrame(alloc),b

def comparables(peers,market):
    p=peers.sort_values(['ticker','year']).copy(); p['fcf_m']=p.operating_cash_m-p.cash_capex_m; p['revenue_growth']=p.groupby('ticker').revenue_m.pct_change(); p['ebit_margin']=p.ebit_m/p.revenue_m; p['capex_margin']=p.cash_capex_m/p.revenue_m; p['fcf_margin']=p.fcf_m/p.revenue_m
    c=p[p.year==2025].merge(market,on='ticker',validate='one_to_one'); c['price_sales']=c.market_cap_m/c.revenue_m; c['price_cash_fcf']=c.market_cap_m/c.fcf_m; c['fundamentals_lag_days']=(pd.to_datetime(c.market_date)-pd.to_datetime(c.period_end)).dt.days
    ref=c[c.ticker!='MSFT']; ms=c[c.ticker=='MSFT'].iloc[0]; implied=pd.DataFrame([{'method':'peer_median_price_sales','multiple':ref.price_sales.median(),'implied_equity_m':ref.price_sales.median()*ms.revenue_m},{'method':'peer_median_price_cash_fcf','multiple':ref.price_cash_fcf.median(),'implied_equity_m':ref.price_cash_fcf.median()*ms.fcf_m}]); return p,c,implied
