#!/usr/bin/env python3
"""exp426: SPY engine dip-buy ARCHITECTURE port -> Nifty/BankNifty 12y index test.

Honest frame (SACH):
- Nifty options-premium history NAHI hai -> premium-level PnL impossible. Ye test
  architecture-skeleton ka hai on INDEX bps: kya engine ki dip-buy DNA (gap-dip zone,
  vol-dead-zone, intraday-only close-run) India index me positive expectancy deti hai
  cost ke baad?
- Single sequential pass (220k bars, day-boundary state carry, no warmup-only) —
  parallel chunks ki zaroorat nahi, isliye chunkkit boundary-trap scope se bahar.
- Pre-registered entries, next-bar-open entry (causal), 5bps round-trip cost.
- SCAN-CLASS: multiple-testing note applies. Not proof of a tradable system.
"""
import json
import os

import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "data", "india_1min")
COST_BPS = 5.0


def load_index(index_name):
    parts = []
    for p in sorted(os.listdir(BASE)):
        if "sandeepkapri" in p and p.lower().startswith(index_name.lower()):
            df = pd.read_csv(os.path.join(BASE, p))
            df["ts"] = pd.to_datetime(df["Date"] + " " + df["Time"], format="%d-%m-%Y %H:%M:%S")
            parts.append(df[["ts", "Open", "High", "Low", "Close"]])
    pat = "NIFTY50_1min_" if index_name == "nifty" else "BANKNIFTY_1min_"
    for p in sorted(f for f in os.listdir(BASE) if f.startswith(pat)):
        df = pd.read_csv(os.path.join(BASE, p))
        df["ts"] = pd.to_datetime(df["Timestamp"])
        d = df[["ts", "Open", "High", "Low", "Close"]]
        parts.append(d[d["ts"] >= "2024-04-01"])
    df = pd.concat(parts).sort_values("ts").drop_duplicates("ts").reset_index(drop=True)
    df.columns = ["ts", "open", "high", "low", "close"]
    df = df.set_index("ts")
    o = df["open"].resample("5min", label="left", closed="left").first()
    h = df["high"].resample("5min", label="left", closed="left").max()
    l = df["low"].resample("5min", label="left", closed="left").min()
    c = df["close"].resample("5min", label="left", closed="left").last()
    out = pd.DataFrame({"open": o, "high": h, "low": l, "close": c}).dropna()
    return out


def backtest(df, name):
    df = df.copy()
    df["day"] = df.index.date
    df["bar_ret_bps"] = df["close"].pct_change() * 10000
    df["rng"] = (df["high"] - df["low"]) / df["close"] * 10000
    df["rng_med"] = df["rng"].rolling(100, min_periods=20).median().shift(1)
    day_open = df.groupby("day")["open"].transform("first")
    day_high = df.groupby("day")["high"].transform("max")
    daily_close = df.groupby("day")["close"].last()
    df["prev_close"] = daily_close.shift(1).reindex(df["day"]).values
    df["gap_pct"] = (day_open / df["prev_close"] - 1) * 100
    df["tod"] = df.index.hour * 60 + df.index.minute
    last_tod = df.groupby("day")["tod"].transform("max")
    df["is_last"] = df["tod"] >= last_tod - 5

    trades = []
    for d, g in df.groupby("day"):
        if len(g) < 20 or np.isnan(g["gap_pct"].iloc[0]):
            continue
        day_bars = g.reset_index()
        exit_px = day_bars["close"].iloc[-1]
        entry_specs = {}
        m_gap = -0.5 <= day_bars["gap_pct"].iloc[0] <= -0.2
        if m_gap:
            i = day_bars[(day_bars["tod"] >= 9 * 60 + 20)].index
            if len(i):
                entry_specs["gap_dip"] = i[0]
        rng_dz = day_bars["rng"] < day_bars["rng_med"]
        dip = day_bars["close"] <= g["open"].iloc[0] * 0.997
        m_dip = rng_dz & dip & (day_bars["tod"] >= 9 * 60 + 45) & (day_bars["tod"] <= 14 * 60 + 30)
        ii = day_bars[m_dip].index
        if len(ii):
            entry_specs["voldead_dip"] = ii[0]
        for tag, i in entry_specs.items():
            if i + 1 >= len(day_bars):
                continue
            entry_px = day_bars["open"].iloc[i + 1]
            bps = (exit_px / entry_px - 1) * 10000 - COST_BPS
            trades.append({"day": str(d), "tag": tag, "entry_bps": bps,
                           "year": pd.Timestamp(d).year})
    t = pd.DataFrame(trades)
    out = {"days": int(df.groupby("day").ngroups), "trades": len(t)}
    if len(t):
        for tag, gt in t.groupby("tag"):
            early = gt[gt["year"] <= 2020]["entry_bps"]
            late = gt[gt["year"] > 2020]["entry_bps"]
            out[tag] = {
                "n": len(gt),
                "gross_avg_bps": round(gt["entry_bps"].mean() + COST_BPS, 2),
                "net_avg_bps": round(gt["entry_bps"].mean(), 2),
                "wr": round((gt["entry_bps"] > 0).mean(), 3),
                "net_pre2021": round(early.mean(), 2) if len(early) else None,
                "net_2021p": round(late.mean(), 2) if len(late) else None,
                "n_pre2021": len(early),
                "n_2021p": len(late),
            }
        out["combined_net_avg_bps"] = round(t["entry_bps"].mean(), 2)
    return {name: out}


def main():
    res = {}
    for idx in ("nifty", "banknifty"):
        df = load_index(idx)
        res.update(backtest(df, idx))
    path = os.path.join(os.path.dirname(__file__), "data", "exp426_engine_port.json")
    with open(path, "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
    print("SAVED", path)


if __name__ == "__main__":
    main()
