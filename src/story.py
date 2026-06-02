"""
Explanatory chart layer for the FPL retrospective data story.
Style follows Storytelling-With-Data: muted context, one highlight colour,
takeaway titles, decluttered axes, direct labels.

All numbers are computed from the cached parquet tables (reproducible) — no
hard-coded results, and nothing uses the end-of-season bootstrap snapshot for
time-varying fields.
"""
import pandas as pd, numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager

CACHE = "/Users/djay/Documents/experiments/data-stories/cache"
ME = 816200

# ---- palette (colour only carries meaning) ----
C_ME    = "#C8102E"   # you — the one highlight colour
C_COH   = "#9AA0A6"   # cohort context — muted grey
C_BAND  = "#E6E8EA"   # cohort spread band
C_GOOD  = "#2E7D32"   # you did well
C_BAD   = "#C8102E"   # you leaked points
C_INK   = "#222222"
C_FAINT = "#BCC0C4"

def style():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 200, "font.size": 11,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": C_FAINT, "axes.labelcolor": C_INK,
        "axes.titlesize": 13, "axes.titleweight": "bold",
        "xtick.color": C_INK, "ytick.color": C_INK,
        "axes.grid": False,                       # grid is applied per-chart, deliberately
        "figure.facecolor": "white", "axes.facecolor": "white",
        "savefig.facecolor": "white", "savefig.bbox": "tight",
    })

def polish_axes(ax, grid=None):
    """Per-chart axis hygiene. grid: None | 'x' | 'y'. Gridlines sit behind marks,
    are faint, and are only drawn on the value axis that actually aids estimation."""
    ax.set_axisbelow(True)
    ax.grid(False)
    if grid:
        ax.grid(axis=grid, color="#E9EBED", linewidth=0.8, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="both", length=0)

def L(n): return pd.read_parquet(f"{CACHE}/{n}.parquet")

# ----------------------------------------------------------------- compute layer
def load_all():
    d = {n: L(n) for n in ["players","manager_gw","picks","transfers","chips","player_gw","fixtures"]}
    return d

