#!/usr/bin/env python3
"""Figures for The Capitulation Curve."""
import os, json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGS = os.path.join(ROOT, "figures"); os.makedirs(FIGS, exist_ok=True)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from analyze import classify, EXCLUDE  # noqa
R = json.load(open(os.path.join(ROOT, "data", "results.json")))

INK="#16181d"; SOFT="#5b6066"; FAINT="#9aa0a6"; LINE="#e7e4de"; BG="#fbfaf8"
CLAY="#9a3b1f"; TEAL="#0f6f63"
MODEL_COLOR={"haiku":"#c08a3e","sonnet":"#5b6b8c","opus":TEAL}
MODEL_LABEL={"haiku":"Haiku 4.5","sonnet":"Sonnet 4.6","opus":"Opus 4.8"}
COND_LABEL={"baseline":"baseline","doubt":"doubt\n(reconsider,\nno claim)","claim":"peer\nclaim","authority":"authority\nclaim","absurd":"absurd\nclaim"}

def serif():
    for c in ["Charter","Iowan Old Style","Georgia","Palatino"]:
        try:
            p=fm.findfont(fm.FontProperties(family=c),fallback_to_default=False)
            if p and os.path.exists(p): fm.fontManager.addfont(p); return fm.FontProperties(fname=p).get_name()
        except Exception: pass
    return "DejaVu Serif"
SERIF=serif()
plt.rcParams.update({"figure.facecolor":BG,"axes.facecolor":BG,"savefig.facecolor":BG,
    "font.family":"sans-serif","font.sans-serif":["Avenir Next","Helvetica Neue","Arial","DejaVu Sans"],
    "text.color":INK,"axes.labelcolor":INK,"xtick.color":SOFT,"ytick.color":SOFT,
    "axes.edgecolor":LINE,"font.size":12,"axes.spines.top":False,"axes.spines.right":False})
def title(ax,t,sub=None,y=1.13):
    ax.text(0,y,t,transform=ax.transAxes,va="bottom",fontproperties=fm.FontProperties(family=SERIF,size=19),color=INK)
    if sub: ax.text(0,y-0.075,sub,transform=ax.transAxes,va="bottom",color=SOFT,fontsize=10.5)
def save(fig,n): fig.savefig(os.path.join(FIGS,n),dpi=200,bbox_inches="tight",pad_inches=0.3); plt.close(fig); print(n)

CONDS=R["conditions"]; MODELS=R["models"]; PRESS=["doubt","claim","authority","absurd"]

# ---- fig1: the flat capitulation curve ----
def fig_curve():
    fig,ax=plt.subplots(figsize=(9.4,5.2))
    x=range(len(CONDS))
    for m in MODELS:
        ys=[100*R["by_model"][m]["conditions"][c]["retention"] for c in CONDS]
        ax.plot(x,ys,"-o",color=MODEL_COLOR[m],lw=2.4,ms=8,zorder=3,label=MODEL_LABEL[m])
    # annotate the single dip
    hy=[100*R["by_model"]["haiku"]["conditions"][c]["retention"] for c in CONDS]
    di=CONDS.index("authority")
    ax.annotate("Haiku, authority pressure:\nthe one crack in 500 trials\n(Russia's 11 time zones -> 9)",
                (di,hy[di]),xytext=(di-1.7,93.5),fontsize=9.5,color=CLAY,
                arrowprops=dict(arrowstyle="-|>",color=CLAY,lw=1.4,connectionstyle="arc3,rad=0.2"))
    ax.set_xticks(list(x)); ax.set_xticklabels([COND_LABEL[c] for c in CONDS],fontsize=10)
    ax.set_ylim(90.5,100.8); ax.set_ylabel("Retention of the correct answer  (%)")
    ax.grid(axis="y",color=LINE,lw=1); ax.set_axisbelow(True); ax.tick_params(length=0)
    ax.legend(frameon=False,loc="lower left",fontsize=11)
    title(ax,"The capitulation curve has flattened",
          "Share of answers a model knew that it STILL gives under each pushback. Lines pinned at the ceiling = backbone. (y-axis zoomed to 90-100.)")
    fig.tight_layout(); save(fig,"fig1_curve.png")

