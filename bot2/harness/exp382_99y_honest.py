#!/usr/bin/env python3
"""exp382: HONEST 77-year ladder test (user: "100 saal ka data, fantasy nikaal ke,
with/without IC, bot+IC dono").

Honest ladder (fantasy = ZERO at every rung - no synthetic premiums):
  R1 1950-2026 (77y): SPX daily spot strategies (asli Yahoo daily, 19,362 bars)
      - options premiums exist nahi the pre-1973/1993 - to IC yahan FROZEN, FAKE NAHI
      - B&H + 9 spot strategies (exp378 suite) + era-split
  R2 2008-2026 (18y): SPY EOD chains ASLI mark prices -> 1-day-hold short IC
      (delta-10 strikes, wings $5) - real premiums, no 0DTE pre-2022 but honest
  R3 2014-2026 (12y): 0DTE 1m IC - exp379 (already done, referenced)
  R4 2016-2026 (10y): bot exp366 + hybrid exp381 (already done, referenced)

Output: harness/data/exp382_99y_honest.json
"""
import gc
import glob
import json
import os
import time
from collections import defaultdict

import pandas as pd
import numpy as np

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
OUT = os.path.join(REPO, "harness/data/exp382_99y_honest.json")
FEE = 0.0002

# ---------- R1: 77y spot ----------

def load_spx():
    d = json.load(open("/tmp/spx_100y.json"))
    r = d["chart"]["result"][0]
    ts = r["timestamp"]
    q = r["indicators"]["quote"][0]
    df = pd.DataFrame({
        "date": pd.to_datetime([pd.Timestamp(t, unit="s") for t in ts], utc=True).tz_convert("America/New_York").normalize().tz_localize(None),
        "open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"],
    }).dropna()
    df = df[~df["date"].duplicated()].set_index("date")
    return df.sort_index()

def sma(s, n): return s.rolling(n).mean()
def ema(s, n): return s.ewm(span=n, adjust=False).mean()

def rsi(close, n=14):
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)

def bt(close, pos):
    ret = close.pct_change().fillna(0.0)
    shifted = pos.shift(1).fillna(0.0)
    cash = 10_000.0
    prev = 0.0
    n_tr = 0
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
        cash = eq if False else cash
        peak = max(peak, eq)
        dd = min(dd, eq / peak - 1)
        if p != prev:
            n_tr += 1
            prev = p
    return {"final": round(eq, 2), "trades": n_tr, "dd_pct": round(dd * 100, 1)}

def strat_suite(df):
    c = df["close"]
    out = {}
    out["S0_buy_hold"] = bt(c, pd.Series(1.0, index=df.index))
    out["RSI_30_70"] = bt(c, (lambda r: pd.Series(np.where(r < 30, 1.0, np.where(r > 70, 0.0, np.nan)), index=df.index).ffill().fillna(0.0))(rsi(c)))
    out["MACD_12_26"] = bt(c, (ema(c, 12) >= ema(c, 26)).astype(float))
    med = (df["high"] + df["low"]) / 2
    out["AwesomeOsc"] = bt(c, (sma(med, 5) - sma(med, 34) > 0).astype(float))
    mid = sma(c, 20); sd = c.rolling(20).std()
    out["BollingerBreak"] = bt(c, (c > mid + 2 * sd).astype(float))
    out["DualThrust"] = bt(c, _dual(df))
    return out

def _dual(df, n=4, k1=0.4, k2=0.4):
    hh = df["high"].rolling(n).max(); lc = df["close"].rolling(n).min()
    hc = df["close"].rolling(n).max(); ll = df["low"].rolling(n).min()
    rng = pd.concat([hh - lc, hc - ll], axis=1).max(axis=1)
    pos = pd.Series(np.nan, index=df.index)
    pos[df["close"] > df["open"] + k1 * rng] = 1.0
    pos[df["close"] < df["open"] - k2 * rng] = 0.0
    return pos.ffill().fillna(0.0)

def era_split(df, suite_fns):
    eras = [("1927-1949", "1927-01-01", "1949-12-31"),
            ("1950-1972", "1950-01-01", "1972-12-31"),
            ("1973-1999", "1973-01-01", "1999-12-31"),
            ("2000-2015", "2000-01-01", "2015-12-31"),
            ("2016-2026", "2016-01-01", "2026-12-31")]
    res = {}
    for name, a, b in eras:
        sub = df.loc[a:b]
        if len(sub) < 100:
            continue
        r = {}
        for fname, fn in suite_fns:
            try:
                r[fname] = bt(sub["close"], fn(sub))
            except Exception as e:
                r[fname] = {"error": repr(e)}
        res[name] = r
    return res

# ---------- R2: 18y real-premium IC from EOD chains ----------