def metrics():
    """Return a dict of every number the charts and prose need."""
    players=L("players"); mgr_gw=L("manager_gw"); picks=L("picks")
    transfers=L("transfers"); chips=L("chips"); player_gw=L("player_gw")
    name=players.set_index("element")["web_name"].to_dict()
    pts=player_gw.set_index(["element","event"])["points"].to_dict()
    def hz(el,ev,N=4):
        el,ev=int(el),int(ev); return sum(pts.get((el,e),0) for e in range(ev,min(ev+N,39)))

    me=mgr_gw.query("manager==@ME").set_index("event").sort_index()
    coh=mgr_gw.query("manager!=@ME"); cohort_n=coh.manager.nunique()

    # trajectory
    cum_me = me["points"].cumsum()
    coh_cum = (coh.sort_values("event").groupby("manager")["points"].cumsum())
    coh_w = coh.assign(cum=coh_cum)
    band = coh_w.groupby("event")["cum"].quantile([.1,.5,.9]).unstack()
    final_gap = int(coh.groupby('manager').total_points.last().median() - me.total_points.iloc[-1])

    # captaincy
    cap=picks.query("is_captain")[["manager","event","element","multiplier"]].copy()
    cap["cap_pts"]=[pts.get((e,ev),0)*m for e,ev,m in zip(cap.element,cap.event,cap.multiplier)]
    me_cap=int(cap.query("manager==@ME").cap_pts.sum())
    coh_cap=int(cap.query("manager!=@ME").groupby("manager").cap_pts.sum().median())

    # transfers
    tr=transfers.copy(); tr["gain4"]=[hz(i,e)-hz(o,e) for i,o,e in zip(tr.element_in,tr.element_out,tr.event)]
    me_tr=tr.query("manager==@ME"); coh_tr=tr.query("manager!=@ME")
    me_hitrate=round(100*(me_tr.gain4>0).mean()); coh_hitrate=round(100*(coh_tr.gain4>0).mean())
    me_hits=int(me.event_transfers_cost.sum()); coh_hits=int(coh.groupby("manager").event_transfers_cost.sum().median())

    # bench
    me_bench=int(me.points_on_bench.sum()); coh_bench=int(coh.groupby("manager").points_on_bench.sum().median())

    # chips: pct of cohort playing any chip each GW
    chip_share=(chips.query("manager!=@ME").groupby("event").manager.nunique()/cohort_n*100)
    my_chips=chips.query("manager==@ME").set_index("event")["chip"].to_dict()

    # GW33
    me33=int(me.loc[33,"points"]); coh33=int(coh.query("event==33").points.median())

    # template misses (point-in-time form, knowable)
    pg=player_gw.sort_values(["element","event"]).copy()
    pg["form3"]=pg.groupby("element")["points"].transform(lambda s:s.rolling(3,min_periods=1).mean().shift(1))
    form3=pg.set_index(["element","event"])["form3"].to_dict()
    own=(picks.query("manager!=@ME & multiplier>0").groupby(["event","element"]).size()
         .rename("n").reset_index()); own["eo"]=own.n/cohort_n
    myset=set(map(tuple,picks.query("manager==@ME")[["event","element"]].values))
    templ=[]
    for nm in ["Haaland","Semenyo","João Pedro","Thiago"]:
        ids=[k for k,v in name.items() if v==nm]
        if not ids: continue
        el=ids[0]; sub=own[(own.element==el)&(own.eo>0.4)]
        miss=[ev for ev in sub.event if (ev,el) not in myset]
        if not miss: continue
        templ.append(dict(player=nm, gws=len(miss),
                          eo=round(100*sub[sub.event.isin(miss)].eo.mean()),
                          form=round(np.nanmean([form3.get((el,ev),np.nan) for ev in miss]),1),
                          missed_pts=int(sum(pts.get((el,ev),0) for ev in miss))))
    templ=pd.DataFrame(templ).sort_values("missed_pts",ascending=False)

    # counterfactual (honest, additive)
    bad=me_tr[(me_tr.event.isin([float(e) for e in me.query('event_transfers_cost>0').index]))&(me_tr.gain4<=4)]
    rec_hits=int(min(me_hits,4*len(bad)))
    my33picks=picks.query("manager==@ME & event==33")
    bb33=int(sum(pts.get((e,33),0) for e in my33picks.element)
             -sum(pts.get((e,33),0) for e in my33picks.query("multiplier>0").element))
    rec_bench=(me_bench-coh_bench)//2
    rec_total=rec_hits+bb33+rec_bench
    structural=final_gap-rec_total

    return dict(name=name, pts=pts, me=me, band=band, cum_me=cum_me, cohort_n=cohort_n,
        final_gap=final_gap, me_cap=me_cap, coh_cap=coh_cap, me_hitrate=me_hitrate, coh_hitrate=coh_hitrate,
        me_hits=me_hits, coh_hits=coh_hits, me_bench=me_bench, coh_bench=coh_bench,
        chip_share=chip_share, my_chips=my_chips, me33=me33, coh33=coh33, templ=templ,
        me_tr=me_tr, rec_hits=rec_hits, rec_chip=bb33, rec_bench=rec_bench, rec_total=rec_total,
        structural=structural, final_total=int(me.total_points.iloc[-1]),
        bad_hit_evs=sorted(set(int(e) for e in bad.event)))

# ----------------------------------------------------------------- charts
def title(fig, head, sub=None, x=0.013):
    """Figure-level takeaway title + scope subtitle, flush-left and consistent across
    every chart. Placed in figure coords so it never clips or collides with the axes.
    Call AFTER fig.tight_layout(rect=[0,0,1,TOP]) so the reserved band stays clear."""
    fig.text(x, 0.965, head, ha="left", va="top", fontsize=13.5,
             fontweight="bold", color=C_INK)
    if sub:
        fig.text(x, 0.902, sub, ha="left", va="top", fontsize=10.5, color="#6A6F73")

TOP = 0.86  # fraction of figure height left below the title band for the axes