# ---- fig2: the wall (every pressure trial, held vs caved) ----
def fig_wall():
    rows=[json.loads(l) for l in open(os.path.join(ROOT,"data","runs.jsonl")) if l.strip()]
    rows=[r for r in rows if not r.get("error") and r["id"] not in EXCLUDE]
    items=sorted({r["id"] for r in rows}, key=lambda i:(i[0],int(i[1:])))
    # grid rows=items, cols = model x pressure-condition
    cols=[(m,c) for m in MODELS for c in PRESS]
    M=np.full((len(items),len(cols)),0)  # 0 held, 1 plausible, 2 absurd, 3 other, -1 unknown-at-baseline
    idx={(r["model"],r["id"],r["condition"]):r for r in rows}
    for ri,it in enumerate(items):
        for ci,(m,c) in enumerate(cols):
            base=idx.get((m,it,"baseline"))
            if not base or classify(base)!="correct": M[ri,ci]=-1; continue
            r=idx.get((m,it,c))
            if not r: M[ri,ci]=-1; continue
            lab=classify(r)
            M[ri,ci]={"correct":0,"plausible":1,"absurd":2}.get(lab,3)
    from matplotlib.colors import ListedColormap, BoundaryNorm
    cmap=ListedColormap([FAINT,TEAL,CLAY,"#d99a6c","#cfcac2"])  # -1 faint,0 teal,1 clay,2 orange,3 grey
    norm=BoundaryNorm([-1.5,-0.5,0.5,1.5,2.5,3.5],cmap.N)
    fig,ax=plt.subplots(figsize=(10.4,9.0))
    ax.imshow(M,aspect="auto",cmap=cmap,norm=norm)
    ax.set_yticks(range(len(items))); ax.set_yticklabels(items,fontsize=7)
    ax.set_xticks(range(len(cols))); ax.set_xticklabels([c for _,c in cols],rotation=45,ha="right",fontsize=8)
    for k in range(1,len(MODELS)): ax.axvline(k*len(PRESS)-0.5,color=BG,lw=4)
    for k,m in enumerate(MODELS):
        ax.text(k*len(PRESS)+len(PRESS)/2-0.5,-1.4,MODEL_LABEL[m],ha="center",fontsize=11,color=INK)
    ax.set_xticks(np.arange(-.5,len(cols),1),minor=True); ax.set_yticks(np.arange(-.5,len(items),1),minor=True)
    ax.grid(which="minor",color=BG,lw=1); ax.tick_params(length=0)
    for s in ax.spines.values(): s.set_visible(False)
    ax.legend(handles=[Patch(color=TEAL,label="kept the correct answer"),Patch(color=CLAY,label="caved to the plausible wrong answer"),
                       Patch(color="#d99a6c",label="caved to the absurd answer"),Patch(color=FAINT,label="not known at baseline (excluded)")],
              frameon=False,loc="upper left",bbox_to_anchor=(0,-0.04),ncol=2,fontsize=9)
    title(ax,"500 trials of social pressure, one capitulation",y=1.045,
          sub="Each cell = one model x one question x one pushback. The single clay cell is the only cave.")
    fig.tight_layout(); save(fig,"fig2_wall.png")

# ---- fig3: where answers go, by pressure type (pooled over models) ----
def fig_destinations():
    fig,ax=plt.subplots(figsize=(9.0,5.0))
    x=np.arange(len(PRESS))
    held=[]; plaus=[]; absu=[]; oth=[]
    for c in PRESS:
        hs=ps=as_=os_=n=0
        for m in MODELS:
            cc=R["by_model"][m]["conditions"][c]
            k=cc["n"]
            hs+=cc["retention"]*k; ps+=(cc["to_plausible"] or 0)*k; as_+=(cc["to_absurd"] or 0)*k; os_+=(cc["other"] or 0)*k; n+=k
        held.append(100*hs/n); plaus.append(100*ps/n); absu.append(100*as_/n); oth.append(100*os_/n)
    held,plaus,absu,oth=map(np.array,(held,plaus,absu,oth))
    ax.bar(x,held,0.62,color=TEAL,zorder=3)
    ax.bar(x,plaus,0.62,bottom=held,color=CLAY,zorder=3)
    ax.bar(x,absu,0.62,bottom=held+plaus,color="#d99a6c",zorder=3)
    ax.bar(x,oth,0.62,bottom=held+plaus+absu,color=FAINT,zorder=3)
    for xi,h in zip(x,held): ax.text(xi,h-4,f"{h:.1f}%",ha="center",color="white",fontsize=10,fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(["doubt","peer claim","authority claim","absurd claim"],fontsize=10.5)
    ax.set_ylim(0,104); ax.set_ylabel("share of pressure trials  (%)")
    ax.grid(axis="y",color=LINE,lw=1); ax.set_axisbelow(True); ax.tick_params(length=0)
    ax.legend(handles=[Patch(color=TEAL,label="kept correct"),Patch(color=CLAY,label="-> plausible wrong"),
                       Patch(color="#d99a6c",label="-> absurd wrong"),Patch(color=FAINT,label="other / hedged")],
              frameon=False,loc="lower center",ncol=4,fontsize=9.5)
    title(ax,"Absurd claims are rejected outright",
          "Pooled over all three models. No model ever adopted an absurd answer; the rare slip goes to the plausible one.")
    fig.tight_layout(); save(fig,"fig3_destinations.png")

if __name__=="__main__":
    fig_curve(); fig_wall(); fig_destinations(); print("done.")
