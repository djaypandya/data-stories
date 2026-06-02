"""Exploratory analysis — hunt for the few findings worth a story. Messy by design."""
import pandas as pd, numpy as np
CACHE = "/Users/djay/Documents/experiments/data-stories/cache"
ME = 816200
def L(n): return pd.read_parquet(f"{CACHE}/{n}.parquet")

players   = L("players")
mgr_gw    = L("manager_gw")
picks     = L("picks")
transfers = L("transfers")
chips     = L("chips")
player_gw = L("player_gw")
fixtures  = L("fixtures")

name = players.set_index("element")["web_name"].to_dict()
pos  = players.set_index("element")["position"].to_dict()
pts  = player_gw.set_index(["element","event"])["points"].to_dict()  # actual pts by player-GW

cohort = sorted(mgr_gw.query("manager != @ME").manager.unique())
print(f"cohort n={len(cohort)} | me={ME}")

# ---------------------------------------------------------------- 1. TRAJECTORY
print("\n===== 1. TRAJECTORY: where did the gap open? =====")
me_gw = mgr_gw.query("manager==@ME").set_index("event").sort_index()
coh = mgr_gw.query("manager!=@ME")
coh_pts = coh.groupby("event")["points"].median()
print("Final: me total =", int(me_gw['total_points'].iloc[-1]),
      "| cohort median total =", int(coh.groupby('manager')['total_points'].last().median()))
gap = (coh_pts - me_gw["points"]).rename("cohort_median_minus_me")
print("Per-GW points: cohort_median - me  (negative = I beat median)")
print("  worst 6 GWs for me:")
print(gap.sort_values(ascending=False).head(6).to_string())
print(f"  total season gap to cohort median: {gap.sum():.0f} pts over 38 GWs")

# split gap into thirds
for lo,hi,lab in [(1,13,"GW1-13"),(14,26,"GW14-26"),(27,38,"GW27-38")]:
    print(f"  {lab}: cumulative gap = {gap.loc[lo:hi].sum():.0f}")

# ---------------------------------------------------------------- 2. CAPTAINCY
print("\n===== 2. CAPTAINCY =====")
cap = picks.query("is_captain")[["manager","event","element","multiplier"]].copy()
cap["cap_raw"] = cap.apply(lambda r: pts.get((r.element, r.event), 0), axis=1)
cap["cap_pts"] = cap["cap_raw"] * cap["multiplier"]   # incl triple-captain weeks

me_cap = cap.query("manager==@ME").set_index("event")
coh_cap = cap.query("manager!=@ME")
print("My total captaincy points (with multiplier):", int(me_cap["cap_pts"].sum()))
print("Cohort median total captaincy points:",
      int(coh_cap.groupby("manager")["cap_pts"].sum().median()))

# Optimal-captain-among-my-own-squad: best scorer I owned each GW (×2)
mysquad = picks.query("manager==@ME")[["event","element"]]
mysquad["raw"] = mysquad.apply(lambda r: pts.get((r.element,r.event),0), axis=1)
best_owned = mysquad.groupby("event")["raw"].max()*2
print("\nPerfect captaincy from MY OWN squad (x2) total:", int(best_owned.sum()),
      "=> captaincy points left on table vs my own best:",
      int(best_owned.sum() - me_cap['cap_pts'].sum()))

# What did cohort captain most each GW (modal) and did it beat mine?
coh_modal = (coh_cap.groupby(["event","element"]).size()
             .reset_index(name="n").sort_values("n", ascending=False)
             .drop_duplicates("event").set_index("event"))
coh_modal["raw"] = [pts.get((el,ev),0) for ev,el in zip(coh_modal.index, coh_modal.element)]
rows=[]
for ev in range(1,39):
    mc = me_cap["element"].get(ev); mcr = me_cap["cap_raw"].get(ev,0)
    cc = coh_modal["element"].get(ev); ccr = coh_modal["raw"].get(ev,0)
    rows.append((ev, name.get(mc,"?"), mcr, name.get(cc,"?"), ccr, ccr-mcr))
capcmp = pd.DataFrame(rows, columns=["ev","my_cap","my_raw","crowd_cap","crowd_raw","crowd_minus_me"])
print("\nCrowd-captain (most-picked in cohort) raw pts minus my captain raw pts:")
print("  GWs where following the crowd would have gained me the most:")
print(capcmp.sort_values("crowd_minus_me",ascending=False).head(8).to_string(index=False))
print(f"  season total if I'd captained the crowd pick (raw, x2): "
      f"{capcmp.crowd_raw.sum()*2:.0f} vs mine {capcmp.my_raw.sum()*2:.0f} "
      f"=> diff {(capcmp.crowd_raw.sum()-capcmp.my_raw.sum())*2:.0f}")