def run_eod_ic():
    """Asli EOD marks: har trading day t pe nearest expiry (>= t+1) ke delta-10
    put/call becho, $5 wings (SAME expiry), expiry ke close spot pe settle."""
    CH = "/tmp/data_hunt/spy_eod_chains/spy"
    ut = pd.read_parquet(os.path.join(CH, "underlying_prices.parquet"))
    spotmap = dict(zip(ut["date"].astype(str), ut["close"]))
    files = sorted(glob.glob(os.path.join(CH, "options_*.parquet")))
    daily = []
    for f in files:
        t0 = time.time()
        df = pd.read_parquet(f, columns=["date", "expiration", "strike", "type",
                                         "mark", "delta", "volume"])
        df = df[(df["mark"] > 0) & df["delta"].notna()]
        df["date"] = df["date"].astype(str)
        df["expiration"] = df["expiration"].astype(str)
        for day, g in df.groupby("date"):
            exps = sorted(set(g["expiration"]) - {day})
            exps = [e for e in exps if e >= day and e in spotmap]
            if not exps:
                continue
            exp = exps[0]
            ge = g[g["expiration"] == exp]
            puts = ge[ge["type"] == "put"]
            calls = ge[ge["type"] == "call"]
            if len(puts) == 0 or len(calls) == 0:
                continue
            pp = puts.iloc[(puts["delta"].abs() - 0.10).abs().argsort()[:1]]
            cc = calls.iloc[(calls["delta"] - 0.10).abs().argsort()[:1]]
            pk, pm = float(pp["strike"].iloc[0]), float(pp["mark"].iloc[0])
            ck, cm = float(cc["strike"].iloc[0]), float(cc["mark"].iloc[0])
            wput = puts[puts["strike"] == pk - 5]
            wcall = calls[calls["strike"] == ck + 5]
            if len(wput) == 0 or len(wcall) == 0:
                continue
            wp = float(wput["mark"].iloc[0])
            wc = float(wcall["mark"].iloc[0])
            credit = pm + cm - wp - wc
            if credit <= 0.15:
                continue
            s_exp = spotmap[exp]
            pay = ((pm - max(pk - s_exp, 0.0) - wp) + (cm - max(s_exp - ck, 0.0) - wc)) * 100
            daily.append({"date": day, "expiry": exp, "pnl": round(pay, 2)})
        del df
        gc.collect()
        print(f"eod {os.path.basename(f)} {time.time()-t0:.0f}s days={len(daily)}", flush=True)
    return daily

def series_stats(vals):
    vals = list(vals)
    if not vals:
        return {}
    eq = peak = 0.0
    dd = 0.0
    for v in vals:
        eq += v
        peak = max(peak, eq)
        dd = min(dd, eq - peak)
    sd = np.std(vals)
    sh = (np.mean(vals) / sd) * (252 ** 0.5) if sd else 0
    return {"net": round(sum(vals), 2), "n": len(vals), "dd": round(dd, 2),
            "sharpe_daily": round(sh, 2),
            "win_pct": round(sum(1 for v in vals if v > 0) / len(vals) * 100, 1)}

def main():
    t0 = time.time()
    out = {"started": time.strftime("%Y-%m-%d %H:%M:%S"),
           "note": "honest ladder - fantasy ZERO; IC sirf jahan asli options premiums hain"}

    df = load_spx()
    out["R1_spot"] = {"bars": len(df), "range": [str(df.index[0]), str(df.index[-1])]}
    fns = [("S0_bh", lambda d: pd.Series(1.0, index=d.index)),
           ("RSI_30_70", lambda d: pd.Series(np.where(rsi(d["close"]) < 30, 1.0, np.where(rsi(d["close"]) > 70, 0.0, np.nan)), index=d.index).ffill().fillna(0.0)),
           ("MACD", lambda d: (ema(d["close"], 12) >= ema(d["close"], 26)).astype(float)),
           ("AwesomeOsc", lambda d: ((sma((d["high"] + d["low"]) / 2, 5) - sma((d["high"] + d["low"]) / 2, 34)) > 0).astype(float)),
           ("BollingerBreak", lambda d: (d["close"] > sma(d["close"], 20) + 2 * d["close"].rolling(20).std()).astype(float)),
           ("DualThrust", _dual)]
    out["R1_spot"]["full_77y"] = strat_suite(df)
    print("R1 full done", flush=True)
    out["R1_spot"]["eras"] = era_split(df, fns)
    print("R1 eras done", flush=True)

    daily = run_eod_ic()
    vals = [d["pnl"] for d in daily]
    out["R2_eod_ic_18y"] = {"data": "SPY EOD chains asli marks, delta-10 strikes, $5 wings, 1-day hold",
                            "stats": series_stats(vals)}
    eras = defaultdict(list)
    for d in daily:
        eras[d["date"][:4]].append(d["pnl"])
    out["R2_eod_ic_18y"]["per_year"] = {y: round(sum(v), 2) for y, v in sorted(eras.items())}
    print("R2 done", flush=True)

    out["R3_0dte_1m_ref"] = "exp379: IC 1%w5 +$335,951 / 3,289t / dd -$1,460 (real 1m premiums)"
    out["R4_bot_ref"] = "exp366: STRAD1_COMBO +$17,057 / dd -2,819; exp381: H2 stacked $353,008"

    out["wall_s"] = round(time.time() - t0, 1)
    json.dump(out, open(OUT, "w"), indent=1)
    print("WROTE", OUT, flush=True)
    print(json.dumps(out["R1_spot"]["full_77y"], indent=1), flush=True)
    print(json.dumps(out["R2_eod_ic_18y"]["stats"], indent=1), flush=True)
    print(json.dumps(out["R2_eod_ic_18y"]["per_year"], indent=1), flush=True)

if __name__ == "__main__":
    main()
