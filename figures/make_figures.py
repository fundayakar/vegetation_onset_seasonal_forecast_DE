"""Publication figures from the archived data; no training or holdout selection."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"
DATA = ROOT / "analysis"
INK = "#20394A"
MUTED = "#5C7180"
TEAL = "#16847F"
BLUE = "#356E9B"
ORANGE = "#C36B36"
GREY = "#E7EDF0"
LIGHT = "#F3F6F7"
PURPLE = "#7961A5"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.labelcolor": INK,
    "text.color": INK, "axes.edgecolor": "#AAB8BD", "xtick.color": MUTED,
    "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42, "svg.fonttype": "none", "savefig.facecolor": "white",
})
COMBOS = [(2017, "RF"), (2017, "XGBoost"), (2018, "RF"), (2018, "XGBoost")]
LABELS = ["RF · 2017", "XGB · 2017", "RF · 2018", "XGB · 2018"]
CMAP = LinearSegmentedColormap.from_list("paired", ["#B65B35", "#F8F7F3", "#197D83"])

def save(fig, stem):
    for ext in ["png", "pdf", "svg"]:
        fig.savefig(OUT / f"{stem}.{ext}", dpi=600, facecolor="white", bbox_inches="tight", pad_inches=.12)
    plt.close(fig)

def panel(ax, letter, title):
    ax.set_title(f"{letter}   {title}", loc="left", fontsize=13, fontweight="bold", pad=12)

def card(ax, x, y, w, h, title, detail, color=BLUE):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.008,rounding_size=.012",
                               lw=.9,ec=color,fc="white"))
    ax.add_patch(Rectangle((x,y),.008,h,fc=color,ec="none"))
    ax.text(x+.022,y+h-.065,title,weight="bold",fontsize=11,va="top",color=color)
    ax.text(x+.022,y+h-.225,detail,fontsize=9.4,va="top",linespacing=1.45)

def arrow(ax, x1, y1, x2, y2):
    ax.annotate("",xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle="-|>",color=MUTED,lw=1.1))

def design():
    fig=plt.figure(figsize=(11.5,8.0),layout="constrained")
    gs=fig.add_gridspec(3,2,height_ratios=[1.05,1.3,1.18],width_ratios=[1.05,1])
    a=fig.add_subplot(gs[0,:]); a.set(xlim=(-.01,1.01),ylim=(0,1)); a.axis("off")
    panel(a,"A","Data and fixed reference")
    card(a,.005,.36,.235,.58,"Satellite observations","MODIS NDVI (1 km)\nMCD12Q1 land cover (500 m)",TEAL)
    card(a,.265,.36,.235,.58,"Observed hydroclimate","ERA5-Land temperature,\nprecipitation, surface soil moisture",BLUE)
    card(a,.525,.36,.22,.58,"Seasonal forecasts","ECMWF Systems 5 / 51\nTemperature and precipitation",ORANGE)
    card(a,.775,.36,.22,.58,"Reference 2001–2016","Fixed land-cover strata\nMonthly means and SDs",PURPLE)
    for x in [.1225,.3825,.635,.885]: arrow(a,x,.35,x,.24)
    a.add_patch(FancyBboxPatch((.005,.015),.99,.21,boxstyle="round,pad=.004,rounding_size=.01",fc=LIGHT,ec="none"))
    a.text(.5,.12,"16 federal states × 3 land-cover classes × April–October  |  336 observations per year",
           fontsize=11.1,weight="bold",ha="center",va="center")
    b=fig.add_subplot(gs[1,0]); b.set(xlim=(0,1),ylim=(0,1)); b.axis("off")
    panel(b,"B","Matched predictor configurations")
    b.text(.01,.91,"Shared: NDVI and soil moisture (t−1 to t−3);",weight="bold",fontsize=10)
    b.text(.01,.83,"temperature and precipitation (t−1 and t−2); season + land cover",fontsize=9.2)
    x=[.015,.37,.57,.77]; y=[.60,.42,.24]
    for xpos,head in zip(x,["Configuration","Weather t−3","Forecast t","Observed t"]):
        b.text(xpos+.015,.72,head,fontsize=9.1,weight="bold")
    for row,(label,chosen,color) in enumerate([("Antecedent",0,BLUE),("Seasonal forecast",1,ORANGE),("Observed weather",2,PURPLE)]):
        b.text(x[0]+.01,y[row]+.048,label,va="center",fontsize=10,weight="bold",color=color)
        for j in range(3):
            b.add_patch(FancyBboxPatch((x[j+1],y[row]),.17,.096,boxstyle="round,pad=.005",fc=color if j==chosen else GREY,ec="none"))
            b.text(x[j+1]+.085,y[row]+.048,"T + P" if j==chosen else "—",ha="center",va="center",color="white" if j==chosen else MUTED,fontsize=10,weight="bold" if j==chosen else "normal")
    b.text(.015,.065,"Sensitivity: retain all lags + forecasts (additive), or remove t−3 T + P only.",fontsize=9,wrap=True)
    c=fig.add_subplot(gs[1,1]); c.set(xlim=(0,1),ylim=(0,1)); c.axis("off")
    panel(c,"C","Timing and onset definition")
    c.text(.01,.90,"Illustrative sequence (not observed data)",fontsize=9,color=MUTED)
    c.plot([.08,.90],[.42,.42],ls="--",lw=1.4,color=MUTED)
    c.text(.075,.38,"NDVI z = −1",fontsize=9,color=MUTED,va="top")
    c.plot([.24,.74],[.65,.23],color=TEAL,lw=2.7,marker="o",ms=8)
    c.scatter([.74],[.23],s=140,fc="none",ec=ORANGE,lw=2,zorder=5)
    c.text(.24,.75,"Eligible",ha="center",weight="bold",color=TEAL)
    c.text(.74,.13,"New onset",ha="center",weight="bold",color=ORANGE)
    c.text(.24,.04,"t−1",ha="center",weight="bold"); c.text(.74,.04,"t",ha="center",weight="bold")
    c.text(.97,.70,"Forecast initialized\nfirst day of t−1",ha="right",va="top",fontsize=9,color=ORANGE)
    c.text(.97,.51,"Full t−1 observations\navailable later",ha="right",va="center",fontsize=8.8,color=MUTED)
    d=fig.add_subplot(gs[2,:]); d.set(xlim=(0,1),ylim=(0,1)); d.axis("off")
    panel(d,"D","Chronological evaluation")
    d.text(.006,.89,"Reference only",color=PURPLE,weight="bold"); d.text(.006,.80,"2001–2016",fontsize=10)
    d.add_patch(FancyBboxPatch((.006,.12),.138,.61,boxstyle="round,pad=.005",fc="#EDE8F5",ec=PURPLE,lw=.8))
    d.text(.075,.425,"Fixed\nstatistics",ha="center",va="center",color=PURPLE,weight="bold")
    d.text(.17,.91,"Development: expanding training windows",weight="bold",color=BLUE)
    d.text(.857,.91,"Holdout",weight="bold",color=ORANGE)
    xx=np.linspace(.17,.94,10); W=.076
    for j,year in enumerate(range(2017,2026)):
        d.text(xx[j]+W/2,.80,str(year),ha="center",fontsize=9.2)
    for i,year in enumerate(range(2020,2026)):
        yy=.68-i*.103
        for j,yr in enumerate(range(2017,2026)):
            if yr>year: continue
            col=BLUE if yr<year else (ORANGE if year==2025 else TEAL)
            d.add_patch(Rectangle((xx[j],yy),W,.077,fc=col,ec="white",lw=.6))
    d.text(.17,.009,"Training",color=BLUE,weight="bold",fontsize=9.5)
    d.text(.32,.009,"Rolling test",color=TEAL,weight="bold",fontsize=9.5)
    d.text(.49,.009,"Frozen holdout",color=ORANGE,weight="bold",fontsize=9.5)
    d.text(.995,.009,"Repeat with training starting in 2018",ha="right",fontsize=9)
    save(fig,"Figure_1_study_design")

def annual():
    df=pd.read_csv(DATA/"results/paired_years.csv")
    df=df.query("variant == 'forecast_shift' and baseline == 'antecedent'")
    hold=pd.read_csv(DATA/"diagnostics/holdout_onset_probability_diagnostics.csv")
    s1=pd.read_csv(DATA/"supplement/Table_S1_rolling_annual_metrics.csv")
    n=s1.query("start == 2017 and model == 'RF' and variant == 'antecedent'").sort_values("year")
    labels=[f"{int(y)}\n{int(e)}/{int(q)}" for y,e,q in zip(n.year,n.onset_events,n.onset_n)]+["Mean\n2020–24","2025\n26/290"]
    fig,axs=plt.subplots(2,1,figsize=(10.9,5.8),layout="constrained")
    for ax,metric,title,letter,lim in zip(axs,["onset_ap","onset_brier"],["Change in onset average precision","Change in onset Brier score"],["A","B"],[.15,.06]):
        rows=[]
        for start,model in COMBOS:
            vals=df[(df.start==start)&(df.model==model)&(df.metric==metric)].sort_values("year").delta.to_numpy()
            q=hold[(hold.start==start)&(hold.model==model)].set_index("variant")
            h=q.loc["forecast_shift",metric.split("_")[1]]-q.loc["antecedent",metric.split("_")[1]]
            if metric.endswith("brier"): h=-h
            rows.append([*vals,vals.mean(),h])
        z=np.array(rows); lim=max(lim,np.abs(z).max())
        im=ax.imshow(z,aspect="auto",cmap=CMAP,norm=TwoSlopeNorm(vmin=-lim,vcenter=0,vmax=lim))
        ax.set_xticks(range(7),labels); ax.set_yticks(range(4),LABELS)
        for i in range(4):
            for j in range(7):
                ax.text(j,i,f"{z[i,j]:+.4f}",ha="center",va="center",
                        color="white" if abs(z[i,j])>.60*lim else INK,weight="bold" if j>=5 else "normal")
        ax.set_xticks(np.arange(-.5,7,1),minor=True); ax.set_yticks(np.arange(-.5,4,1),minor=True)
        ax.grid(which="minor",color="white",lw=2); ax.tick_params(which="both",length=0)
        for x in [4.5,5.5]: ax.axvline(x,color=INK,lw=1.8)
        panel(ax,letter,title)
        cb=fig.colorbar(im,ax=ax,fraction=.026,pad=.025); cb.set_label("Paired score difference",fontsize=9)
    fig.supxlabel("Test season (onsets / eligible observations); positive values favour seasonal forecasts",fontsize=10)
    save(fig,"Figure_2_annual_paired_skill")

def probability():
    h=pd.read_csv(DATA/"diagnostics/holdout_frozen_predictions.csv")
    h=h[h.eligible & h.scenario.isin(["antecedent","forecast_shift"])]
    wide=h.pivot(index=["start","model","year","month","adm1","lc_name","event"],columns="scenario",values="p").reset_index()
    wide["delta"]=wide.forecast_shift-wide.antecedent
    assert len(wide)==1160
    rng=np.random.default_rng(42)
    fig=plt.figure(figsize=(11.5,5.9),layout="constrained")
    gs=fig.add_gridspec(1,2,width_ratios=[1.55,1])
    a=fig.add_subplot(gs[0,0]); b=fig.add_subplot(gs[0,1])
    panel(a,"A","Paired change in predicted onset probability")
    for i,(start,model) in enumerate(COMBOS):
        q=wide[(wide.start==start)&(wide.model==model)]
        assert len(q)==290 and q.event.sum()==26
        for event,col,shift in [(0,BLUE,-.22),(1,ORANGE,.22)]:
            v=q[q.event==event].delta.to_numpy(); pos=i+shift
            violin=a.violinplot(v,positions=[pos],vert=False,widths=.31,showextrema=False,points=160,bw_method="scott")
            for body in violin["bodies"]:
                path=body.get_paths()[0]; path.vertices[:,1]=np.minimum(path.vertices[:,1],pos)
                body.set_facecolor(col);body.set_edgecolor("none");body.set_alpha(.28)
            a.scatter(v,pos+rng.uniform(.025,.115,len(v)),s=7 if event==0 else 14,color=col,alpha=.31 if event==0 else .78,linewidths=0)
            lo,mid,hi=np.quantile(v,[.25,.5,.75])
            a.plot([lo,hi],[pos,pos],lw=3,color=col,solid_capstyle="round")
            a.scatter([mid],[pos],marker="|",s=95,color=INK,zorder=6)
    a.axvline(0,color=INK,ls="--",lw=1); a.set_yticks(range(4),LABELS); a.invert_yaxis()
    a.set_xlabel("Seasonal forecast probability − antecedent probability")
    a.set_xlim(-.12,.42); a.grid(axis="x",alpha=.16)
    a.legend(handles=[Line2D([0],[0],marker="o",color="none",markerfacecolor=BLUE,markeredgecolor=BLUE,label="No onset (n = 264)"),
                      Line2D([0],[0],marker="o",color="none",markerfacecolor=ORANGE,markeredgecolor=ORANGE,label="New onset (n = 26)")],loc="lower center",bbox_to_anchor=(.5,-.23),ncol=2,frameon=False)
    panel(b,"B","Mean probability vs observed onset rate")
    for i,(start,model) in enumerate(COMBOS):
        q=wide[(wide.start==start)&(wide.model==model)]
        x=q.antecedent.mean(); y=q.forecast_shift.mean()
        b.plot([x,y],[i,i],color="#A6B6BF",lw=2)
        b.scatter(x,i,c=BLUE,s=68,zorder=3); b.scatter(y,i,c=ORANGE,s=68,zorder=3)
        b.text(x,i-.15,f"{x:.3f}",ha="center",fontsize=9,color=BLUE)
        b.text(y,i+.23,f"{y:.3f}",ha="center",fontsize=9,color=ORANGE)
    b.axvline(26/290,ls="--",color=TEAL,lw=1.8)
    b.text(26/290,.95,"Observed 0.090",transform=b.get_xaxis_transform(),ha="left",va="top",color=TEAL,fontsize=9,weight="bold")
    b.set(xlim=(0,.38),ylim=(3.53,-.55),xlabel="Mean probability")
    b.set_yticks(range(4),LABELS); b.grid(axis="x",alpha=.16)
    b.legend(handles=[Line2D([0],[0],marker="o",color="none",markerfacecolor=BLUE,markeredgecolor=BLUE,label="Antecedent"),
                      Line2D([0],[0],marker="o",color="none",markerfacecolor=ORANGE,markeredgecolor=ORANGE,label="Seasonal forecast")],
             loc="lower center",bbox_to_anchor=(.5,-.23),frameon=False,ncol=2)
    save(fig,"Figure_3_holdout_probability_shift")

def cover():
    counts=pd.read_csv(DATA/"supplement/Table_S5_onset_counts_by_year_and_land_cover.csv")
    scores=pd.read_csv(DATA/"supplement/Table_S4_onset_AP_by_land_cover.csv")
    cov=["cropland","grassland","forest"]
    fig,axs=plt.subplots(1,2,figsize=(10.8,3.65),layout="constrained",gridspec_kw={"width_ratios":[1.35,1]})
    a,b=axs
    c=counts.pivot(index="lc_name",columns="year",values="prevalence").reindex(cov)
    ev=counts.pivot(index="lc_name",columns="year",values="events").reindex(cov)
    en=counts.pivot(index="lc_name",columns="year",values="n").reindex(cov)
    im=a.imshow(c,cmap="YlGnBu",vmin=0,vmax=.42,aspect="auto")
    for i in range(3):
        for j in range(6):
            a.text(j,i,f"{ev.iloc[i,j]}/{en.iloc[i,j]}",ha="center",va="center",fontsize=9,color="white" if c.iloc[i,j]>.25 else INK)
    a.axvline(4.5,color=INK,lw=2)
    a.set_xticks(range(6),c.columns); a.set_yticks(range(3),[x.capitalize() for x in cov])
    panel(a,"A","Onset prevalence by year and land cover")
    cb=fig.colorbar(im,ax=a,fraction=.035,pad=.02);cb.set_label("Onset fraction",fontsize=9)
    s=np.array([[scores[(scores.lc_name==lc)&(scores.start==yr)&(scores.model==mo)].mean_delta_ap.iloc[0] for yr,mo in COMBOS] for lc in cov])
    im=b.imshow(s,cmap=CMAP,norm=TwoSlopeNorm(vmin=-.04,vcenter=0,vmax=.04),aspect="auto")
    for i in range(3):
        for j in range(4):
            b.text(j,i,f"{s[i,j]:+.3f}",ha="center",va="center",fontsize=9,color="white" if abs(s[i,j])>.024 else INK)
    b.set_xticks(range(4),["RF\n2017","XGB\n2017","RF\n2018","XGB\n2018"])
    b.set_yticks(range(3),[x.capitalize() for x in cov])
    panel(b,"B","Mean change in onset AP, 2020–2024")
    cb=fig.colorbar(im,ax=b,fraction=.045,pad=.02);cb.set_label("Paired AP difference",fontsize=9)
    for ax,cols in [(a,6),(b,4)]:
        ax.set_xticks(np.arange(-.5,cols,1),minor=True);ax.set_yticks(np.arange(-.5,3,1),minor=True)
        ax.grid(which="minor",color="white",lw=2);ax.tick_params(which="both",length=0)
    save(fig,"Figure_S1_land_cover")

if __name__=="__main__":
    design()
    annual()
    probability()
    cover()