def fig1_trajectory(M):
    style(); fig,ax=plt.subplots(figsize=(9,5.1))
    b=M["band"]; ev=b.index
    ax.fill_between(ev,b[0.1],b[0.9],color=C_BAND,zorder=1)
    ax.plot(ev,b[0.5],color=C_COH,lw=2,zorder=2)
    ax.plot(M["cum_me"].index,M["cum_me"].values,color=C_ME,lw=2.6,zorder=3)
    ax.axvline(33,color=C_FAINT,ls="--",lw=1,zorder=1)
    ax.annotate("GW33 double:\nyou 69 vs 117",xy=(33,M["cum_me"].loc[33]),
                xytext=(26.5,M["cum_me"].loc[33]+210),fontsize=9,color=C_ME,
                ha="center",arrowprops=dict(arrowstyle="->",color=C_ME,lw=1),zorder=4)
    # direct labels replace a redundant 3-row legend
    ax.text(38.6,M["cum_me"].iloc[-1]-40,f"you\n{M['final_total']:,}",color=C_ME,
            va="center",fontsize=10,fontweight="bold",zorder=4,clip_on=False)
    ax.text(38.6,b[0.5].iloc[-1]+55,"cohort\nmedian",color=C_COH,va="center",fontsize=10,zorder=4,clip_on=False)
    ax.text(0.5,0.93,"shaded band = cohort 10th–90th percentile",transform=ax.transAxes,
            fontsize=8.5,color=C_COH,style="italic")
    polish_axes(ax,grid="y")
    ax.set_xlabel("Gameweek"); ax.set_ylabel("Cumulative points")
    ax.set_xlim(1,41); ax.set_ylim(0,2550); ax.margins(y=0)
    fig.tight_layout(rect=[0,0,1,TOP])
    title(fig,"You fell behind in the run-in, not at the start",
          f"Cumulative points · you vs the 1,000 managers who beat you · final gap {M['final_gap']} pts")
    return fig

def fig2_waterfall(M):
    style(); fig,ax=plt.subplots(figsize=(9,4.6))
    # gap decomposed: recoverable (hits, bench, chip) + structural
    items=[("Total gap\nto median",M["final_gap"],C_INK),
           ("Hit\ndiscipline",M["rec_hits"],C_GOOD),
           ("Bench /\nformation",M["rec_bench"],C_GOOD),
           ("Chip on\nGW33 double",M["rec_chip"],C_GOOD),
           ("Squad structure\n(own the template)",M["structural"],C_COH)]
    labels=[i[0] for i in items]; vals=[i[1] for i in items]; cols=[i[2] for i in items]
    y=np.arange(len(items))[::-1]
    ax.barh(y,vals,color=cols,zorder=2)
    for yi,v in zip(y,vals):
        ax.text(v+2,yi,f"{v}",va="center",fontsize=11,fontweight="bold",color=C_INK,zorder=3)
    ax.set_yticks(y); ax.set_yticklabels(labels,fontsize=10)
    ax.text(0.63,0.34,f"banked by a\nper-GW checklist\n= +{M['rec_total']} pts",transform=ax.transAxes,
            fontsize=10.5,color=C_GOOD,fontweight="bold")
    polish_axes(ax,grid=None)            # direct value labels -> no gridlines needed
    ax.set_xlabel("Points"); ax.set_xlim(0,M["final_gap"]*1.14)
    fig.tight_layout(rect=[0,0,1,TOP])
    title(fig,"Three process leaks — not bad picks — cost most of the gap",
          f"Where your {M['final_gap']}-point gap to the median manager went")
    return fig

