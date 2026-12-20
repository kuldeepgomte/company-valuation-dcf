"""Run a five-year DCF and generate dashboard, sensitivity and CSV reports."""
import argparse,json
from pathlib import Path
import numpy as np
from model import valuation,sensitivity,SCENARIOS
from reporting import *
ROOT=Path(__file__).resolve().parent
def run(a,out,scenario,wacc=None,g=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    r=valuation(a,scenario,wacc,g);f=r["forecast"]
    m=[("Enterprise value",f'{r["enterprise_value"]:,.0f} cr',"PV of FCFF + terminal value"),
       ("Equity value",f'{r["equity_value"]:,.0f} cr',"EV + cash − debt"),
       ("Value per share",f'₹{r["per_share"]:,.2f}',"Illustrative fair value"),
       ("WACC",f'{r["wacc"]:.1%}',f'Terminal growth {r["terminal_growth"]:.1%}')]
    # Matplotlib default font supports INR symbol.
    subtitle=f'{a["name"]}  |  {scenario} scenario  |  INR crore unless noted'
    fig=page("Company valuation",subtitle,m)
    ax=panel(fig,[.075,.17,.43,.43],"Five-year revenue forecast","INR crore")
    yrs=[x["year"] for x in f];rev=[x["revenue"] for x in f]
    ax.bar(yrs,rev,color=BLUE,width=.6);ax.set_xticks(yrs);ax.set_ylim(0,max(rev)*1.18)
    for x,y in zip(yrs,rev): ax.text(x,y+max(rev)*.02,f"{y:,.0f}",ha="center",fontsize=9)
    ax=panel(fig,[.575,.17,.35,.43],"Enterprise value composition","INR crore")
    parts=[r["pv_explicit"],r["pv_terminal"]]
    ax.bar(["Forecast cash flows","Terminal value"],parts,color=[TEAL,BLUE],width=.58)
    ax.set_ylim(0,max(parts)*1.22)
    for i,v in enumerate(parts):ax.text(i,v+max(parts)*.025,f'{v:,.0f}',ha="center",weight="bold")
    fig.text(.575,.105,f"Terminal value represents {r['pv_terminal']/r['enterprise_value']:.1%} of enterprise value." if r["enterprise_value"] else "Enterprise value is zero.",fontsize=9,color=MUTED)
    save(fig,out/"dashboard.png")
    rates,gs,values=sensitivity(a,scenario,r["wacc"],r["terminal_growth"])
    fig=page("Valuation sensitivity",subtitle,[("EBIT margin",f'{(a["ebit_margin"]+SCENARIOS[scenario][1]):.1%}',"Scenario-adjusted"),
              ("First-year FCFF",f'{f[0]["fcff"]:,.1f} cr',"Unlevered cash flow"),("Final-year FCFF",f'{f[-1]["fcff"]:,.1f} cr',"Before terminal value")])
    ax=fig.add_axes([.10,.17,.43,.43],facecolor="white");grid=np.array([[np.nan if x is None else x for x in row] for row in values])
    im=ax.imshow(grid,cmap="RdYlGn",aspect="auto")
    ax.set_xticks(range(5),[f"{v:.1%}" for v in gs]);ax.set_yticks(range(5),[f"{v:.1%}" for v in rates])
    ax.set_xlabel("Terminal growth");ax.set_ylabel("WACC");ax.set_title("Implied value per share (₹)",loc="left",pad=10)
    for i,row in enumerate(values):
        for j,v in enumerate(row):
            rgb=im.cmap(im.norm(v))[:3] if v is not None else (1,1,1)
            luminance=sum(w*x for w,x in zip((.2126,.7152,.0722),rgb))
            ax.text(j,i,"N/A" if v is None else f"{v:.1f}",ha="center",va="center",fontsize=10,color="white" if luminance<.43 else "#15283c",weight="bold" if (i,j)==(2,2) else "normal")
    ax=panel(fig,[.61,.17,.31,.43],"Bear / Base / Bull","INR per share")
    v=[valuation(a,s,r["wacc"],r["terminal_growth"])["per_share"] for s in SCENARIOS]
    ax.bar(list(SCENARIOS),v,color=[RED,BLUE,TEAL]);ax.set_ylim(min(0,min(v)*1.2),max(1,max(v)*1.25))
    for i,x in enumerate(v):ax.text(i,x+(max(v)-min(v)+1)*.05,f"{x:.1f}",ha="center")
    save(fig,out/"sensitivity.png")
    csv_file(out/"forecast.csv",[{k:round(v,5) if isinstance(v,float) else v for k,v in y.items()} for y in f])
    csv_file(out/"sensitivity.csv",[dict(wacc=round(w,4),terminal_growth=round(t,4),per_share="" if values[i][j] is None else round(values[i][j],4)) for i,w in enumerate(rates) for j,t in enumerate(gs)])
    json_file(out/"valuation.json",{k:v for k,v in r.items() if k!="forecast"})
    html_report(out,"Company valuation & DCF",subtitle,m,[("Valuation overview","dashboard.png"),("Sensitivity and scenarios","sensitivity.png")],["forecast.csv","sensitivity.csv","valuation.json"],"The implied share value is purely illustrative. Change the assumptions and re-run to compare scenarios.")
    return r
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input",type=Path,default=ROOT/"data/company.json");p.add_argument("--out",type=Path,default=ROOT/"output");p.add_argument("--scenario",choices=SCENARIOS,default="Base");p.add_argument("--wacc",type=float,help="Decimal, e.g. 0.12");p.add_argument("--growth",type=float,help="Terminal growth, decimal")
    x=p.parse_args();r=run(json.loads(x.input.read_text()),x.out,x.scenario,x.wacc,x.growth)
    print(f"Enterprise value: {r['enterprise_value']:.2f} cr; value/share: {r['per_share']:.2f}. Reports: {x.out}")
