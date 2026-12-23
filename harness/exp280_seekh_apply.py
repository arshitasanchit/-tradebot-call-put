#!/usr/bin/env python3
"""exp280: SEEKH APPLY from day-trader-skill repo (user: 'jo seekh is repo se, apply kardo').

Seekh: TimeMachine-style sim-odds (calm-past pool of prev 59 full sessions) = low-vol-regime
detector; on ORB it REJECTED winners (anti-signal). Our engine is a crisis-harvester ->
prediction: engine trades on sim-UNFAVORABLE days earn more. Test on BAKE #46 world trades.

Per-day feature (their exact algorithm): entry = 9:45-bar close, stop = OR-mid, target 1R,
1000 replays seed 19, window +-2, pool = prev 59 full 78-bar sessions -> (p_target, p_stop, avg_R).

Pre-registered 5 cells (threshold |z|>=2.8, monotone-neighbors check):
  fav/unfav 2-bucket split + 3 tertiles on odds-diff (p_target - p_stop) + side splits of fav/unfav.
"""
import glob, json, math, os, statistics, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp279b_full import load, or_info, tm_gate_sim

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "exp280_seekh_apply.json")
TRADE_LOGS = sorted(glob.glob("/tmp/exp274bsp1/bs0_*.json"))

def summarize(trades, std=159.4):
    n = len(trades)
    if not n:
        return {"n": 0}
    tot = sum(t["pnl"] for t in trades)
    sd = statistics.pstdev([t["pnl"] for t in trades]) if n > 1 else std
    return {"n": n, "sum_pnl": round(tot, 2), "avg": round(tot / n, 2),
            "z": round(tot / (sd * math.sqrt(n)), 2),
            "win_pct": round(100.0 * sum(1 for t in trades if t["pnl"] > 0) / n, 1),
            "pre": round(sum(t["pnl"] for t in trades if t["ts"] < "2022-01-01"), 2),
            "post": round(sum(t["pnl"] for t in trades if t["ts"] >= "2022-01-01"), 2)}

def main():
    bars_by_day = load()
    days = sorted(bars_by_day)
    odds = {}
    for day in days:
        bars = bars_by_day[day]
        if len(bars) < 10:
            continue
        oi = or_info(bars)
        if not oi:
            continue
        k = next((i for i, b in enumerate(bars) if b["m"] == 585), None)
        if k is None:
            continue
        entry = bars[k]["c"]
        stop = int(((oi[0] + oi[1]) / 2.0) * 100) / 100.0
        if entry - stop <= 0:
            continue
        sim = tm_gate_sim(bars_by_day, day, bars, k, entry, stop, 1.0)
        if sim:
            odds[day] = sim
    trades = []
    for path in TRADE_LOGS:
        trades.extend(json.load(open(path)))
    trades.sort(key=lambda t: (t["ts"], t.get("tod") or 0))
    print("engine trades:", len(trades), "| days with odds:", len(odds))
    joined = [t for t in trades if t["ts"] in odds]
    for t in joined:
        s = odds[t["ts"]]
        t["odds_diff"] = s["p_target"] - s["p_stop"]
        t["avg_R"] = s["avg_R"]
    fav = [t for t in joined if t["odds_diff"] > 0]
    unf = [t for t in joined if t["odds_diff"] <= 0]
    diffs = sorted(t["odds_diff"] for t in joined)
    q1, q2 = diffs[len(diffs) // 3], diffs[2 * len(diffs) // 3]
    t1 = [t for t in joined if t["odds_diff"] <= q1]
    t2 = [t for t in joined if q1 < t["odds_diff"] <= q2]
    t3 = [t for t in joined if t["odds_diff"] > q2]
    cells = {
        "fav_days": fav, "unfav_days": unf,
        "ter1_most_favorable": t3, "ter2_mid": t2, "ter3_most_unfavorable": t1,
        "fav_calls": [t for t in fav if t["side"] == "call"],
        "fav_puts": [t for t in fav if t["side"] == "put"],
        "unfav_calls": [t for t in unf if t["side"] == "call"],
        "unfav_puts": [t for t in unf if t["side"] == "put"],
    }
    out = {"exp": "exp280", "engine": "BAKE#46 world (bs0 logs, exp274bsp1)",
           "engine_total": round(sum(t["pnl"] for t in trades), 2), "engine_trades": len(trades),
           "joined": len(joined), "days_with_odds": len(odds),
           "replays": 1000, "seed": 19,
           "cells": {}}
    for name, tr in cells.items():
        s = summarize(tr)
        per_year = {}
        for t in tr:
            per_year.setdefault(t["ts"][:4], []).append(t)
        s["per_year_sum"] = {y: round(sum(x["pnl"] for x in v), 2) for y, v in sorted(per_year.items())}
        out["cells"][name] = s
        print(name, s)
    gate_total = sum(t["pnl"] for t in unf)
    out["inverse_gate_if_applied"] = {
        "action": "skip engine trades on sim-FAVORABLE days",
        "kept_sum": round(gate_total, 2), "kept_n": len(unf),
        "baseline_sum": out["engine_total"],
    }
    print("inverse gate kept:", round(gate_total, 2), "of", out["engine_total"])
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("staged ->", OUT)

if __name__ == "__main__":
    main()
