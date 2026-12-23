#!/usr/bin/env python3
"""exp379: REAL 0DTE iron condor / strangle backtest on SPY 1-min options 2014-2025
(inspired by kniyer/spx0dte-strategies 10-delta condor; tested on REAL premiums, not BS sim).

Entry 10:00 ET (and 15:00 variant): sell put ~1% OTM, sell call ~1% OTM.
  - strangle: naked, payoff at close (spot from 5m csv)
  - iron condor: $5 wings (long put K-5, long call K+5)
Premium = 1m bar close at entry minute (honest: no bid/ask spread in dataset -> mid unavailable,
close used; real fills would be worse by the spread).
Output: harness/data/exp379_0dte_ic_real.json
"""
import glob
import gc
import json
import os
import time
from collections import defaultdict

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
FLOWDIR = "/tmp/data_hunt/spy_opt_1m"
FIVEM = os.path.join(REPO, "harness/data/spy_10y_5m.csv")
OUT = os.path.join(REPO, "harness/data/exp379_0dte_ic_real.json")
ET = "America/New_York"

def spot_map():
    import pandas as pd
    df = pd.read_csv(FIVEM)
    ts = pd.to_datetime(df["timestamp"], utc=True).dt.tz_convert(ET)
    df.index = ts
    out10, outcl = {}, {}
    for d, g in df.groupby(df.index.date):
        g10 = g[(g.index.hour == 10) & (g.index.minute == 0)]
        gcl = g[(g.index.hour == 15) & (g.index.minute >= 55)]
        g15 = g[(g.index.hour == 15) & (g.index.minute == 0)]
        if len(g10):
            out10[str(d)] = float(g10["open"].iloc[0])
        if len(gcl):
            outcl[str(d)] = float(gcl["close"].iloc[-1])
        if len(g15):
            out15 = float(g15["open"].iloc[0])
            out15_map[str(d)] = out15
    return out10, outcl

out15_map = {}

def spot_map_full():
    global out15_map
    import pandas as pd
    df = pd.read_csv(FIVEM)
    ts = pd.to_datetime(df["timestamp"], utc=True).dt.tz_convert(ET)
    df.index = ts
    out10, outcl = {}, {}
    for d, g in df.groupby(df.index.date):
        g10 = g[(g.index.hour == 10) & (g.index.minute == 0)]
        gcl = g[(g.index.hour == 15) & (g.index.minute >= 55)]
        g15 = g[(g.index.hour == 15) & (g.index.minute == 0)]
        if len(g10):
            out10[str(d)] = float(g10["open"].iloc[0])
        if len(gcl):
            outcl[str(d)] = float(gcl["close"].iloc[-1])
        if len(g15):
            out15_map[str(d)] = float(g15["open"].iloc[0])
    return out10, outcl

def nearest(prem_map, right, target_k):
    cands = [k for (r, k) in prem_map if r == right]
    if not cands:
        return None, None
    k = min(cands, key=lambda x: abs(x - target_k))
    return k, prem_map[(right, k)]

def run_year(path, spot10, spot_close):
    """returns list of (date, strat, pnl_per_unit_credit_basis). We compute per-day outcomes."""
    pf = pq.ParquetFile(path)
    entry_rows = defaultdict(list)  # date -> [(right, strike, close)]
    for rg in range(pf.num_row_groups):
        tb = pf.read_row_group(rg, columns=["ts", "right", "strike", "close", "expiry"])
        ts = tb.column("ts")
        ts_ny = pc.cast(ts, pa.timestamp("us", tz=ET))
        hour = pc.hour(ts_ny)
        minute = pc.minute(ts_ny)
        day = pc.strftime(ts_ny, format="%Y-%m-%d")
        exp = pc.strftime(tb.column("expiry"), format="%Y-%m-%d")
        mask10 = pc.and_(pc.equal(hour, 10), pc.equal(minute, 0))
        mask10 = pc.and_(mask10, pc.equal(exp, day))
        mask15 = pc.and_(pc.equal(hour, 15), pc.equal(minute, 0))
        mask15 = pc.and_(mask15, pc.equal(exp, day))
        for mask, tag in ((mask10, 10), (mask15, 15)):
            idx = np_nonzero(mask)
            if len(idx) == 0:
                continue
            t = tb.take(idx)
            d = day.take(idx).to_pylist()
            r = t.column("right").to_pylist()
            k = t.column("strike").to_pylist()
            c = t.column("close").to_pylist()
            tsv = pc.cast(ts_ny.take(idx), pa.int64()).to_pylist()
            for di, ri, ki, ci, ti in zip(d, r, k, c, tsv):
                entry_rows[(di, tag)].append((ri, ki, ci, ti))
        del tb
    return entry_rows

