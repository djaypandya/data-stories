"""Verify the 3 load-bearing claims before story framing."""
import pandas as pd, numpy as np
CACHE="/Users/djay/Documents/experiments/data-stories/cache"; ME=816200
def L(n): return pd.read_parquet(f"{CACHE}/{n}.parquet")
players=L("players"); mgr_gw=L("manager_gw"); picks=L("picks")
transfers=L("transfers"); chips=L("chips"); player_gw=L("player_gw"); fixtures=L("fixtures")
name=players.set_index("element")["web_name"].to_dict()
pts=player_gw.set_index(["element","event"])["points"].to_dict()
cohort_n=1000

# ---- A. GW33 collapse: what chip did cohort use, what did I do?
print("===== A. THE GW33 -48 COLLAPSE =====")
gwfix=fixtures.groupby("event")["team"].nunique()
print("fixtures (team-appearances) by event 30-38:", {e:int(gwfix.get(e,0)) for e in range(30,39)})
for ev in [31,33,34,36,37]:
    cc=chips.query("manager!=@ME & event==@ev")["chip"].value_counts()
    mine=chips.query("manager==@ME & event==@ev")["chip"].tolist()
    print(f" GW{ev}: cohort chips used = {dict(cc)} ({cc.sum()} of {cohort_n} mgrs); me={mine or 'none'}")
me33=mgr_gw.query("manager==@ME & event==33")["points"].iloc[0]
coh33=mgr_gw.query("manager!=@ME & event==33")["points"]
print(f" GW33 points: me={me33}, cohort median={coh33.median():.0f}, cohort p90={coh33.quantile(.9):.0f}")

# ---- B. HIT ECONOMICS: were my extra transfers (hits) worth the -4?
print("\n===== B. HIT ECONOMICS =====")
def hz(el,ev,N=4):
    el,ev=int(el),int(ev); return sum(pts.get((el,e),0) for e in range(ev,min(ev+N,39)))
mt=mgr_gw.query("manager==@ME")[["event","event_transfers","event_transfers_cost"]]
hit_evs=mt.query("event_transfers_cost>0")
print(f"GWs where I took a hit: {hit_evs.event.tolist()}")
print(f"Total hit cost: {int(mt.event_transfers_cost.sum())} pts  (= {int(mt.event_transfers_cost.sum()/4)} extra transfers @ -4)")
# gross gain of my transfers in hit weeks (in-out over next 4) vs hits paid
tr=transfers.query("manager==@ME").copy()
tr["gain4"]=[hz(i,e)-hz(o,e) for i,o,e in zip(tr.element_in,tr.element_out,tr.event)]
hit_weeks=set(hit_evs.event.astype(int))
trh=tr[tr.event.astype(int).isin(hit_weeks)]
print(f"In hit-weeks: {len(trh)} transfers, gross gain(next4) sum={trh.gain4.sum():+.0f}, "
      f"hits paid={int(mt.event_transfers_cost.sum())}, NET={trh.gain4.sum()-mt.event_transfers_cost.sum():+.0f}")
# counterfactual: cap at 1 free transfer/week, never hit
print(f"My mean gain per transfer (next4): {tr.gain4.mean():+.2f}  -> a -4 hit needs >4 to profit")
print(f"Share of my transfers that returned >4 over next4 (would justify a hit): {100*(tr.gain4>4).mean():.0f}%")

# ---- C. Were template misses KNOWABLE at the time? (point-in-time form before I was off them)
print("\n===== C. TEMPLATE MISSES — knowable in advance? =====")
pg=player_gw.copy().sort_values(["element","event"])
pg["form3"]=pg.groupby("element")["points"].transform(lambda s: s.rolling(3,min_periods=1).mean().shift(1))
form3=pg.set_index(["element","event"])["form3"].to_dict()
own=(picks.query("manager!=@ME & multiplier>0").groupby(["event","element"]).size()
     .rename("n").reset_index()); own["eo"]=own.n/cohort_n
myset=set(map(tuple,picks.query("manager==@ME")[["event","element"]].values))
for nm,el in [("Haaland",None),("Semenyo",None),("João Pedro",None)]:
    el=[k for k,v in name.items() if v==nm]
    if not el: continue
    el=el[0]
    sub=own[(own.element==el)&(own.eo>0.4)]
    miss=[ev for ev in sub.event if (ev,el) not in myset]
    if miss:
        f=np.nanmean([form3.get((el,ev),np.nan) for ev in miss])
        eo=sub[sub.event.isin(miss)].eo.mean()
        scored=sum(pts.get((el,ev),0) for ev in miss)
        print(f" {nm}: I missed {len(miss)} GWs where cohort EO>40% (avg EO {eo*100:.0f}%), "
              f"his avg prior-3-GW form going in = {f:.1f}, he scored {scored} in those GWs")

# ---- summary attribution of the 111-pt gap
print("\n===== D. GAP ATTRIBUTION (rough, additive caveat) =====")
coh=mgr_gw.query("manager!=@ME")
print(f"Final gap to cohort median: {coh.groupby('manager').total_points.last().median()-2250:.0f} pts")
print(f"  excess hits vs cohort: -{int(mt.event_transfers_cost.sum()-coh.groupby('manager').event_transfers_cost.sum().median())} pts")
print(f"  excess bench waste vs cohort: -{int(mgr_gw.query('manager==@ME').points_on_bench.sum()-coh.groupby('manager').points_on_bench.sum().median())} pts")
