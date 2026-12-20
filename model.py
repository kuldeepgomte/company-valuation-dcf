"""Transparent unlevered free cash flow DCF, in INR crore."""
from math import isfinite
SCENARIOS={"Bear":(-.03,-.025),"Base":(0,0),"Bull":(.02,.02)}
def valuation(a,scenario="Base",wacc=None,g=None):
    if scenario not in SCENARIOS: raise ValueError("Unknown scenario")
    wacc=float(a["wacc"] if wacc is None else wacc)
    g=float(a["terminal_growth"] if g is None else g)
    if not(isfinite(wacc) and isfinite(g) and -.1 < g < wacc < 1): raise ValueError("Require terminal growth < WACC < 100%, and growth > -10%")
    if len(a["growth_rates"])!=5 or a["revenue_cr"]<=0 or a["shares_cr"]<=0: raise ValueError("Positive revenue/shares and five growth assumptions required")
    if not (0<=a["tax_rate"]<=1 and 0<=a["nwc_pct_revenue"]<=1 and a["da_pct_revenue"]>=0 and a["capex_pct_revenue"]>=0): raise ValueError("Invalid operating assumptions")
    dg,dm=SCENARIOS[scenario]; margin=a["ebit_margin"]+dm
    if not 0<=margin<=1: raise ValueError("Invalid EBIT margin")
    prev=float(a["revenue_cr"]);rows=[]
    for i,base_growth in enumerate(a["growth_rates"],1):
        growth=base_growth+dg
        if not -1<growth<1: raise ValueError("Invalid yearly growth")
        revenue=prev*(1+growth)
        ebit=revenue*margin; nopat=ebit*(1-a["tax_rate"])
        da=revenue*a["da_pct_revenue"]; capex=revenue*a["capex_pct_revenue"]
        nwc=(revenue-prev)*a["nwc_pct_revenue"]
        fcff=nopat+da-capex-nwc
        rows.append(dict(year=a["base_year"]+i,growth=growth,revenue=revenue,ebit=ebit,nopat=nopat,da=da,capex=capex,delta_nwc=nwc,fcff=fcff,pv_fcff=fcff/(1+wacc)**i))
        prev=revenue
    terminal=rows[-1]["fcff"]*(1+g)/(wacc-g)
    pv_terminal=terminal/(1+wacc)**5; pv_explicit=sum(r["pv_fcff"] for r in rows)
    ev=pv_explicit+pv_terminal; equity=ev+a["cash_cr"]-a["debt_cr"]
    return dict(scenario=scenario,wacc=wacc,terminal_growth=g,forecast=rows,pv_explicit=pv_explicit,
                terminal_value=terminal,pv_terminal=pv_terminal,enterprise_value=ev,equity_value=equity,per_share=equity/a["shares_cr"])
def sensitivity(a,scenario,wacc,g):
    rates=[wacc-.02,wacc-.01,wacc,wacc+.01,wacc+.02]
    growths=[g-.01,g-.005,g,g+.005,g+.01]
    return rates,growths,[[valuation(a,scenario,r,t)["per_share"] if -.1<t<r<1 else None for t in growths] for r in rates]
