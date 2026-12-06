#!/usr/bin/env python3
"""exp284: SEEKH APPLY - 'dead-area = bleed-for-us / bounce-for-market' (user order).

Hypothesis: engine ki PUT entries dead-area days pe bleed karti hain (market bounce karti hai,
puts fight the bounce). Causal separator: PREV-DAY dead-area flags (dd_day_prev, latch_prev,
bsdead_prev - sab kal ke close pe known) -> aaj ki engine entries. SIGMA-GATE on join with
BAKE #46 world trade logs (2,927 trades).

If a cell crosses |z| >= 2.8 with monotone structure -> bridge candidate (OV-key default-off).
"""
import glob, json, math, os, statistics, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp283_deadarea as d283

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "exp284_deadarea_side_gate.json")

def build_flags():
    chunks = d283.load_days()
    daily_close = {}
    for ch in chunks:
        for dy in ch["days_seq"]:
            daily_close[dy] = ch["day_stats"][dy]["close"]
    flags = {}
    min_bs_all = {}
    for ch in chunks:
        min_bs = d283.chunk_bookscore_min(ch)
        min_bs_all.update(min_bs)
    days = sorted(daily_close)
    for i, dy in enumerate(days):
        if i == 0:
            continue
        pdy = days[i - 1]
        st = None
        for ch in chunks:
            if pdy in ch["day_stats"]:
                st = ch["day_stats"][pdy]
                break
        flags[dy] = {
            "dd_prev": bool(st.get("chg") is not None and st["chg"] <= -0.2 and st.get("hi_vol")),
            "latch_prev": bool(st.get("dd_count") is not None and st["dd_count"] >= 5),
            "bsdead_prev": bool(min_bs_all.get(pdy, 99) <= -2),
        }
    return flags

def summarize(trades):
    n = len(trades)
    if not n:
        return {"n": 0}
    tot = sum(t["pnl"] for t in trades)
    sd = statistics.pstdev([t["pnl"] for t in trades]) if n > 1 else 0.0
    return {"n": n, "sum": round(tot, 2), "avg": round(tot / n, 2),
            "z": round(tot / (sd * math.sqrt(n)), 2) if sd > 0 else None,
            "win": round(100.0 * sum(1 for t in trades if t["pnl"] > 0) / n, 1),
            "pre": round(sum(t["pnl"] for t in trades if t["ts"] < "2022-01-01"), 2),
            "post": round(sum(t["pnl"] for t in trades if t["ts"] >= "2022-01-01"), 2)}

def main():
    flags = build_flags()
    trades = []
    for path in sorted(glob.glob("/tmp/exp274bsp1/bs0_*.json")):
        trades.extend(json.load(open(path)))
    trades.sort(key=lambda t: (t["ts"], t.get("tod") or 0))
    print("trades:", len(trades), "flag days:", len(flags))
    for t in trades:
        f = flags.get(t["ts"], {})
        t["dead_any"] = f.get("dd_prev") or f.get("latch_prev") or f.get("bsdead_prev")
        t["dead_count"] = sum(1 for k in ("dd_prev", "latch_prev", "bsdead_prev") if f.get(k))
    cells = {
        "ALL": trades,
        "put_dead": [t for t in trades if t["side"] == "put" and t["dead_any"]],
        "put_clean": [t for t in trades if t["side"] == "put" and not t["dead_any"]],
        "call_dead": [t for t in trades if t["side"] == "call" and t["dead_any"]],
        "call_clean": [t for t in trades if t["side"] == "call" and not t["dead_any"]],
        "put_ddprev": [t for t in trades if t["side"] == "put" and flags.get(t["ts"], {}).get("dd_prev")],
        "put_latchprev": [t for t in trades if t["side"] == "put" and flags.get(t["ts"], {}).get("latch_prev")],
        "put_bsdeadprev": [t for t in trades if t["side"] == "put" and flags.get(t["ts"], {}).get("bsdead_prev")],
        "put_dead1": [t for t in trades if t["side"] == "put" and t["dead_count"] == 1],
        "put_dead2plus": [t for t in trades if t["side"] == "put" and t["dead_count"] >= 2],
    }
    out = {"exp": "exp284", "n_trades": len(trades), "cells": {}}
    for name, tr in cells.items():
        s = summarize(tr)
        per_year = {}
        for t in tr:
            per_year.setdefault(t["ts"][:4], []).append(t)
        s["per_year_sum"] = {y: round(sum(x["pnl"] for x in v), 2) for y, v in sorted(per_year.items())}
        out["cells"][name] = s
        print(name, s)
    gate = out["cells"].get("put_dead", {})
    if gate.get("n"):
        out["bridge_projection"] = {
            "action": "block put entries on prev-day dead-area days",
            "removed_sum": gate["sum"], "kept_total": round(out["cells"]["ALL"]["sum"] - gate["sum"], 2),
        }
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("staged ->", OUT)

if __name__ == "__main__":
    main()
