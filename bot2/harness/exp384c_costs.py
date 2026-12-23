#!/usr/bin/env python3
"""exp384c: IC fantasy-removal round 2 - cost + stress-fill models.
Levels per condor:
  base:    corrected payoff only (exp384b)
  comm:    -$2.60 (4 legs x $0.65)
  stress:  shorts filled at bar LOW, longs at bar HIGH (worst minute fill) + comm
Output: harness/data/exp384c_costs.json
"""
import glob, gc, json, os, time
from collections import defaultdict
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
FLOWDIR = "/tmp/data_hunt/spy_opt_1m"
OUT = os.path.join(REPO, "harness/data/exp384c_costs.json")
ET = "America/New_York"
COMM = 2.60

ut = pd.read_parquet("/tmp/data_hunt/spy_eod_chains/spy/underlying_prices.parquet")
ut["date"] = ut["date"].astype(str)
spot_close = dict(zip(ut["date"], ut["close"]))
spot10 = {}
df10 = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
ts5 = pd.to_datetime(df10["timestamp"], utc=True).dt.tz_convert(ET)
df10.index = ts5
for d, g in df10.groupby(df10.index.date):
    g10 = g[(g.index.hour == 10) & (g.index.minute == 0)]
    if len(g10):
        spot10[str(d)] = float(g10["open"].iloc[0])

stats = defaultdict(lambda: {"n": 0, "pnl": 0.0, "wins": 0, "worst": 0.0})
yearly = defaultdict(lambda: defaultdict(float))
daily_best = defaultdict(dict)


def nearest(prem, right, target):
    cands = [k for (r, k) in prem if r == right]
    if not cands:
        return None, None
    k = min(cands, key=lambda x: abs(x - target))
    return k, prem[(right, k)]


def record(tag, di, pnl):
    st = stats[tag]
    st["n"] += 1
    st["pnl"] += pnl
    st["wins"] += 1 if pnl > 0 else 0
    st["worst"] = min(st["worst"], pnl)
    yearly[tag][di[:4]] += pnl
    if tag == "w10_995_stress":
        daily_best[tag][di] = daily_best[tag].get(di, 0.0) + pnl


def trade_day(di, rows, hh_tag):
    s_in = spot10.get(di)
    s_close = spot_close.get(di)
    if not s_in or not s_close:
        return
    prem, low_m, high_m, ts_m = {}, {}, {}, {}
    for r, k, c, lo, hi, ti in rows:
        key = (r, k)
        if key not in ts_m or ti > ts_m[key]:
            ts_m[key] = ti
            prem[key] = c
            low_m[key] = lo
            high_m[key] = hi
    for pct in (0.99, 0.995):
        pk, pm = nearest(prem, "P", round(s_in * pct, 0))
        ck, cm = nearest(prem, "C", round(s_in * pct, 0))
        if pk is None or ck is None:
            continue
        for wings in (5, 10):
            wput = [kk for (rr, kk) in prem if rr == "P" and kk < pk]
            wcall = [kk for (rr, kk) in prem if rr == "C" and kk > ck]
            if not wput or not wcall:
                continue
            wpk = min(wput, key=lambda x: abs(x - (pk - wings)))
            wck = min(wcall, key=lambda x: abs(x - (ck + wings)))
            wpm, wcm = prem[("P", wpk)], prem[("C", wck)]
            credit = pm + cm - wpm - wcm
            if credit <= 0.05:
                continue
            pay = credit
            if s_close < pk:
                pay -= (pk - s_close)
            if s_close > ck:
                pay -= (s_close - ck)
            if s_close < pk - wings:
                pay += (pk - wings) - s_close
            if s_close > ck + wings:
                pay += s_close - (ck + wings)
            stress_credit = (low_m[("P", pk)] + low_m[("C", ck)]
                             - high_m[("P", wpk)] - high_m[("C", wck)])
            wname = f"w{wings}_{str(pct)[2:]}"
            record(f"{wname}_h{hh_tag}_base", di, pay * 100)
            record(f"{wname}_h{hh_tag}_comm", di, pay * 100 - COMM)
            if stress_credit > 0.05:
                stress_pay = stress_credit
                if s_close < pk:
                    stress_pay -= (pk - s_close)
                if s_close > ck:
                    stress_pay -= (s_close - ck)
                if s_close < pk - wings:
                    stress_pay += (pk - wings) - s_close
                if s_close > ck + wings:
                    stress_pay += s_close - (ck + wings)
                record(f"{wname}_h{hh_tag}_stress", di, stress_pay * 100 - COMM)


def run_year(path, year):
    pf = pq.ParquetFile(path)
    entry_rows = defaultdict(list)
    for rg in range(pf.num_row_groups):
        tb = pf.read_row_group(rg, columns=["ts", "right", "strike", "close", "low", "high", "expiry"])
        ts_ny = pc.cast(tb.column("ts"), pa.timestamp("us", tz=ET))
        hour = pc.hour(ts_ny)
        minute = pc.minute(ts_ny)
        day = pc.strftime(ts_ny, format="%Y-%m-%d")
        exp = pc.strftime(tb.column("expiry"), format="%Y-%m-%d")
        tsv = pc.cast(ts_ny, pa.int64()).to_pylist()
        for hh in (10, 15):
            m = pc.and_(pc.and_(pc.equal(hour, hh), pc.equal(minute, 0)), pc.equal(exp, day))
            idx = np.nonzero(m.to_pylist())[0]
            if len(idx) == 0:
                continue
            t = tb.take(idx)
            d = day.take(idx).to_pylist()
            r = t.column("right").to_pylist()
            k = t.column("strike").to_pylist()
            c = t.column("close").to_pylist()
            lo = t.column("low").to_pylist()
            hi = t.column("high").to_pylist()
            ti = [tsv[i] for i in idx]
            for di, ri, ki, ci, loi, hii, tii in zip(d, r, k, c, lo, hi, ti):
                entry_rows[(di, hh)].append((ri, ki, ci, loi, hii, tii))
        del tb, ts_ny, hour, minute, day, exp, tsv
    for (di, hh), rows in sorted(entry_rows.items()):
        trade_day(di, rows, hh)
    del entry_rows
    gc.collect()


t0 = time.time()
for f in sorted(glob.glob(os.path.join(FLOWDIR, "*.parquet"))):
    y = os.path.basename(f).replace(".parquet", "")
    run_year(f, y)
    print(f"{y} {time.time()-t0:.0f}s", flush=True)

variants = {}
for k, v in stats.items():
    if v["n"] == 0:
        continue
    variants[k] = {"n": v["n"], "pnl": round(v["pnl"], 2),
                   "win_rate": round(100 * v["wins"] / v["n"], 1),
                   "avg": round(v["pnl"] / v["n"], 2), "worst": round(v["worst"], 2)}

best_yearly = {y: round(v, 2) for y, v in sorted(yearly["w10_995_h15_stress"].items())}
out = {"started": pd.Timestamp.utcnow().isoformat(),
       "note": "exp384c: fantasy-removal - comm $2.60/condor; stress-fill shorts@low longs@high + comm",
       "variants": variants,
       "w10_995_h15_stress_yearly": best_yearly,
       "w10_995_stress_daily": daily_best.get("w10_995_stress", {}),
       "wall_s": round(time.time() - t0, 1)}
with open(OUT, "w") as fh:
    json.dump(out, fh)
print("DONE", f"{time.time()-t0:.0f}s", flush=True)
