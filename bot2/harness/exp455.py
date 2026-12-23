#!/usr/bin/env python3
"""exp455 — LOSS AUTOPSY of baked systems (breakout max-3 dono-side + SW-0.5 swing).
Question: pass hue rules ke andar losses kahan hue, kaunse type ke, aur kya miss hua.
Pure autopsy (descriptive) — koi naya rule claim nahi bina cross-check ke."""
import json, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, "data")

def load(fn):
    rows = []
    with open(os.path.join(D, fn)) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows

# ---------- Load ----------
brk_raw = load("exp450_trades.jsonl")          # unlimited breakout both-side trades
sw_raw_all = load("exp453_trades.jsonl")
sw_raw  = [t for t in sw_raw_all if t["exp"] == "SW-0.5"]  # baked = SW-0.5 only

# Breakout max-3 dono-side: per day first 3 trades by entry time (exp450b definition)
by_day = defaultdict(list)
for t in brk_raw:
    by_day[t["key"]].append(t)
brk = []
for k, ts in by_day.items():
    ts.sort(key=lambda x: x["et"])
    brk.extend(ts[:3])

def bucket(rs):
    if rs > 0: return "win"
    if rs == 0: return "flat"
    return "loss"

def summarize(name, trades):
    out = {"name": name, "n": len(trades)}
    tot = sum(t["rs"] for t in trades)
    wins = [t for t in trades if t["rs"] > 0]
    losses = [t for t in trades if t["rs"] < 0]
    out["total"] = round(tot, 0)
    out["gross_win"] = round(sum(t["rs"] for t in wins), 0)
    out["gross_loss"] = round(sum(t["rs"] for t in losses), 0)   # negative
    out["n_loss"] = len(losses)
    out["n_win"] = len(wins)
    out["loss_mean"] = round(sum(t["rs"] for t in losses) / max(1, len(losses)), 1)
    out["win_mean"] = round(sum(t["rs"] for t in wins) / max(1, len(wins)), 1)
    out["worst_trade"] = round(min(t["rs"] for t in trades), 0)

    # day level
    dday = defaultdict(float)
    for t in trades:
        dday[t["key"]] += t["rs"]
    days = list(dday.values())
    loss_days = [v for v in days if v < 0]
    out["n_days"] = len(days)
    out["loss_days"] = len(loss_days)
    out["loss_day_%"] = round(100 * len(loss_days) / len(days), 1)
    out["worst_days"] = sorted(dday.items(), key=lambda kv: kv[1])[:10]

    # consecutive loss-day streak
    keys_sorted = sorted(dday.keys())
    max_streak = cur = 0
    for k in keys_sorted:
        if dday[k] < 0:
            cur += 1
            max_streak = max(max_streak, cur)
        else:
            cur = 0
    out["max_loss_day_streak"] = max_streak

    # conditional cut of losses by observable-at-entry features
    def cond(field):
        c = defaultdict(lambda: [0, 0.0, 0])  # n, loss_sum, n_loss
        for t in trades:
            v = t.get(field, "?")
            c[v][0] += 1
            c[v][1] += t["rs"]
            if t["rs"] < 0:
                c[v][2] += 1
        return {str(k): {"n": v[0], "total": round(v[1], 0),
                         "loss_share_%": round(100 * v[2] / max(1, v[0]), 1)}
                for k, v in sorted(c.items(), key=lambda kv: -kv[1][1])}
    for f in ["day_type", "gap", "t_b", "prem_b", "side", "inst"]:
        if any(f in t for t in trades):
            out[f"c_{f}"] = cond(f)
    return out

res = {}
res["breakout_max3"] = summarize("breakout_max3_dono_side", brk)
res["swing_SW05"] = summarize("swing_SW05", sw_raw)

# ---------- Miss analysis: loss-day profiles per system ----------
def loss_day_profile(trades, name):
    dday = defaultdict(list)
    for t in trades:
        dday[t["key"]].append(t)
    prof = defaultdict(lambda: [0, 0.0])  # (day_type) -> [n_loss_days, sum]
    for k, ts in dday.items():
        tot = sum(t["rs"] for t in ts)
        if tot < 0:
            dt = ts[0].get("day_type", "?")
            prof[dt][0] += 1
            prof[dt][1] += tot
    return {k: {"loss_days": v[0], "loss_sum": round(v[1], 0),
                "avg": round(v[1] / v[0], 0)} for k, v in prof.items()}

res["breakout_max3"]["loss_day_profile"] = loss_day_profile(brk, "brk")
res["swing_SW05"]["loss_day_profile"] = loss_day_profile(sw_raw, "sw")

# ---------- Combo worst-case: days where BOTH systems traded and BOTH lost ----------
dd_brk = defaultdict(float); dd_sw = defaultdict(float)
for t in brk: dd_brk[t["key"]] += t["rs"]
for t in sw_raw: dd_sw[t["key"]] += t["rs"]
common = set(dd_brk) & set(dd_sw)
both_lost = [k for k in common if dd_brk[k] < 0 and dd_sw[k] < 0]
both_won  = [k for k in common if dd_brk[k] > 0 and dd_sw[k] > 0]
combo = {
    "common_days": len(common),
    "both_lost": len(both_lost),
    "both_lost_%": round(100 * len(both_lost) / max(1, len(common)), 1),
    "both_won": len(both_won),
    "both_won_%": round(100 * len(both_won) / max(1, len(common)), 1),
    "both_lost_worst10": sorted(
        ((k, round(dd_brk[k] + dd_sw[k], 0)) for k in both_lost),
        key=lambda x: x[1])[:10],
    "combo_worst_day_total": round(min(dd_brk[k] + dd_sw[k] for k in common), 0) if common else None,
    "combo_total": round(sum(dd_brk.values()) + sum(dd_sw.values()), 0),
}
res["combo_day_level"] = combo

# ---------- Loss magnitude distribution ----------
def mag_dist(trades):
    b = {"0-50": 0, "50-100": 0, "100-200": 0, "200-400": 0, "400+": 0}
    for t in trades:
        if t["rs"] < 0:
            a = -t["rs"]
            k = "0-50" if a < 50 else "50-100" if a < 100 else "100-200" if a < 200 else "200-400" if a < 400 else "400+"
            b[k] += 1
    return b
res["breakout_max3"]["loss_magnitude"] = mag_dist(brk)
res["swing_SW05"]["loss_magnitude"] = mag_dist(sw_raw)

with open(os.path.join(D, "exp455_results.json"), "w") as f:
    json.dump(res, f, indent=1)

# ---------- Console summary ----------
for sysname in ["breakout_max3", "swing_SW05"]:
    r = res[sysname]
    print(f"\n=== {sysname} ===")
    print(f" trades={r['n']} total=+{r['total']:.0f} | gross_win=+{r['gross_win']:.0f} gross_loss={r['gross_loss']:.0f}")
    print(f" losses: {r['n_loss']}/{r['n']} trades, avg {r['loss_mean']}, worst {r['worst_trade']}")
    print(f" days: {r['n_days']}, loss-days {r['loss_days']} ({r['loss_day_%']}%), max streak {r['max_loss_day_streak']}")
    print(f" loss_magnitude: {r['loss_magnitude']}")
    print(f" worst days: {r['worst_days'][:5]}")
    print(f" loss-day profile: {r['loss_day_profile']}")
    for f in ["c_day_type", "c_gap", "c_t_b", "c_prem_b", "c_side"]:
        if f in r:
            print(f" {f}: {r[f]}")
print(f"\n=== COMBO day-level ===\n{json.dumps(combo, indent=1)}")
