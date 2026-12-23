#!/usr/bin/env python3
"""exp399b: Floor pivot-points + CPR (central pivot range) intraday, SPY 5m 10y.
Corpus-mined (pivot 363 vids). Rules:
  A CPR-trend: open>TC -> long day, open<BC -> short day (exit close)
  B CPR-narrow breakout: narrow CPR (< median width) -> break of first-30m range -> hold to close
  C R1/S1 breakout: long cross above R1, short below S1 (P stop, close exit)
Rig: bar-level pos, 1bp cost, train 70% / OOS 30%. Output: harness/data/exp399b_pivot.json
"""
import json, os
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
res = {}


def metrics(pos, r, name):
    p = np.roll(pos, 1); p[0] = 0
    daily = p * r - np.abs(np.diff(p, prepend=0)) * 0.0001
    n = len(daily)
    # aggregate to daily first for clean train/OOS by day
    split = int(n * 0.7)
    out = {}
    for tag, sl in (("train", slice(0, split)), ("oos", slice(split, n))):
        d = daily[sl]
        sd = d.std()
        eq = np.cumprod(1 + d)
        peak = np.maximum.accumulate(eq)
        sh = d.mean() / sd * np.sqrt(252 * 78) if sd > 0 else 0
        yrs = len(d) / (252 * 78)
        out[tag] = {"sharpe": round(sh, 2),
                    "cagr_pct": round((eq[-1] ** (1 / yrs) - 1) * 100, 2) if eq[-1] > 0 else -100.0,
                    "max_dd_pct": round((eq / peak - 1).min() * 100, 1),
                    "total_pct": round((eq[-1] - 1) * 100, 1)}
    out["trades"] = int(np.abs(np.diff(p)).sum())
    res[name] = out
    print(name, out, flush=True)


df = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
ts = pd.to_datetime(df["timestamp"]).dt.tz_convert("America/New_York")
df = df.assign(date=ts.dt.normalize(), t=ts.dt.time, c=ts).sort_values("c").reset_index(drop=True)
c = df["close"].values
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
pos_a = np.zeros(len(c)); pos_b = np.zeros(len(c)); pos_c = np.zeros(len(c))

days = df.groupby("date", sort=True)
day_stats = []
day_rows = {}
for d, g in days:
    rows = list(g.index.values)
    day_rows[d] = rows
    if len(g) < 30:
        day_stats.append((d, None))
        continue
    h, l, cl = g["high"].max(), g["low"].min(), g["close"].iloc[-1]
    day_stats.append((d, (h, l, cl)))

# pivots from previous day
prev = None
piv = {}
for d, st in day_stats:
    if st is None:
        piv[d] = None
        continue
    if prev is None:
        piv[d] = None
        prev = st
        continue
    H, L, C = prev
    P = (H + L + C) / 3
    BC = (H + L + 2 * C) / 4
    TC = 2 * P - BC
    piv[d] = {"P": P, "R1": 2 * P - L, "S1": 2 * P - H, "BC": BC, "TC": TC,
              "width": TC - BC, "H": H, "L": L}
    prev = st

widths = [v["width"] for v in piv.values() if v]
med_w = float(np.median(widths))

import datetime as dt

for d, pv in piv.items():
    if pv is None or d not in day_rows:
        continue
    rows = day_rows[d]
    if len(rows) < 30:
        continue
    ts_ = [df["t"].iloc[i] for i in rows]

    # A: CPR trend day
    o = c[rows[0]]
    trend = 1 if o > pv["TC"] else (-1 if o < pv["BC"] else 0)
    for i in rows:
        pos_a[i] = trend

    # B: narrow CPR breakout of first-30m
    if pv["width"] < med_w:
        m30 = [i for i, t in zip(rows, ts_) if t <= dt.time(10, 0)]
        if len(m30) >= 3:
            hi30 = max(df["high"].iloc[i] for i in m30)
            lo30 = min(df["low"].iloc[i] for i in m30)
            held = 0
            for i in rows:
                if df["t"].iloc[i] <= dt.time(10, 0):
                    continue
                cc = c[i]
                if held == 0:
                    if cc > hi30:
                        held = 1
                    elif cc < lo30:
                        held = -1
                pos_b[i] = held

    # C: R1/S1 breakout with P stop
    held = 0
    for i in rows:
        cc = c[i]
        if held == 0:
            if cc > pv["R1"]:
                held = 1
            elif cc < pv["S1"]:
                held = -1
        elif held == 1 and cc < pv["P"]:
            held = 0
        elif held == -1 and cc > pv["P"]:
            held = 0
        pos_c[i] = held

metrics(pos_a, r, "SPY10y_5m_A_cpr_trend")
metrics(pos_b, r, "SPY10y_5m_B_cpr_narrow_brk")
metrics(pos_c, r, "SPY10y_5m_C_r1s1_brk")

out = os.path.join(REPO, "harness/data/exp399b_pivot.json")
json.dump(res, open(out, "w"), indent=1)
print("DONE", flush=True)
