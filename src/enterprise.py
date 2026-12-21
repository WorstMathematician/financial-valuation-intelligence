"""Explicit FCFF/FCFE model with finance leases treated as financing."""
import numpy as np
import pandas as pd
from model import npv, terminal_value

def capm(rf,beta,erp):
    if not np.isfinite([rf,beta,erp]).all() or erp<0: raise ValueError('Invalid CAPM inputs')
    return rf+beta*erp

def wacc(ke,kd,equity,debt,tax):
    if not np.isfinite([ke,kd,equity,debt,tax]).all() or min(equity,debt)<0 or equity+debt<=0 or not 0<=tax<=1: raise ValueError('Invalid capital structure')
    return (equity*ke+debt*kd*(1-tax))/(equity+debt)

def fcff(ebit,tax,da,capex,delta_nwc): return ebit*(1-tax)+da-capex-delta_nwc

def fcfe(unlevered,interest,tax,net_borrowing): return unlevered-interest*(1-tax)+net_borrowing

def discounted(flows,rate,growth):
    tv=terminal_value(flows[-1],rate,growth); tvpv=tv/(1+rate)**len(flows)
    return npv(rate,[0,*flows])+tvpv,tvpv

def run_enterprise(a,returns):
    # Fiscal-year benchmark beta (not a market-vendor daily beta).
    beta=float(returns.MSFT.cov(returns.SP500)/returns.SP500.var()); ke=capm(a['risk_free_assumed'],beta,a['erp_assumed'])
    tax=a['tax_expense_m']/a['pretax_income_m']; kd=a['cost_debt_assumed']; equity=a['price']*a['shares_m']; debt=a['debt_fair_m']+a['finance_lease_liabilities_m']; book_debt=a['debt_book_m']+a['finance_lease_liabilities_m']; cash=a['cash_and_short_term_investments_m']
    base_wacc=wacc(ke,kd,equity,debt,tax); rev=a['revenue_m']; nwc=a['receivables_m']+a['inventory_m']-a['accounts_payable_m']-a['unearned_revenue_m']; prior=a['prior_receivables_m']+a['prior_inventory_m']-a['prior_accounts_payable_m']-a['prior_unearned_revenue_m']
    starts=[a['ebit_m']/rev,a['depreciation_proxy_m']/rev,(a['cash_capex_m']+a['new_finance_lease_assets_m'])/rev,nwc/rev]
    details=[]; values=[]
    for name,s in a['scenario_targets'].items():
        rate=base_wacc+s['wacc_shift']; equity_rate=ke+s['wacc_shift']; g=s['terminal_growth']; n=len(s['growth']); sales=rev*np.cumprod(1+np.array(s['growth'])); targets=[s[k] for k in ['ebit_margin','da_margin','total_capex_margin','nwc_margin']]; margins=[np.linspace(x,y,n+1)[1:] for x,y in zip(starts,targets)]
        ebit,da,capex,working=[sales*m for m in margins]; delta=np.diff(np.r_[nwc,working]); unlevered=fcff(ebit,tax,da,capex,delta)
        # Illustrative constant book debt/revenue financing policy; interest on opening book debt.
        balances=book_debt/rev*sales; opening=np.r_[book_debt,balances[:-1]]; borrowing=balances-opening; interest=kd*opening; levered=fcfe(unlevered,interest,tax,borrowing)
        # Terminal cash flow recomputed from steady-state drivers, not blindly scaled if year-5 growth differs from g.
        next_sales=sales[-1]*(1+g); next_nwc=next_sales*targets[3]; next_fcff=fcff(next_sales*targets[0],tax,next_sales*targets[1],next_sales*targets[2],next_nwc-working[-1]); next_borrow=balances[-1]*g; next_fcfe=fcfe(next_fcff,kd*balances[-1],tax,next_borrow)
        if min(next_fcff,next_fcfe)<=0 or min(rate,equity_rate)<=g: raise ValueError('Terminal assumptions infeasible')
        terminal=next_fcff/(rate-g)/(1+rate)**n; ev=npv(rate,[0,*unlevered])+terminal
        eq_terminal=next_fcfe/(equity_rate-g)/(1+equity_rate)**n; direct=npv(equity_rate,[0,*levered])+eq_terminal+cash
        values.append(dict(scenario=name,beta=beta,cost_equity=equity_rate,wacc=rate,tax=tax,enterprise_value_m=ev,net_debt_m=debt-cash,fcff_equity_value_m=ev-debt+cash,fcff_per_share=(ev-debt+cash)/a['shares_m'],fcfe_per_share=direct/a['shares_m'],terminal_share=terminal/ev,terminal_fcff_m=next_fcff,terminal_fcfe_m=next_fcfe))
        for i in range(n): details.append(dict(scenario=name,year=a['year']+i+1,revenue_m=sales[i],ebit_m=ebit[i],da_m=da[i],total_capex_m=capex[i],delta_nwc_m=delta[i],fcff_m=unlevered[i],net_borrowing_m=borrowing[i],interest_m=interest[i],fcfe_m=levered[i]))
    anchor={'beta':beta,'cost_equity':ke,'wacc':base_wacc,'tax':tax,'historical_fcff_proxy_m':float(fcff(a['ebit_m'],tax,a['depreciation_proxy_m'],a['cash_capex_m']+a['new_finance_lease_assets_m'],nwc-prior)),'debt_market_proxy_m':debt,'equity_market_m':equity,'nwc_m':nwc,'prior_nwc_m':prior}
    return pd.DataFrame(values),pd.DataFrame(details),anchor
