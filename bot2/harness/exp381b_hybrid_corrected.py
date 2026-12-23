#!/usr/bin/env python3
"""exp381b: hybrid recomputed with CORRECTED IC (wing cost included, exp384b).
IC legs: w10_995 (best corrected variant) h10+h15 combined, and w5_99 h10+h15 (original exp379 config).
Output: harness/data/exp381b_hybrid_corrected.json
"""
import json
import glob
import os
import statistics as st

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
OUT = os.path.join(REPO, "harness/data/exp381b_hybrid_corrected.json")


def load_bot():
    pnl = {}
    files = sorted(glob.glob("/tmp/A10Y_OV/x366_STRAD1_COMBO__*.json"))
    for f in files:
        d = json.load(open(f))
        for ts, _, p in d.get("events", []):
            day = ts[:10]
            pnl[day] = pnl.get(day, 0.0) + p
    return pnl


def load_ic():
    d = json.load(open(os.path.join(REPO, "harness/data/exp384b_corrected.json")))
    dp = d["daily_pnl"]
    legs = {}
    for base in ("w10_995", "w5_99", "w10_99"):
        h10 = dp.get(f"{base}_h10", {})
        h15 = dp.get(f"{base}_h15", {})
        both = dict(h10)
        for k, v in h15.items():
            both[k] = both.get(k, 0.0) + v
        legs[base] = both
    return legs, d


def stats(series):
    vals = list(series.values())
    if not vals:
        return {"net": 0, "days": 0, "dd": 0, "sharpe_daily": 0, "win_days_pct": 0}
    eq = 0.0
    peak = 0.0
    dd = 0.0
    for v in vals:
        eq += v
        peak = max(peak, eq)
        dd = min(dd, eq - peak)
    sd = st.pstdev(vals) if len(vals) > 1 else 0
    sh = (st.mean(vals) / sd) * (252 ** 0.5) if sd else 0
    pos = sum(1 for v in vals if v > 0)
    return {"net": round(eq, 2), "days": len(vals), "dd": round(dd, 2),
            "sharpe_daily": round(sh, 2), "win_days_pct": round(pos / len(vals) * 100, 1)}


def eras(series):
    e = {}
    for d, v in series.items():
        e[d[:4]] = e.get(d[:4], 0.0) + v
    return {k: round(v, 2) for k, v in sorted(e.items())}


def main():
    bot = load_bot()
    ic_legs, meta = load_ic()
    out = {"exp": "exp381b: hybrid with corrected IC (wing cost included)",
           "bot_leg_net": round(sum(bot.values()), 2), "bot_leg_days": len(bot),
           "ic_variants": {}, "hybrids": {}}
    for base, ic in ic_legs.items():
        union = sorted(set(bot) | set(ic))
        h2 = {d: bot.get(d, 0.0) + ic.get(d, 0.0) for d in union}
        h1 = {d: (bot[d] if d in bot else ic.get(d, 0.0)) for d in union}
        bot_u = {d: v for d, v in bot.items() if d in set(union)}
        ic_u = {d: v for d, v in ic.items() if d in set(union)}
        out["ic_variants"][base] = {"ic_only": stats(ic_u)}
        out["hybrids"][base] = {
            "H2_stacked": stats(h2),
            "H1_botday_else_ic": stats(h1),
            "bot_only_same_window": stats(bot_u),
            "H2_eras": eras(h2),
        }
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1)[:3000])


main()
