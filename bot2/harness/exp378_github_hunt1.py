#!/usr/bin/env python3
"""exp378: GitHub hunt round-1 backtests (user: "github pe aur strategies dhundo, sab test karo").

Sources (cloned /tmp/hunt378):
  je-suis-tm/quant-trading (11.5k stars) -> 8 daily strategies ported long/flat
  joshyattridge/smart-money-concepts (2.3k stars) -> FVG + BOS signals on 5m
  London Breakout (je-suis-tm) -> SPY opening-range breakout on 5m (US-session adaptation)

Data: /tmp/spy_daily_30y.csv (1996-2026, 7,791 bars); 5m = harness/data/spy_10y_5m.csv
Normalize: $10k, long/flat, fee 0.02% per switch, next-bar execution.
Output: harness/data/exp378_github_hunt1.json
"""
import json
import math
import os
import time

import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
OUT = os.path.join(REPO, "harness/data/exp378_github_hunt1.json")
FEE = 0.0002

def load_daily():
    df = pd.read_csv("/tmp/spy_daily_30y.csv", parse_dates=["Date"]).set_index("Date")
    return df.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]]

def bt(close, pos, name):
    """pos: Series of desired position (0/1) known at bar t close; trade at t+1 open->close approx."""
    ret = close.pct_change().fillna(0.0)
    shifted = pos.shift(1).fillna(0.0)
    strat = (1 + FEE) ** 0  # placeholder
    cash = 10_000.0
    prev = 0.0
    n_tr = 0
    for r, p in zip(ret.values, shifted.values):
        if p != prev:
            cash *= (1 - FEE)
            n_tr += 1
            prev = p
        if prev:
            cash *= (1 + r)
    eq = 10_000.0
    peak = eq
    dd = 0.0
    cur = 0.0
    for r, p in zip(ret.values, shifted.values):
        if p != cur:
            eq *= (1 - FEE)
            cur = p
        if cur:
            eq *= (1 + r)
        peak = max(peak, eq)
        dd = min(dd, eq / peak - 1)
    return {"final": round(cash, 2), "trades": n_tr, "dd": round(dd * 100, 1)}

def sma(s, n):
    return s.rolling(n).mean()

def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()

def rsi(close, n=14):
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)

# ---- strategies (long/flat ports) ----

def s_macd(df):
    pos = (ema(df["close"], 12) >= ema(df["close"], 26)).astype(float)
    return pos

def s_awesome(df):
    med = (df["high"] + df["low"]) / 2
    ao = sma(med, 5) - sma(med, 34)
    pos = (ao > 0).astype(float)
    return pos

def s_sar(df):
    hl = df["high"].combine(df["low"], max).combine(df["low"], max)
    n = len(df)
    sar = np.zeros(n)
    trend = 1
    ep = df["high"].iloc[0]
    sar[0] = df["low"].iloc[0]
    af = 0.02
    hi = df["high"].values
    lo = df["low"].values
    for i in range(1, n):
        sar[i] = sar[i - 1] + af * (ep - sar[i - 1])
        if trend == 1:
            if lo[i] < sar[i]:
                trend = -1
                sar[i] = ep
                ep = lo[i]
                af = 0.02
            else:
                if hi[i] > ep:
                    ep = hi[i]
                    af = min(af + 0.02, 0.2)
        else:
            if hi[i] > sar[i]:
                trend = 1
                sar[i] = ep
                ep = hi[i]
                af = 0.02
            else:
                if lo[i] < ep:
                    ep = lo[i]
                    af = min(af + 0.02, 0.2)
    return pd.Series((sar < df["close"].values).astype(float), index=df.index)

def s_rsi(df):
    r = rsi(df["close"])
    pos = pd.Series(0.0, index=df.index)
    pos[r < 30] = 1.0
    pos[r > 70] = 0.0
    pos = pos.replace(0.0, np.nan).ffill().fillna(0.0)
    pos[r > 70] = 0.0
    return pos

def s_heikin(df):
    ha_c = (df["open"] + df["high"] + df["low"] + df["close"]) / 4
    ha_o = ha_c.copy()
    ha_o.iloc[0] = (df["open"].iloc[0] + df["close"].iloc[0]) / 2
    for i in range(1, len(df)):
        ha_o.iloc[i] = (ha_o.iloc[i - 1] + ha_c.iloc[i - 1]) / 2
    body = (ha_c - ha_o).abs()
    rng = (df["high"] - df["low"]).replace(0, np.nan)
    long_cond = (ha_c > ha_o) & (body / rng > 0.8) & (ha_c > ha_c.shift(1))
    pos = long_cond.astype(float).replace(0.0, np.nan)
    exit_cond = (ha_c < ha_o) & (body / rng > 0.8)
    pos[exit_cond] = 0.0
    return pos.ffill().fillna(0.0)

def s_shooting_star(df, hold=7):
    rng = (df["high"] - df["low"]).replace(0, np.nan)
    body = (df["close"] - df["open"]).abs()
    upper = df["high"] - df[["open", "close"]].max(axis=1)
    star = (upper / rng > 0.6) & (body / rng < 0.3)
    pos = pd.Series(1.0, index=df.index)
    last_star = star[star].index
    pos.loc[last_star] = 0.0
    for dt in last_star:
        i = df.index.get_loc(dt)
        pos.iloc[i:i + hold] = 0.0
    return pos

def s_bb_w(df, n=20, k=2.0):
    mid = sma(df["close"], n)
    sd = df["close"].rolling(n).std()
    upper = mid + k * sd
    lower = mid - k * sd
    pos = (df["close"] > upper).astype(float)
    return pos