def np_nonzero(mask):
    import numpy as np
    return np.nonzero(mask.to_pylist())[0]

def main():
    t0 = time.time()
    spot10, spot_close = spot_map_full()
    stats = defaultdict(lambda: {"n": 0, "pnl": 0.0, "wins": 0, "worst": 0.0, "max_gain": 0.0})
    daily_pnl = defaultdict(float)
    files = sorted(glob.glob(os.path.join(FLOWDIR, "*.parquet")))
    print(f"{len(files)} files", flush=True)
    for f in files:
        tt = time.time()
        entries = run_year(f, spot10, spot_close)
        for (d, tag), rows in entries.items():
            yr = d[:4]
            s10 = spot10.get(d)
            scl = spot_close.get(d)
            if not s10 or not scl:
                continue
            prem_ts = {}
            prem = {}
            for r, k, c, ti in rows:
                key = (r, k)
                if key not in prem_ts or ti > prem_ts[key]:
                    prem_ts[key] = ti
                    prem[key] = c
            for pct, wings, etag in ((0.99, 0, "strangle_1pct"), (0.995, 0, "strangle_half"),
                                     (0.99, 5, "ic_1pct_w5"), (0.995, 5, "ic_half_w5")):
                put_k, put_p = nearest(prem, "P", round(s10 * pct, 0))
                call_k, call_p = nearest(prem, "C", round(s10 * pct, 0))
                if put_k is None or call_k is None or put_p is None or call_p is None:
                    continue
                credit = put_p + call_p
                if credit <= 0.05:
                    continue
                # payoff at close
                pay = 0.0
                if scl < put_k:
                    pay -= (put_k - scl)
                if scl > call_k:
                    pay -= (scl - call_k)
                if wings:
                    if scl < put_k - wings:
                        pay += (put_k - wings) - scl
                    if scl > call_k + wings:
                        pay += scl - (call_k + wings)
                pnl = credit + pay
                st = stats[f"{etag}_{yr}"]
                st["n"] += 1
                st["pnl"] += pnl * 100  # 1 contract = 100 shares
                st["wins"] += 1 if pnl > 0 else 0
                st["worst"] = min(st["worst"], pnl * 100)
                st["max_gain"] = max(st["max_gain"], pnl * 100)
                if etag == "ic_1pct_w5":
                    daily_pnl[d] += pnl * 100
        print(f"{os.path.basename(f)} {time.time()-tt:.0f}s days={sum(1 for k in entries if k[1]==10)}", flush=True)
        del entries
        gc.collect()
    agg = defaultdict(lambda: {"n": 0, "pnl": 0.0, "wins": 0, "worst": 0.0, "max_gain": 0.0})
    for k, v in stats.items():
        fam = k.rsplit("_", 1)[0]
        a = agg[fam]
        a["n"] += v["n"]
        a["pnl"] += v["pnl"]
        a["wins"] += v["wins"]
        a["worst"] = min(a["worst"], v["worst"])
        a["max_gain"] = max(a["max_gain"], v["max_gain"])
    out = {"started": time.strftime("%Y-%m-%d %H:%M:%S"),
           "note": "REAL 1m premiums 0DTE-only, last-trade close (no spread data - honest caveat), payoff at SPY close, entries 10:00+15:00 mixed, 1 contract P&L $",
           "entry_1000": {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in agg.items()},
           "per_year": {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in stats.items()},
           "wall_s": round(time.time() - t0, 1)}
    ser = {k: round(v, 2) for k, v in sorted(daily_pnl.items())}
    eq = 0.0
    peak = 0.0
    dd = 0.0
    for v in ser.values():
        eq += v
        peak = max(peak, eq)
        dd = min(dd, eq - peak)
    pnl_list = list(ser.values())
    import statistics as _st
    sharpe = (_st.mean(pnl_list) / _st.pstdev(pnl_list)) * (252 ** 0.5) if _st.pstdev(pnl_list) else 0
    out["daily_pnl"] = ser
    out["cum_dd"] = round(dd, 2)
    out["sharpe_daily"] = round(sharpe, 2)
    out["days"] = len(ser)
    print(f"IC 1%w5: cum_dd={dd:,.0f} sharpe={sharpe:.2f} days={len(ser)}", flush=True)
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=2)
    print("WROTE", OUT, flush=True)
    for k, v in sorted(out["entry_1000"].items()):
        wr = v["wins"] / v["n"] * 100 if v["n"] else 0
        print(f"{k:18s} n={v['n']:5d} P&L=${v['pnl']:>10,.0f} WR={wr:.1f}% worst=${v['worst']:,.0f}", flush=True)

if __name__ == "__main__":
    main()
