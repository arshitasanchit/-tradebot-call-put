#!/usr/bin/env python3
"""exp383: WATCHMAN + IC 10y backtest (user-directed).

Gate: engine vol-magnet premise (99y-verified) — agar day t ne 20-din ka naya low
banaya (low-break), to day t+1 DANGER day. IC us din skip ya half-size.

Legs: exp379 daily_pnl (IC 1% OTM $5 wings, 10:00+15:00 entries, real 1m premiums)
      SPY daily (EOD chains underlying 2008-2025) for low-break flags.
Variants (DSR: 3):
  IC_full       — koi gate nahi (baseline)
  IC_gate_skip  — danger-day pe IC skip
  IC_gate_half  — danger-day pe IC aadha size
Output: harness/data/exp383_watchman_gate.json
"""
import json
import os
from collections import defaultdict

import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
OUT = os.path.join(REPO, "harness/data/exp383_watchman_gate.json")

ic = json.load(open(os.path.join(REPO, "harness/data/exp379_0dte_ic_real.json")))
pnl = {k: v for k, v in ic["daily_pnl"].items()}

ut = pd.read_parquet("/tmp/data_hunt/spy_eod_chains/spy/underlying_prices.parquet")
ut["date"] = ut["date"].astype(str)
ut = ut.sort_values("date").reset_index(drop=True)
ut["prior_low20"] = ut["low"].rolling(20).min().shift(1)
ut["danger_next"] = ((ut["low"] <= ut["prior_low20"]).shift(1).fillna(False)).astype(int)
danger = dict(zip(ut["date"], ut["danger_next"]))

dates = sorted(pnl)
n_skip = sum(1 for d in dates if danger.get(d, 0) == 1)

def stats(pairs):
    vals = [v for _, v in pairs]
    eq = peak = 0.0
    dd = 0.0
    for v in vals:
        eq += v
        peak = max(peak, eq)
        dd = min(dd, eq - peak)
    import statistics as st
    sd = st.pstdev(vals) if len(vals) > 1 else 0
    sh = (st.mean(vals) / sd) * (252 ** 0.5) if sd else 0
    return {"net": round(eq, 2), "days": len(vals), "dd": round(dd, 2),
            "sharpe_daily": round(sh, 2),
            "win_days_pct": round(sum(1 for v in vals if v > 0) / len(vals) * 100, 1)}

full = [(d, pnl[d]) for d in dates]
skip = [(d, 0.0 if danger.get(d, 0) else pnl[d]) for d in dates]
half = [(d, pnl[d] * (0.5 if danger.get(d, 0) else 1.0)) for d in dates]

def era_table(pairs):
    e = defaultdict(float)
    for d, v in pairs:
        e[d[:4]] += v
    return {k: round(v, 2) for k, v in sorted(e.items())}

out = {
    "exp": "exp383 watchman+IC: engine low-break premise as IC danger-gate",
    "gate_rule": "day t makes 20-day new low -> day t+1 danger",
    "danger_days": n_skip, "total_days": len(dates),
    "IC_full": stats(full),
    "IC_gate_skip": stats(skip),
    "IC_gate_half": stats(half),
    "IC_full_era": era_table(full),
    "IC_skip_era": era_table(skip),
    "IC_half_era": era_table(half),
    "note": "DSR: 3 variants; IC leg = exp379 real premiums; gate = 99y-verified premise",
}
json.dump(out, open(OUT, "w"), indent=1)
for k in ("IC_full", "IC_gate_skip", "IC_gate_half"):
    print(k, out[k], flush=True)
print("WROTE", OUT, flush=True)