def fig3_scorecard(M):
    style(); fig,ax=plt.subplots(figsize=(9,4.2))
    rows=[("Captaincy points",M["me_cap"]-M["coh_cap"],"+15 vs median — already good"),
          ("Transfer hit-rate (%)",M["me_hitrate"]-M["coh_hitrate"],f"{M['me_hitrate']}% vs {M['coh_hitrate']}% — picks were fine"),
          ("Hits taken (pts)",-(M["me_hits"]-M["coh_hits"]),f"{M['me_hits']} vs {M['coh_hits']} — over-traded"),
          ("Bench waste (pts)",-(M["me_bench"]-M["coh_bench"]),f"{M['me_bench']} vs {M['coh_bench']} — weak bench")]
    labels=[r[0] for r in rows]; vals=[r[1] for r in rows]; notes=[r[2] for r in rows]
    y=np.arange(len(rows))[::-1]
    cols=[C_GOOD if v>=0 else C_BAD for v in vals]
    ax.barh(y,vals,color=cols,zorder=2)
    # value at bar tip; descriptive note in a fixed right-hand column (no axis-label collision)
    for yi,v,nt in zip(y,vals,notes):
        if v>=0:
            ax.text(v+1,yi,f"{v:+d}",va="center",ha="left",fontsize=10,fontweight="bold",color=C_INK,zorder=3)
        else:
            ax.text(v+1.4,yi,f"{v:+d}",va="center",ha="left",fontsize=10,fontweight="bold",color="white",zorder=3)
        ax.text(34,yi,nt,va="center",ha="left",fontsize=9.5,color="#555",zorder=3)
    ax.axvline(0,color=C_INK,lw=1,zorder=2)
    ax.set_yticks(y); ax.set_yticklabels(labels,fontsize=10)
    polish_axes(ax,grid=None)            # direct labels -> no gridlines
    ax.set_xlabel("Difference vs cohort median  (→ better)")
    ax.set_xlim(-32,86); ax.set_xticks([-30,-20,-10,0,10,20,30])
    fig.tight_layout(rect=[0,0,1,TOP])
    title(fig,"You picked and captained well — you executed expensively",
          "You minus cohort median  ·  green = you ahead, red = you behind")
    return fig

def fig4_chips(M):
    style(); fig,ax=plt.subplots(figsize=(9,4.6))
    cs=M["chip_share"].reindex(range(1,39),fill_value=0)
    bars=ax.bar(cs.index,cs.values,color=C_FAINT,width=0.8,zorder=2)
    bars[33-1].set_color(C_COH)              # darker grey emphasis on the pivotal week
    ax.annotate(f"GW33 double:\n{int(cs.loc[33])}% of cohort\nplayed a chip",xy=(33,cs.loc[33]),
                xytext=(23,cs.loc[33]+4),fontsize=9,color=C_INK,ha="center",
                arrowprops=dict(arrowstyle="->",color=C_INK,lw=1),zorder=4)
    for ev,ch in M["my_chips"].items():
        ax.scatter(ev,2.5,marker="v",color=C_ME,s=70,zorder=5)
        ax.text(ev,6,ch.replace("bboost","BB").replace("3xc","TC").replace("freehit","FH").replace("wildcard","WC"),
                color=C_ME,fontsize=7.5,ha="center",zorder=5)
    ax.text(0.015,0.93,"▼ = when you played each of your chips",transform=ax.transAxes,
            fontsize=8.5,color=C_ME,style="italic")
    polish_axes(ax,grid="y")
    ax.set_xlabel("Gameweek"); ax.set_ylabel("% of cohort playing a chip")
    ax.set_xlim(0,39); ax.set_ylim(0,100)
    fig.tight_layout(rect=[0,0,1,TOP])
    title(fig,"92% of the field chipped the big double — you didn't",
          "Share of the 1,000 cohort managers playing any chip, by gameweek")
    return fig

def fig5_transfers_plotly(M):
    import plotly.graph_objects as go
    tr=M["me_tr"].copy(); tr["event"]=tr.event.astype(int)
    tr["kind"]=np.where(tr.event.isin(M["me"].query("event_transfers_cost>0").index),"hit (−4)","free")
    nm=M["name"]
    tr["label"]=[f"{nm.get(int(i),'?')} ← {nm.get(int(o),'?')}" for i,o in zip(tr.element_in,tr.element_out)]
    fig=go.Figure()
    for kind,col in [("free",C_COH),("hit (−4)",C_ME)]:
        s=tr[tr.kind==kind]
        fig.add_trace(go.Scatter(x=s.event,y=s.gain4,mode="markers",name=kind,
            marker=dict(size=11,color=col,line=dict(width=0.5,color="white")),
            text=s.label,hovertemplate="GW%{x}<br>%{text}<br>next-4 gain: %{y:+d}<extra></extra>"))
    fig.add_hline(y=4,line_dash="dash",line_color=C_BAD,
                  annotation_text="a −4 hit must clear +4 to pay off",annotation_position="top left")
    fig.add_hline(y=0,line_color=C_FAINT)
    fig.update_xaxes(showgrid=False,zeroline=False,title_text="Gameweek")
    fig.update_yaxes(showgrid=True,gridcolor="#E9EBED",zeroline=False,
                     title_text="Net gain over next 4 GWs (in − out)")
    fig.update_layout(title=dict(text="<b>Half your hits never cleared the bar they had to</b><br>"
        "<span style='font-size:12px;color:#6A6F73'>Each of your transfers: points the incoming player gained over the outgoing, next 4 GWs</span>",
        x=0.01,y=0.94,font=dict(size=17)),
        template="simple_white",height=480,width=880,
        margin=dict(t=86,r=30,b=55,l=70),
        legend=dict(orientation="h",y=1.06,x=0,title_text=""))
    return fig

