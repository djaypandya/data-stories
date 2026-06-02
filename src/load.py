"""
FPL retrospective — data loader.

Turns the ~41k raw JSON files into a handful of tidy, cached parquet tables.
Everything point-in-time is reconstructable from these tables WITHOUT using the
end-of-season bootstrap snapshot for time-varying fields (form / ownership /
momentum), per the honest-backtest bar.

Tables produced (in cache/):
  players.parquet      element -> web_name, team, position, end-of-season cost  (static id map only)
  manager_gw.parquet   manager x event: rank/points/value/transfers/bench  (1001 x 38)
  picks.parquet        manager x event x element: position, multiplier, captain flags
  transfers.parquet    every transfer (manager, event, in/out, costs)
  chips.parquet        every chip played (manager, event, name)
  player_gw.parquet    element x event: actual points & minutes (the TRUTH source)
  fixtures.parquet     team x event: opponent, difficulty, home/away (one row per team-fixture)
"""
import json, glob, os
import pandas as pd

RAW = "/Users/djay/Documents/fpl-retrospective-codex-starter/data/raw"
CACHE = "/Users/djay/Documents/experiments/data-stories/cache"
ME = 816200
os.makedirs(CACHE, exist_ok=True)


def _load(p):
    with open(p) as f:
        return json.load(f)


def build_players():
    b = _load(f"{RAW}/bootstrap_static_smoke.json")
    pos = {1: "GKP", 2: "DEF", 3: "MID", 4: "FWD"}
    teams = {t["id"]: t["short_name"] for t in b["teams"]}
    rows = []
    for e in b["elements"]:
        rows.append(dict(
            element=e["id"], web_name=e["web_name"], team=e["team"],
            team_short=teams.get(e["team"]), position=pos.get(e["element_type"]),
            element_type=e["element_type"],
            cost_final=e["now_cost"] / 10.0,
            total_points_final=e["total_points"],
        ))
    df = pd.DataFrame(rows)
    df.to_parquet(f"{CACHE}/players.parquet")
    return df


def build_manager_tables():
    mgr_rows, pick_rows, tr_rows, chip_rows = [], [], [], []
    for hp in glob.glob(f"{RAW}/managers/history/manager_*.json"):
        mid = int(os.path.basename(hp).split("_")[1].split(".")[0])
        h = _load(hp)
        for r in h["current"]:
            mgr_rows.append(dict(
                manager=mid, event=r["event"], points=r["points"],
                total_points=r["total_points"], overall_rank=r["overall_rank"],
                value=r["value"] / 10.0, bank=r["bank"] / 10.0,
                event_transfers=r["event_transfers"],
                event_transfers_cost=r["event_transfers_cost"],
                points_on_bench=r["points_on_bench"],
            ))
        for c in h.get("chips", []):
            chip_rows.append(dict(manager=mid, event=c["event"], chip=c["name"]))

    for pp in glob.glob(f"{RAW}/managers/picks/manager_*/event_*.json"):
        mid = int(os.path.basename(os.path.dirname(pp)).split("_")[1])
        ev = int(os.path.basename(pp).split("_")[1].split(".")[0])
        d = _load(pp)
        chip = d.get("active_chip")
        for pk in d["picks"]:
            pick_rows.append(dict(
                manager=mid, event=ev, element=pk["element"],
                position=pk["position"], multiplier=pk["multiplier"],
                is_captain=pk["is_captain"], is_vice_captain=pk["is_vice_captain"],
                active_chip=chip,
            ))

    for tp in glob.glob(f"{RAW}/managers/transfers/manager_*.json"):
        for t in _load(tp):
            tr_rows.append(dict(
                manager=t["entry"], event=t["event"],
                element_in=t["element_in"], element_out=t["element_out"],
                element_in_cost=t["element_in_cost"] / 10.0,
                element_out_cost=t["element_out_cost"] / 10.0,
            ))

    pd.DataFrame(mgr_rows).to_parquet(f"{CACHE}/manager_gw.parquet")
    pd.DataFrame(pick_rows).to_parquet(f"{CACHE}/picks.parquet")
    pd.DataFrame(tr_rows).to_parquet(f"{CACHE}/transfers.parquet")
    pd.DataFrame(chip_rows).to_parquet(f"{CACHE}/chips.parquet")


def build_player_gw():
    rows = []
    for gp in sorted(glob.glob(f"{RAW}/gw_live/gw_*_live.json")):
        ev = int(os.path.basename(gp).split("_")[1])
        d = _load(gp)
        for e in d["elements"]:
            s = e["stats"]
            rows.append(dict(
                element=e["id"], event=ev,
                points=s["total_points"], minutes=s["minutes"],
                bonus=s.get("bonus", 0), bps=s.get("bps", 0),
                goals=s.get("goals_scored", 0), assists=s.get("assists", 0),
                xgi=float(s.get("expected_goal_involvements", 0) or 0),
                started=s.get("starts", 0),
            ))
    pd.DataFrame(rows).to_parquet(f"{CACHE}/player_gw.parquet")


def build_fixtures():
    fx = _load(f"{RAW}/fixtures.json")
    rows = []
    for f in fx:
        ev = f.get("event")
        if ev is None:
            continue
        rows.append(dict(team=f["team_h"], event=ev, opponent=f["team_a"],
                         is_home=True, difficulty=f["team_h_difficulty"]))
        rows.append(dict(team=f["team_a"], event=ev, opponent=f["team_h"],
                         is_home=False, difficulty=f["team_a_difficulty"]))
    pd.DataFrame(rows).to_parquet(f"{CACHE}/fixtures.parquet")


def build_all():
    build_players()
    build_manager_tables()
    build_player_gw()
    build_fixtures()
    print("cache built:")
    for f in sorted(glob.glob(f"{CACHE}/*.parquet")):
        df = pd.read_parquet(f)
        print(f"  {os.path.basename(f):22s} shape={df.shape}")


if __name__ == "__main__":
    build_all()
