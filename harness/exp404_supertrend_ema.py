#!/usr/bin/env python3
"""exp404: supertrend + EMA-cross/EMA-trail-stop — the 2 corpus-mined families
NEVER tested before (supertrend: 17 videos in corpus, 0 in HUNT_LOG).
Rules:
  A Supertrend(10,3) long-only: enter on flip up, exit on flip down (daily SPY30y + SPX99y + SPY5m10y)
  B Supertrend(10,2) with short mirror
  C 9/20 EMA cross long, exit close<5EMA (EMA trailing stop)
  D 9/20 EMA cross long, exit close<50EMA ("50 ema as stop loss")
Rig: 1bp cost, train 70% / OOS 30% (bar-level, OOS = last 30% by date).
"""
import json, os
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
res = {}


def metrics(pos, r, name):
    p = np.roll(pos, 1); p[0] = 0
    daily = p * r - np.abs(np.diff(p, prepend=0)) * 0.0001
    split = int(len(daily) * 0.7)
    out = {"trades": int(np.abs(np.diff(p)).sum())}
    for tag, sl in (("train", slice(0, split)), ("oos", slice(split, None))):
        d = daily[sl]
        sd = d.std()
        eq = np.cumprod(1 + d)
        sh = d.mean() / sd * np.sqrt(252 * (78 if len(d) > 3000 else 1)) if sd > 0 else 0
        yrs = len(d) / (252 * (78 if len(d) > 3000 else 1))
        out[tag] = {"sharpe": round(float(sh), 2),
                    "cagr_pct": round(float((eq[-1] ** (1 / yrs) - 1) * 100), 2) if eq[-1] > 0 else -100.0,
                    "max_dd_pct": round(float((eq / np.maximum.accumulate(eq) - 1).min() * 100), 1),
                    "total_pct": round(float((eq[-1] - 1) * 100), 1)}
    res[name] = out
    print(f"{name:34s} trSh={out['train']['sharpe']:6.2f} oosSh={out['oos']['sharpe']:6.2f} "
          f"oosTot={out['oos']['total_pct']:8.1f}% oosDD={out['oos']['max_dd_pct']:7.1f}% t={out['trades']}", flush=True)


def supertrend(h, l, c, period=10, mult=3.0):
    n = len(c)
    atr = np.full(n, np.nan)
    tr = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
    tr[0] = h[0] - l[0]
    tr_s = pd.Series(tr).ewm(alpha=1 / period, adjust=False).mean().values
    ub = (h + l) / 2 + mult * tr_s
    lb = (h + l) / 2 - mult * tr_s
    st = np.zeros(n); direction = np.ones(n)
    for i in range(1, n):
        ub[i] = ub[i] if (ub[i] < ub[i - 1] or c[i - 1] > ub[i - 1]) else ub[i - 1]
        lb[i] = lb[i] if (lb[i] > lb[i - 1] or c[i - 1] < lb[i - 1]) else lb[i - 1]
        if st[i - 1] == ub[i - 1]:
            st[i] = lb[i] if c[i] <= ub[i] else ub[i]
        else:
            st[i] = ub[i] if c[i] >= lb[i] else lb[i]
        direction[i] = 1 if st[i] == lb[i] else -1
    return st, direction


def ema(x, span):
    return pd.Series(x).ewm(span=span, adjust=False).mean().values


def run_daily(csv_path, name, price_mult=1.0):
    df = pd.read_csv(csv_path)
    col = {k.lower(): k for k in df.columns}
    date = pd.to_datetime(df[col.get("date", "date")])
    c = df[col.get("close", "close")].values * price_mult
    h = df[col.get("high", "high")].values * price_mult
    l = df[col.get("low", "low")].values * price_mult
    r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1

    for tag, mult in (("A_st10x3_L", 3.0), ("B_st10x2_LS", 2.0)):
        _, d = supertrend(h, l, c, 10, mult)
        pos = np.where(d > 0, 1, np.where(d < 0, -1 if tag.endswith("LS") else 0, 0))
        metrics(pos, r, f"{name}_{tag}")

    e9, e20, e5, e50 = ema(c, 9), ema(c, 20), ema(c, 5), ema(c, 50)
    pos_c = np.zeros(len(c)); held = 0
    for i in range(1, len(c)):
        if held == 0 and e9[i] > e20[i] and e9[i - 1] <= e20[i - 1]:
            held = 1
        elif held == 1 and c[i] < e5[i]:
            held = 0
        pos_c[i] = held
    metrics(pos_c, r, f"{name}_C_ema9_20_exit5ema")

    pos_d = np.zeros(len(c)); held = 0
    for i in range(1, len(c)):
        if held == 0 and e9[i] > e20[i] and e9[i - 1] <= e20[i - 1]:
            held = 1
        elif held == 1 and c[i] < e50[i]:
            held = 0
        pos_d[i] = held
    metrics(pos_d, r, f"{name}_D_ema9_20_exit50ema")


if __name__ == "__main__":
    run_daily(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"), "SPY30y")
    run_daily(os.path.join(REPO, "harness/data/spx_daily_1927_2026.csv.gz"), "SPX99y")
    # 5m intraday: resample to 30m for signal stability
    df = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
    ts = pd.to_datetime(df["timestamp"]).dt.tz_convert("America/New_York")
    df = df.assign(ts=ts).set_index("ts")
    d30 = df.resample("30min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    c, h, l = d30["close"].values, d30["high"].values, d30["low"].values
    r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
    _, d = supertrend(h, l, c, 10, 3.0)
    pos = np.where(d > 0, 1, 0)
    metrics(pos, r, "SPY10y_5m_A_st10x3_L")
    e9, e20, e5 = ema(c, 9), ema(c, 20), ema(c, 5)
    pos_c = np.zeros(len(c)); held = 0
    for i in range(1, len(c)):
        if held == 0 and e9[i] > e20[i] and e9[i - 1] <= e20[i - 1]:
            held = 1
        elif held == 1 and c[i] < e5[i]:
            held = 0
        pos_c[i] = held
    metrics(pos_c, r, "SPY10y_5m_C_ema9_20_exit5ema")
    json.dump(res, open(os.path.join(REPO, "harness/data/exp404_supertrend_ema.json"), "w"), indent=1)
    print("DONE", flush=True)
