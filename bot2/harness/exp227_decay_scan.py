"""DECAY-SCAN LENS — blind-spot bridge (exp227).

Cause-ka-cause (exp226): audit loop count-weighted tha; continuous variables
binary use hue; 4-event death-cells 286-event carriers ke peeche chhup gaye.
Ye tool har trade-log variable pe threshold sweep chala ke edge-death
boundaries dhoondta hai: cells jo DONO eras negative hain aur jinki win-rate
parent se collapse karti hai. Rule: ye scan har future anatomy round me
standard lens hai (bake-bar seekh #7).
"""
import json
import glob
import sys

LOGS = sorted(glob.glob("/tmp/exp189/e225_baked_meta_*.json"))
MIN_N = 3

VARS = {
    "pdchg": lambda t: _num(t.get("pdchg")),
    "bs": lambda t: _num(t.get("bs")),
    "tod": lambda t: int(t.get("tod") or 0),
    "hour": lambda t: int(t.get("tod") or 0) // 60,
}

SWEEPS = {
    "pdchg": [-9, -8, -7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5],
    "bs": [-3, -2, -1, 0, 1, 2, 3],
    "tod": [810, 830, 870, 900, 930, 960, 990, 1020, 1050, 1080, 1110, 1140, 1170, 1200],
    "hour": list(range(8, 21)),
}


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def load_trades():
    trades = []
    for f in LOGS:
        for t in json.load(open(f)).get("trade_log", []):
            trades.append(t)
    return trades


def cell_stats(sub):
    n = len(sub)
    net = sum(_num(t.get("pnl")) for t in sub)
    win = len([t for t in sub if _num(t.get("pnl")) > 0])
    pre = [t for t in sub if (t.get("ts") or "")[:4] < "2022"]
    post = [t for t in sub if (t.get("ts") or "")[:4] >= "2022"]
    pre_net = sum(_num(t.get("pnl")) for t in pre)
    post_net = sum(_num(t.get("pnl")) for t in post)
    return {
        "n": n, "net": round(net, 2), "win_pct": round(100 * win / n, 1) if n else 0.0,
        "pre_net": round(pre_net, 2), "pre_n": len(pre),
        "post_net": round(post_net, 2), "post_n": len(post),
        "both_eras_negative": pre_net < 0 and post_net < 0 and n >= 2,
    }


def scan(trades, var, fn, thresholds, direction):
    rows = []
    for th in thresholds:
        sel = [t for t in trades if fn(t) <= th] if direction == "le" else [t for t in trades if fn(t) >= th]
        if len(sel) < MIN_N:
            continue
        st = cell_stats(sel)
        st.update({"var": var, "op": "<=" if direction == "le" else ">=", "threshold": th})
        rows.append(st)
    return rows


def main():
    trades = load_trades()
    print(f"loaded {len(trades)} trades from {len(LOGS)} chunk caches")
    all_rows = []
    for var, fn in VARS.items():
        for direction in ("le", "ge"):
            all_rows.extend(scan(trades, var, fn, SWEEPS[var], direction))
    parent = cell_stats(trades)
    print(f"PARENT (all trades): n={parent['n']} net={parent['net']} win={parent['win_pct']}%")

    deaths = [r for r in all_rows if r["both_eras_negative"]]
    print(f"\nEDGE-DEATH CELLS (both-eras-negative, n>={MIN_N}):")
    for r in sorted(deaths, key=lambda x: x["net"]):
        print(f"  {r['var']} {r['op']} {r['threshold']:>5}: n={r['n']:>3} net={r['net']:>+9.2f} win={r['win_pct']:>4.1f}% pre={r['pre_net']:>+8.2f}(n{r['pre_n']}) post={r['post_net']:>+8.2f}(n{r['post_n']})")

    covered = {
        "pdchg<=-3 (crashfade)": "observe-list #2 (n=4, 0/4, screens +1,049 — density bar structural fail)",
        "tod 870-930 winter (wm)": "BAKED #41",
        "tod 810-830 summer (open20)": "BAKED #40",
        "pdchg>0 late-day (lateup)": "BAKED #39",
    }
    out = {
        "round": "exp227 decay-scan lens (blind-spot meta-bridge)",
        "parent": parent,
        "death_cells": deaths,
        "covered_by_existing_gates": covered,
        "rule": "har future anatomy round me standard lens; bake-bar seekh #7",
    }
    json.dump(out, open("harness/data/exp227_decay_scan.json", "w"), indent=1)
    print("staged harness/data/exp227_decay_scan.json")


if __name__ == "__main__":
    sys.exit(main())