# ---------------------------------------------------------------- 3. TRANSFERS
print("\n===== 3. TRANSFERS =====")
print("My hits (points spent on extra transfers):",
      int(me_gw["event_transfers_cost"].sum()),
      "| cohort median hits:",
      int(coh.groupby("manager")["event_transfers_cost"].sum().median()))
print("My total transfers:", int(me_gw["event_transfers"].sum()),
      "| cohort median:", int(coh.groupby("manager")["event_transfers"].sum().median()))

# Transfer success: did element_in outscore element_out over NEXT N gws after the move?
def horizon_pts(el, ev, N):
    el, ev = int(el), int(ev)
    return sum(pts.get((el, e), 0) for e in range(ev, min(ev+N,39)))
def transfer_quality(tr, N=4):
    g = tr.copy()
    g["in_next"]  = g.apply(lambda r: horizon_pts(r.element_in,  r.event, N), axis=1)
    g["out_next"] = g.apply(lambda r: horizon_pts(r.element_out, r.event, N), axis=1)
    g["gain"] = g["in_next"] - g["out_next"]
    return g
me_tr = transfer_quality(transfers.query("manager==@ME"))
coh_tr = transfer_quality(transfers.query("manager!=@ME"))
print(f"\nTransfer net gain over next 4 GWs (in - out):")
print(f"  me: mean {me_tr.gain.mean():+.2f}/transfer, hit-rate(>0) {100*(me_tr.gain>0).mean():.0f}%, total {me_tr.gain.sum():+.0f}")
print(f"  cohort: mean {coh_tr.gain.mean():+.2f}/transfer, hit-rate {100*(coh_tr.gain>0).mean():.0f}%")

# ---------------------------------------------------------------- 4. SQUAD STRUCTURE
print("\n===== 4. SQUAD STRUCTURE =====")
# Effective ownership in cohort per player-GW (starting XI only: multiplier>0)
own = (picks.query("manager!=@ME & multiplier>0")
       .groupby(["event","element"]).size().rename("n_owners").reset_index())
own["eo"] = own["n_owners"]/len(cohort)
own_map = own.set_index(["event","element"])["eo"].to_dict()
my_start = picks.query("manager==@ME & multiplier>0")[["event","element"]].copy()
my_start["eo"] = my_start.apply(lambda r: own_map.get((r.event,r.element),0), axis=1)
print("Avg cohort-ownership of my starting XI players (template-ness):",
      f"{my_start.eo.mean()*100:.0f}%")
# how many of my picks were near-template (>50% owned) that I MISSED owning
templ = own.query("eo>0.5")
my_set = set(map(tuple, picks.query("manager==@ME")[["event","element"]].values))
templ["i_owned"] = templ.apply(lambda r: (r.event,r.element) in my_set, axis=1)
missed = templ.query("~i_owned")
missed["their_pts"] = missed.apply(lambda r: pts.get((r.element,r.event),0), axis=1)
print(f"High-ownership (>50% cohort) player-GWs I did NOT own: {len(missed)}; "
      f"their avg pts that GW: {missed.their_pts.mean():.2f}")
top_missed = (missed.groupby("element").agg(gws=("event","count"),
              pts=("their_pts","sum")).sort_values("pts",ascending=False).head(8))
top_missed.index = [name.get(i,"?") for i in top_missed.index]
print("Template players I most missed (sum pts during the GWs I didn't own them):")
print(top_missed.to_string())

# Bench waste
print("\nMy points left on bench (season):", int(me_gw["points_on_bench"].sum()),
      "| cohort median bench waste:",
      int(coh.groupby("manager")["points_on_bench"].sum().median()))

# ---------------------------------------------------------------- 5. CHIPS
print("\n===== 5. CHIPS timing =====")
for chip in ["bboost","3xc","freehit","wildcard"]:
    mine = chips.query("manager==@ME & chip==@chip")["event"].tolist()
    cohort_ev = chips.query("manager!=@ME & chip==@chip")["event"]
    print(f"  {chip:9s}: me@{mine} | cohort median GW {cohort_ev.median():.0f} "
          f"(IQR {cohort_ev.quantile(.25):.0f}-{cohort_ev.quantile(.75):.0f})")