def s_dual_thrust(df, n=4, k1=0.4, k2=0.4):
    hh = df["high"].rolling(n).max()
    lc = df["close"].rolling(n).min()
    hc = df["close"].rolling(n).max()
    ll = df["low"].rolling(n).min()
    rng = pd.concat([hh - lc, hc - ll], axis=1).max(axis=1)
    pos = pd.Series(0.0, index=df.index)
    pos[df["close"] > df["open"] + k1 * rng] = 1.0
    pos[df["close"] < df["open"] - k2 * rng] = 0.0
    return pos.replace(0.0, np.nan).ffill().fillna(0.0)

def s_bb_double_bottom(df, n=20, k=2.0, look=75):
    mid = sma(df["close"], n)
    sd = df["close"].rolling(n).std()
    upper = mid + k * sd
    roll_min = df["low"].rolling(look)
    # simplified double-bottom: two lows within 1% of rolling min in window, then breakout
    near_min = df["low"] <= roll_min.min() * 1.01
    dbl = near_min.rolling(look).sum() >= 2
    pos = ((df["close"] > upper) & dbl).astype(float)
    return pos

# ---- 5m part ----

def load_5m():
    df = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
    ts = pd.to_datetime(df["timestamp"], utc=True).dt.tz_convert("America/New_York")
    df.index = ts
    df = df.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]]
    return df

def s_orb_5m(df, ob_min=30):
    """London Breakout adapted: 09:30-10:00 ET opening range; long on breakout, exit 15:55."""
    d = df.copy()
    d["date"] = d.index.date
    d["t"] = d.index.hour * 60 + d.index.minute
    ob = d[(d["t"] >= 570) & (d["t"] < 570 + ob_min)].groupby("date").agg(
        hi=("high", "max"), lo=("low", "min"))
    pos = pd.Series(0.0, index=d.index)
    dates = d["date"].values
    ts_ = d["t"].values
    closes = d["close"].values
    hi_map = ob["hi"].to_dict()
    lo_map = ob["lo"].to_dict()
    cur = 0.0
    last_d = None
    for i in range(len(d)):
        dt = dates[i]
        if dt != last_d:
            cur = 0.0
            last_d = dt
            hi = hi_map.get(dt)
            lo = lo_map.get(dt)
        if hi is None or np.isnan(hi):
            continue
        if ts_[i] >= 570 + ob_min:
            if cur == 0.0 and closes[i] > hi:
                cur = 1.0
            elif cur == 1.0 and closes[i] < lo:
                cur = 0.0
            if ts_[i] >= 955:
                cur = 0.0
        pos.iloc[i] = cur
    return pos

def s_smc_fvg_5m(df):
    """Fair Value Gap: 3-candle gap; long when bullish FVG forms and price above, exit on bearish FVG."""
    c = df["close"]
    bull = (df["low"].shift(1) > df["high"].shift(2 + 1 - 3 + 1)).astype(float)  # placeholder fixed below
    # proper FVG: low(t) > high(t-2) => gap between candle1 high and candle3 low
    bull = (df["low"] > df["high"].shift(2)).astype(float)
    bear = (df["high"] < df["low"].shift(2)).astype(float)
    pos = pd.Series(0.0, index=df.index)
    pos[bull == 1] = 1.0
    pos[bear == 1] = 0.0
    return pos.ffill().fillna(0.0)

def main():
    t0 = time.time()
    out = {"started": time.strftime("%Y-%m-%d %H:%M:%S"),
           "note": "je-suis-tm quant-trading ports + SMC FVG + ORB; $10k long/flat fee 0.02%"}
    df = load_daily()
    out["daily_bars"] = len(df)
    out["daily_range"] = [str(df.index[0].date()), str(df.index[-1].date())]
    res = {}
    res["S0_buy_hold_30y"] = bt(df["close"], pd.Series(1.0, index=df.index), "bh")
    for name, fn in [
        ("MACD_12_26", s_macd), ("AwesomeOsc_5_34", s_awesome), ("ParabolicSAR", s_sar),
        ("RSI_30_70", s_rsi), ("HeikinAshi_bull", s_heikin), ("ShootingStar_exit7d", s_shooting_star),
        ("BollingerBreak_k2", s_bb_w), ("DualThrust_daily", s_dual_thrust),
        ("BB_DoubleBottom", s_bb_double_bottom),
    ]:
        try:
            pos = fn(df)
            res[name] = bt(df["close"], pos, name)
        except Exception as e:
            res[name] = {"error": repr(e)}
        print(name, res[name], flush=True)

    try:
        d5 = load_5m()
        out["m5_bars"] = len(d5)
        out["m5_range"] = [str(d5.index[0]), str(d5.index[-1])]
        ret5 = d5["close"].pct_change().fillna(0.0)
        for name, pos in [("ORB_30m_breakout", s_orb_5m(d5)), ("SMC_FVG_3candle", s_smc_fvg_5m(d5))]:
            shifted = pos.shift(1).fillna(0.0)
            cash = 10_000.0
            prev = 0.0
            n_tr = 0
            for r, p in zip(ret5.values, shifted.values):
                if p != prev:
                    cash *= (1 - FEE)
                    n_tr += 1
                    prev = p
                if prev:
                    cash *= (1 + r)
            res[name] = {"final": round(cash, 2), "trades": n_tr}
            print(name, res[name], flush=True)
    except Exception as e:
        res["m5_error"] = repr(e)

    out["strategies"] = res
    out["wall_s"] = round(time.time() - t0, 1)
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=2)
    print("WROTE", OUT, flush=True)

if __name__ == "__main__":
    main()