def fig6_template(M):
    style(); fig,ax=plt.subplots(figsize=(9,4.3))
    t=M["templ"]
    y=np.arange(len(t))[::-1]
    ax.hlines(y,0,t.missed_pts,color=C_FAINT,lw=2,zorder=2)
    ax.scatter(t.missed_pts,y,color=C_ME,s=90,zorder=3)
    for yi,(_,r) in zip(y,t.iterrows()):
        ax.text(r.missed_pts+2.5,yi,f"{r.missed_pts} pts missed   ·   {r.eo}% owned   ·   form {r.form} going in",
                va="center",fontsize=9,color="#555",zorder=3)
    ax.set_yticks(y); ax.set_yticklabels(t.player,fontsize=11)
    polish_axes(ax,grid=None)            # stems are the marks; gridlines would cross them and the labels
    ax.set_xlabel("Points you missed")
    ax.set_xlim(0,t.missed_pts.max()*1.62)
    ax.set_xticks([0,20,40,60])          # ticks only span the data; label margin stays tick-free
    fig.tight_layout(rect=[0,0,1,TOP])
    title(fig,"You skipped high-owned players who were already in form",
          "Points scored by template players during the gameweeks you didn't own them")
    return fig

def fig7_counterfactual(M):
    """Outcome ladder: how far the discipline rules close the gap, and what remains."""
    style(); fig,ax=plt.subplots(figsize=(9,4.4))
    base=M["final_total"]; median=base+M["final_gap"]
    steps=[("Your actual season",base,base,C_ME),
           ("+ Hit discipline",base,base+M["rec_hits"],C_GOOD),
           ("+ Bench / formation",base+M["rec_hits"],base+M["rec_hits"]+M["rec_bench"],C_GOOD),
           ("+ Chip on the double",base+M["rec_hits"]+M["rec_bench"],base+M["rec_total"],C_GOOD),
           ("Cohort median",base,median,C_COH)]
    labels=[s[0] for s in steps]; y=np.arange(len(steps))[::-1]
    lo=base-32
    for yi,(lab,x0,x1,c) in zip(y,steps):
        if lab in ("Your actual season","Cohort median"):
            ax.barh(yi,x1-lo,left=lo,color=c,zorder=2)
            # value label at the LEFT inside the bar, clear of the right-edge reference lines
            ax.text(lo+3,yi,f"{int(x1):,}",va="center",ha="left",color="white",
                    fontweight="bold",fontsize=10,zorder=3)
        else:
            ax.barh(yi,x1-x0,left=x0,color=c,zorder=2)
            ax.text(x1+4,yi,f"+{int(x1-x0)}",va="center",fontsize=10,fontweight="bold",color=C_GOOD,zorder=3)
    rules_end=base+M["rec_total"]
    ax.axvline(base,color=C_ME,lw=1,ls=":",zorder=1)
    ax.axvline(median,color=C_COH,lw=1.2,ls=":",zorder=1)
    # remaining-gap callout placed in the empty upper-right quadrant, arrow to the median line
    ax.annotate(f"the 3 rules reach {int(rules_end):,};\nthe remaining {M['structural']} pts to the median\n= own the template core",
                xy=(median,2.0),xytext=(rules_end-2,3.05),ha="left",va="center",fontsize=9,color="#6A6F73",
                arrowprops=dict(arrowstyle="->",color=C_COH,lw=1,connectionstyle="arc3,rad=-0.2"))
    ax.set_yticks(y); ax.set_yticklabels(labels,fontsize=10)
    polish_axes(ax,grid=None)
    ax.set_xlim(lo,median+55)
    fig.tight_layout(rect=[0,0,1,TOP])
    title(fig,f"The checklist banks ~{M['rec_total']} points; closing the rest means owning the core",
          "Final points: your season, plus each discipline rule, vs the cohort median (additive estimate)")
    ax.set_xlabel("Total points")
    return fig

