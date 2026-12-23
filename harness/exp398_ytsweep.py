#!/usr/bin/env python3
"""exp398: YT 124-channel sweep (1,672 transcripts) -> new rule families tested.
Families (corpus-mined, NOT previously tested in hunt series):
  F1 FVG/order-block gap-fill (daily)     F2 Bull/Bear engulfing hold-N
  F3 Inside-bar breakout                  F4 Fib 38.2% retrace in trend
  F5 Donchian 20d breakout                F6 ORB first-15m breakout (SPY 5m, 10y)
Rig: 1-day lag, 1bp cost, train=first 70% / OOS=last 30%. Beat bar: OOS Sharpe>1.67.
Output: harness/data/exp398_ytsweep.json
"""
import json, os
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
res = {}


def load(csv):
    df = pd.read_csv(csv)
    df.columns = [c.lower() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date").sort_index()


def metrics(pos, r, name):
    p = np.roll(pos, 1); p[0] = 0
    daily = p * r - np.abs(np.diff(p, prepend=0)) * 0.0001
    n = len(daily)
    split = int(n * 0.7)
    out = {}
    for tag, sl in (("train", slice(0, split)), ("oos", slice(split, n))):
        d = daily[sl]
        sd = d.std()
        eq = np.cumprod(1 + d)
        peak = np.maximum.accumulate(eq)
        sh = d.mean() / sd * np.sqrt(252) if sd > 0 else 0
        yrs = len(d) / 252
        out[tag] = {"sharpe": round(sh, 2),
                    "cagr_pct": round((eq[-1] ** (1 / yrs) - 1) * 100, 2),
                    "max_dd_pct": round((eq / peak - 1).min() * 100, 1),
                    "total_pct": round((eq[-1] - 1) * 100, 1)}
    out["trades"] = int(np.abs(np.diff(p)).sum())
    res[name] = out
    print(name, out, flush=True)


def daily_families(df, name):
    o = df["open"].values; h = df["high"].values
    l = df["low"].values; c = df["close"].values
    r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
    n = len(c)
    S = pd.Series(c)
    sma200 = S.rolling(200).mean().values

    # F1 FVG: bullish 3-candle gap lo[i]>hi[i-2] -> long until gap filled (l touches lo[i])
    pos = np.zeros(n); held = 0; gaplo = np.nan
    for i in range(2, n):
        if held == 0:
            if l[i] > h[i - 2]:
                held = 1; gaplo = l[i]
        elif held == 1 and l[i] <= gaplo:
            held = 0
        pos[i] = held
    metrics(pos, r, f"{name}_F1_fvg_long")
    pos = np.zeros(n); held = 0; gaphi = np.nan
    for i in range(2, n):
        if held == 0:
            if h[i] < l[i - 2]:
                held = -1; gaphi = h[i]
        elif held == -1 and h[i] >= gaphi:
            held = 0
        pos[i] = held
    metrics(pos, r, f"{name}_F1_fvg_short")

    # F2 engulfing hold-5
    for hdir in (1, -1):
        pos = np.zeros(n)
        for i in range(1, n - 5):
            body_up = c[i] > o[i] and o[i] <= c[i - 1] and c[i] >= o[i - 1]
            body_dn = c[i] < o[i] and o[i] >= c[i - 1] and c[i] <= o[i - 1]
            if hdir == 1 and body_up:
                pos[i + 1:i + 6] = 1
            if hdir == -1 and body_dn:
                pos[i + 1:i + 6] = -1
        metrics(pos, r, f"{name}_F2_engulf_{'long' if hdir == 1 else 'short'}")

    # F3 inside-bar breakout (MAHA-SEEKH #14: original used c[i+1] as signal = lookahead,
    # fake Sharpe 6.65. Fixed: confirm at bar j close, position earns from j+1 only.)
    pos = np.zeros(n); held = 0
    for j in range(2, n):
        ib = j - 1
        if held == 0:
            if h[ib] <= h[ib - 1] and l[ib] >= l[ib - 1] and c[j] > h[ib]:
                held = 1
        elif held == 1 and c[j] < l[ib]:
            held = 0
        pos[j] = held
    metrics(pos, r, f"{name}_F3_insidebar")

    # F4 fib 38.2 retrace in uptrend: sma200 rising, pullback from 60d high >=38.2% -> long
    hi60 = pd.Series(h).rolling(60).max().values
    lo60 = pd.Series(l).rolling(60).min().values
    up200 = sma200 > np.roll(sma200, 20)
    pos = np.zeros(n); held = 0
    for i in range(60, n):
        rng = hi60[i - 1] - lo60[i - 1]
        retr = (hi60[i - 1] - l[i]) / rng if rng > 0 else 0
        if held == 0 and up200[i] and 0.382 <= retr <= 0.618:
            held = 1
        elif held == 1 and (c[i] >= hi60[i - 1] or not up200[i]):
            held = 0
        pos[i] = held
    metrics(pos, r, f"{name}_F4_fib_retrace_long")

    # F5 donchian 20d breakout
    hi20 = pd.Series(h).rolling(20).max().values
    lo20 = pd.Series(l).rolling(20).min().values
    pos = np.zeros(n); held = 0
    for i in range(20, n):
        if held == 0 and h[i] >= hi20[i - 1]:
            held = 1
        elif held == 1 and l[i] <= lo20[i - 1]:
            held = 0
        pos[i] = held
    metrics(pos, r, f"{name}_F5_donchian_long")


def orb():
    df = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
    ts = pd.to_datetime(df["timestamp"])
    df = df.assign(date=ts.dt.tz_convert("America/New_York"))
    df = df.sort_values("date").reset_index(drop=True)
    df["d"] = df["date"].dt.date
    df["t"] = df["date"].dt.time
    c = df["close"].values
    r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
    pos = np.zeros(len(c))
    import datetime as dt
    from collections import defaultdict
    ranges = {}
    day_rows = defaultdict(list)
    for i, (d, t) in enumerate(zip(df["d"].values, df["t"].values)):
        day_rows[d].append(i)
    for d, rows in day_rows.items():
        if len(rows) < 30:
            continue
        morning = [i for i in rows if df["t"].iloc[i] <= dt.time(9, 45)]
        if len(morning) < 3:
            continue
        oh = max(df["high"].iloc[i] for i in morning)
        ol = min(df["low"].iloc[i] for i in morning)
        ranges[d] = (oh, ol, rows)
    for d, (oh, ol, rows) in ranges.items():
        held = 0
        for i in rows:
            if df["t"].iloc[i] <= dt.time(9, 45):
                continue
            cc = c[i]
            if held == 0:
                if cc > oh:
                    held = 1
                elif cc < ol:
                    held = -1
            elif held == 1 and cc < oh:
                held = 0
            elif held == -1 and cc > ol:
                held = 0
            pos[i] = held
    metrics(pos, r, "SPY10y_5m_F6_orb15m")


spy = load(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
daily_families(spy, "SPY30y")
spx = load(os.path.join(REPO, "harness/data/spx_daily_1927_2026.csv.gz"))
daily_families(spx, "SPX99y")
orb()

out = os.path.join(REPO, "harness/data/exp398_ytsweep.json")
json.dump(res, open(out, "w"), indent=1)
print("DONE", flush=True)
