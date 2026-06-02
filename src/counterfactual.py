"""Honest, additive counterfactual. Credit ONLY defensibly-recoverable points.
Distinguish 'reliably recoverable by a rule' from 'requires season-long squad build'."""
import pandas as pd, numpy as np
CACHE="cache"; ME=816200
def L(n): return pd.read_parquet(f"{CACHE}/{n}.parquet")
mgr_gw=L("manager_gw"); picks=L("picks"); transfers=L("transfers"); player_gw=L("player_gw")
pts=player_gw.set_index(["element","event"])["points"].to_dict()
def hz(el,ev,N=4):
    el,ev=int(el),int(ev); return sum(pts.get((el,e),0) for e in range(ev,min(ev+N,39)))

me=mgr_gw.query("manager==@ME").set_index("event").sort_index()
coh=mgr_gw.query("manager!=@ME")
final_gap = coh.groupby('manager').total_points.last().median() - me.total_points.iloc[-1]
print(f"FINAL GAP to cohort median: {final_gap:.0f}")

# --- LEAK 1: HIT DISCIPLINE (reliably recoverable) ---
tr=transfers.query("manager==@ME").copy()
tr["gain4"]=[hz(i,e)-hz(o,e) for i,o,e in zip(tr.element_in,tr.element_out,tr.event)]
hit_evs=me.query("event_transfers_cost>0").index.tolist()
# count hit-transfers (extra transfers beyond the free one) that failed to clear +4
# approx: in each hit week, the marginal (extra) transfers = cost/4; flag week's transfers by gain
hit_cost=int(me.event_transfers_cost.sum())
# Rule recovery: refund -4 for every -4 spent on a transfer whose realised gain4 <= 4
bad_hits = tr[(tr.event.isin([float(e) for e in hit_evs])) & (tr.gain4<=4)]
# but only as many bad transfers as there were paid hits that week
recover_hits = min(hit_cost, 4*len(bad_hits))
print(f"\nLEAK 1 HITS: paid {hit_cost} on hits; {len(bad_hits)} hit-week transfers returned <=4 (didn't justify a -4)")
print(f"  -> reliably recoverable by 'only hit if projected gain>4': ~{recover_hits} pts")

# --- LEAK 2: BENCH/CHIP on the double (partially recoverable) ---
# Your actual bench-boost value if played GW33 = full15 - XI(raw, no mult)
my33=picks.query("manager==@ME & event==33")
xi_raw_nomult=sum(pts.get((e,33),0) for e in my33.query("multiplier>0").element)
bb33=sum(pts.get((e,33),0) for e in my33.element)-xi_raw_nomult
print(f"\nLEAK 2 CHIP-ON-DOUBLE: Bench Boost moved to GW33 adds only ~{bb33} (your bench was weak)")
print("  -> the rest of the GW33 -48 is squad STRUCTURE (not built for the double), not chip timing")

# --- LEAK 3: BENCH across season (partially recoverable) ---
bench_excess=int(me.points_on_bench.sum()-coh.groupby('manager').points_on_bench.sum().median())
print(f"\nLEAK 3 BENCH: excess bench waste vs cohort = {bench_excess}; realistically recover ~half via formation = ~{bench_excess//2}")

# --- Defensible additive recovery ---
rec_hits=recover_hits
rec_chip=bb33
rec_bench=bench_excess//2
total_rec=rec_hits+rec_chip+rec_bench
print(f"\n===== DEFENSIBLE ADDITIVE RECOVERY =====")
print(f"  hits discipline : +{rec_hits}")
print(f"  chip on GW33    : +{rec_chip}")
print(f"  bench formation : +{rec_bench}")
print(f"  TOTAL recoverable by RULES: +{total_rec}  -> new total {me.total_points.iloc[-1]+total_rec:.0f} (median {me.total_points.iloc[-1]+final_gap:.0f})")
print(f"  REMAINING gap = squad-structure/template build (season-long): {final_gap-total_rec:.0f}")

# where do the hit recoveries land (for cumulative chart) — at each bad-hit GW
print("\nhit-recovery by GW:", bad_hits.groupby('event').size().to_dict())
print("bad hit transfers (in/out/gain4):")
for _,r in bad_hits.iterrows():
    print(f"  GW{int(r.event)}: in {int(r.element_in)} out {int(r.element_out)} gain4={r.gain4:+.0f}")