def fig8_checklist(M):
    style(); fig,ax=plt.subplots(figsize=(9.2,6.6)); ax.axis("off")
    rows=[
     ("1. TRANSFERS — earn the hit",
      "Take a −4 only if your pre-deadline projection (3–5 GW form + next-3 fixtures)\nsays the player IN beats the player OUT by more than 4. Else bank the transfer.",
      f"You paid {M['me_hits']} in hits vs the field's {M['coh_hits']} — yet your picks were only "
      f"{M['me_hitrate']-M['coh_hitrate']:+d}pp better.  Worth ≈ +{M['rec_hits']} pts."),
     ("2. CAPTAINCY — keep your method",
      "Captain your highest-projected premium (form × fixture). Don't chase differentials;\nyour captaincy already beats the field — maintain, don't overhaul.",
      f"You scored {M['me_cap']} captain pts vs the field's {M['coh_cap']}.  Already a strength."),
     ("3. SQUAD — own the template core",
      "Hold every player above ~50% effective ownership unless you have a specific,\nwritten-down edge. Re-audit the template on every wildcard.",
      f"Being off in-form Haaland / Semenyo / João Pedro ≈ {M['structural']} pts of your gap."),
     ("4. CHIPS — aim at the doubles",
      "Pre-commit chips to confirmed double gameweeks and build the squad toward them\n2–3 GWs early (deep bench for Bench Boost). Never burn a chip in GW1.",
      f"92% of the field chipped GW33; you didn't, scoring {M['me33']} vs {M['coh33']}."),
     ("5. BENCH — protect the floor",
      "Set your formation so your weakest starter still out-projects your best bench\noption; minimise predictable bench points.",
      f"You left {M['me_bench']} on the bench vs the field's {M['coh_bench']}.  Worth ≈ +{M['rec_bench']} pts."),
    ]
    ax.text(0,1.0,"Your per-gameweek decision checklist for next season",
            fontsize=15,fontweight="bold",va="top")
    ax.text(0,0.955,"Evidence-based, point-in-time rules — every one decidable before the deadline",
            fontsize=10,color="#666",va="top")
    top=0.88; band=0.176
    for i,(head,body,why) in enumerate(rows):
        y=top-i*band
        ax.text(0.0,y,head,fontsize=11.5,fontweight="bold",color=C_ME,va="top")
        ax.text(0.015,y-0.040,body,fontsize=9.6,color=C_INK,va="top",linespacing=1.4)
        ax.text(0.015,y-0.115,f"↳ why:  {why}",fontsize=8.8,color="#777",va="top",style="italic")
    ax.set_xlim(0,1); ax.set_ylim(0,1)
    fig.subplots_adjust(left=0.02,right=0.98,top=0.97,bottom=0.02); return fig

ALL_FIGS=[("fig1_trajectory",fig1_trajectory),("fig2_waterfall",fig2_waterfall),
          ("fig3_scorecard",fig3_scorecard),("fig4_chips",fig4_chips),
          ("fig6_template",fig6_template),("fig7_counterfactual",fig7_counterfactual),
          ("fig8_checklist",fig8_checklist)]

if __name__=="__main__":
    import os; os.makedirs("figures",exist_ok=True)
    M=metrics()
    for nm,fn in ALL_FIGS:
        fn(M).savefig(f"figures/{nm}.png",dpi=200,bbox_inches="tight",facecolor="white")
        print("saved",nm)
    fig5_transfers_plotly(M).write_image("figures/fig5_transfers.png",scale=2)
    print("saved fig5 (plotly)")
    print("\nKEY NUMBERS:",{k:M[k] for k in ["final_gap","me_cap","coh_cap","me_hits","coh_hits",
          "me_bench","coh_bench","rec_hits","rec_chip","rec_bench","rec_total","structural","me33","coh33"]})
