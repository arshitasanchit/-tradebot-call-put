#!/usr/bin/env python3
"""exp425: INDIA 10y honest scan — Nifty + BankNifty 1min (2015-2026) resampled to 5m.
Same pre-registered signals as exp424 60d scan, now with real history + era splits.
SCAN ONLY — not proof. Multiple-testing note applies."""
import json
import glob
import os

import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "data", "india_1min")


def load_sandeep(path, index_name):
    df = pd.read_csv(path)
    df["ts"] = pd.to_datetime(df["Date"] + " " + df["Time"], format="%d-%m-%Y %H:%M:%S")
    df = df[["ts", "Open", "High", "Low", "Close"]].rename(
        columns={"Open": "open", "High": "high", "Low": "low", "Close": "close"}
    )
    df["volume"] = 0.0
    df["source"] = "sandeepkapri"
    return df


def load_technov(path, index_name):
    df = pd.read_csv(path)
    df["ts"] = pd.to_datetime(df["Timestamp"])
    df = df[["ts", "Open", "High", "Low", "Close"]].rename(
        columns={"Open": "open", "High": "high", "Low": "low", "Close": "close"}
    )
    df["volume"] = 0.0
    df["source"] = "technovusin"
    return df


def load_index(index_name):
    parts = []
    san = glob.glob(os.path.join(BASE, f"{index_name.lower()}_1min_*_sandeepkapri.csv"))
    for p in san:
        d = load_sandeep(p, index_name)
        parts.append(d[d["ts"] < "2024-04-01"])
    pat = "NIFTY50_1min_*.csv" if index_name == "nifty" else "BANKNIFTY_1min_*.csv"
    for p in sorted(glob.glob(os.path.join(BASE, pat))):
        name = os.path.basename(p)
        if "sandeepkapri" in name:
            continue
        d = load_technov(p, index_name)
        parts.append(d[d["ts"] >= "2024-04-01"])
    df = pd.concat(parts).sort_values("ts").drop_duplicates("ts").reset_index(drop=True)
    df = df.set_index("ts")
    o = df["open"].resample("5min", label="left", closed="left").first()
    h = df["high"].resample("5min", label="left", closed="left").max()
    l = df["low"].resample("5min", label="left", closed="left").min()
    c = df["close"].resample("5min", label="left", closed="left").last()
    out = pd.DataFrame({"open": o, "high": h, "low": l, "close": c}).dropna()
    return out


def scan(df, name):
    df = df.copy()
    df["ret_bps"] = df["close"].pct_change() * 10000
    df["absret"] = df["ret_bps"].abs()
    df["base"] = df["absret"].rolling(100, min_periods=20).median().shift(1)
    df["rsi2"] = None
    delta = df["close"].diff()
    up = delta.clip(lower=0).rolling(2).mean()
    dn = (-delta.clip(upper=0)).rolling(2).mean()
    rs = up / dn.replace(0, np.nan)
    df["rsi2"] = 100 - 100 / (1 + rs)

    df["day"] = df.index.date
    day_open = df.groupby("day")["open"].transform("first")
    prev_close = df.groupby("day")["close"].transform("last").shift(1)
    # proper prev-day close for gap: last close of previous day
    daily_close = df.groupby("day")["close"].last()
    df["prev_day_close"] = daily_close.shift(1).reindex(df["day"]).values
    df["gap_pct"] = (day_open / df["prev_day_close"] - 1) * 100

    out = {"bars_5m": len(df), "start": str(df.index[0]), "end": str(df.index[-1])}
    next_ret = df["ret_bps"].shift(-1)
    for mult in (3.0, 2.0, 1.5):
        mask = (df["absret"] > mult * df["base"]) & (df["ret_bps"] < 0)
        sig = next_ret[mask].dropna()
        out[f"S1_{mult}x"] = {
            "n": len(sig),
            "avg_bps": round(sig.mean(), 2) if len(sig) else None,
            "wr": round((sig > 0).mean(), 3) if len(sig) else None,
        }
    sig3 = next_ret[df["rsi2"] < 10].dropna()
    out["S3_rsi2lt10"] = {
        "n": len(sig3),
        "avg_bps": round(sig3.mean(), 2),
        "wr": round((sig3 > 0).mean(), 3),
        "avg_pre2020": round(sig3[sig3.index < "2020-01-01"].mean(), 2),
        "avg_2020p": round(sig3[sig3.index >= "2020-01-01"].mean(), 2),
    }
    baseline = df["ret_bps"].dropna()
    out["baseline_all"] = {"avg_bps": round(baseline.mean(), 3), "wr": round((baseline > 0).mean(), 3)}
    # S4: gap-down >=0.3% fade open->close (daily, from 5m closes)
    fades = []
    for d, g in df.groupby("day")["gap_pct"].first().dropna().items():
        if g <= -0.3:
            day = df[df["day"] == d]
            fades.append((day["close"].iloc[-1] / day["open"].iloc[0] - 1) * 10000)
    out["S4_gapfade"] = {
        "n": len(fades),
        "avg_bps": round(float(np.mean(fades)), 2) if fades else None,
        "wr": round(float(np.mean([f > 0 for f in fades])), 3) if fades else None,
    }
    return {name: out}


def main():
    res = {}
    for idx in ("nifty", "banknifty"):
        df = load_index(idx)
        res.update(scan(df, idx))
    path = os.path.join(os.path.dirname(__file__), "data", "exp425_india_10y_scan.json")
    with open(path, "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
    print("SAVED", path)


if __name__ == "__main__":
    main()
