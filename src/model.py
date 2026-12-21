"""Annual, end-of-period cash-flow valuation. Currency: USD millions unless noted."""
import numpy as np

def npv(rate, flows):
    flows = np.asarray(flows, dtype=float)
    if not np.isfinite(rate) or rate <= -1 or flows.ndim != 1 or not len(flows) or not np.isfinite(flows).all():
        raise ValueError('Invalid rate or cash flows')
    return float(np.sum(flows / (1 + rate) ** np.arange(len(flows))))

def irr(flows):
    """Unique conventional IRR only: negative initial flow, nonnegative later flows."""
    f = np.asarray(flows, dtype=float)
    if f.ndim != 1 or len(f) < 2 or not np.isfinite(f).all() or f[0] >= 0 or np.any(f[1:] < 0) or not np.any(f[1:] > 0):
        raise ValueError('IRR requires conventional cash flows')
    lo, hi = -0.999, 1.0
    while npv(hi, f) > 0 and hi < 1e6:
        hi = 2 * hi + 1
    if npv(lo, f) < 0 or npv(hi, f) > 0:
        raise ValueError('IRR outside numerical bracket')
    for _ in range(120):
        mid = (lo + hi) / 2
        if npv(mid, f) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

def terminal_value(final_cf, discount, growth):
    if not np.isfinite([final_cf, discount, growth]).all() or not discount > growth > -1 or final_cf <= 0:
        raise ValueError('Require positive terminal cash flow and discount > growth > -1')
    return final_cf * (1 + growth) / (discount - growth)

def forecast(revenue, cfo_margin_start, capex_margin_start, scenario, sbc_margin=0):
    growth = np.asarray(scenario['growth'], float)
    if not len(growth) or not np.isfinite(growth).all() or np.any(growth <= -1) or revenue <= 0:
        raise ValueError('Invalid revenue or growth')
    if not all(0 <= x <= 1 for x in [cfo_margin_start, capex_margin_start, scenario['cfo_margin'], scenario['capex_margin'], sbc_margin]):
        raise ValueError('Margins outside [0,1]')
    n = len(growth)
    sales = revenue * np.cumprod(1 + growth)
    cfo = np.linspace(cfo_margin_start, scenario['cfo_margin'], n+1)[1:] * sales
    capex = np.linspace(capex_margin_start, scenario['capex_margin'], n+1)[1:] * sales
    return sales, cfo, capex, cfo-capex-sbc_margin*sales

def valuation(cash, discount, growth, shares_m, price):
    cash = np.asarray(cash, float)
    if cash.ndim != 1 or not len(cash) or not np.isfinite(cash).all() or shares_m <= 0 or price <= 0:
        raise ValueError('Invalid valuation inputs')
    tv = terminal_value(cash[-1], discount, growth)
    future = cash.copy(); future[-1] += tv
    pv = npv(discount, np.r_[0, future]); tv_pv = tv/(1+discount)**len(cash)
    per_share = pv/shares_m
    flows = np.r_[-price, future/shares_m]
    return dict(equity_value_m=pv, value_per_share=per_share, npv_per_share=per_share-price,
                projected_irr=irr(flows) if np.all(flows[1:]>=0) else np.nan,
                terminal_value_m=tv, terminal_pv_share=tv_pv/pv,
                pv_forecast_m=pv-tv_pv, pv_terminal_m=tv_pv)
