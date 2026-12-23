#!/usr/bin/env python3
"""exp384b: corrected IC ladder (wing cost INCLUDED - exp379 bug fixed).
Same proven mask/entry logic as exp384 v2, plus per-day pnl dump per variant
so exp381 hybrid can be recomputed honestly.
Output: harness/data/exp384b_corrected.json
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
OUT = os.path.join(REPO, "harness/data/exp384b_corrected.json")
ET = "America/New_York"

vix = pd.read_csv(os.path.join(REPO, "harness/data/vix_daily_1996_2026_yahoo.csv.gz"))
vix.columns = [c.lower() for c in vix.columns]
vcol = "adj close" if "adj close" in vix.columns else "close"
vix["date"] = pd.to_datetime(vix["date"]).dt.strftime("%Y-%m-%d")
vix = vix.sort_values("date").reset_index(drop=True)
vmap = dict(zip(vix["date"], vix[vcol].shift(1)))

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
daily = defaultdict(dict)


def nearest(prem, right, target):
    cands = [k for (r, k) in prem if r == right]
    if not cands:
        return None, None
    k = min(cands, key=lambda x: abs(x - target))
    return k, prem[(right, k)]


def record(tag, d, pnl):
    st = stats[tag]
    st["n"] += 1
    p = pnl * 100
    st["pnl"] += p
    st["wins"] += 1 if p > 0 else 0
    st["worst"] = min(st["worst"], p)
    daily[tag][d] = daily[tag].get(d, 0.0) + p


def trade_day(di, rows, hh_tag):
    s_in = spot10.get(di)
    s_close = spot_close.get(di)
    if not s_in or not s_close:
        return
    prem_ts, prem = {}, {}
    for r, k, c, ti in rows:
        key = (r, k)
        if key not in prem_ts or ti > prem_ts[key]:
            prem_ts[key] = ti
            prem[key] = c
    v = vmap.get(di)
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
            wpm = prem[("P", wpk)]
            wcm = prem[("C", wck)]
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
            wname = f"w{wings}_{str(pct)[2:]}"
            record(f"{wname}_h{hh_tag}", di, pay)
            if v is not None:
                if v <= 30:
                    record(f"vix30skip_{wname}_h{hh_tag}", di, pay)
                if v <= 25:
                    record(f"vix25skip_{wname}_h{hh_tag}", di, pay)


def run_year(path):
    pf = pq.ParquetFile(path)
    entry_rows = defaultdict(list)
    for rg in range(pf.num_row_groups):
        tb = pf.read_row_group(rg, columns=["ts", "right", "strike", "close", "expiry"])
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
            ti = [tsv[i] for i in idx]
            for di, ri, ki, ci, tii in zip(d, r, k, c, ti):
                entry_rows[(di, hh)].append((ri, ki, ci, tii))
        del tb, ts_ny, hour, minute, day, exp, tsv
    hh_tag = 0
    for (di, hh), rows in sorted(entry_rows.items()):
        hh_tag = hh
        trade_day(di, rows, hh_tag)
    del entry_rows
    gc.collect()


t0 = time.time()
files = sorted(glob.glob(os.path.join(FLOWDIR, "*.parquet")))
for f in files:
    y = os.path.basename(f).replace(".parquet", "")
    run_year(f)
    print(f"{y} done {time.time()-t0:.0f}s", flush=True)

variants = {}
for k, v in stats.items():
    if v["n"] == 0:
        continue
    variants[k] = {
        "n": v["n"],
        "pnl": round(v["pnl"], 2),
        "win_rate": round(100 * v["wins"] / v["n"], 1),
        "avg": round(v["pnl"] / v["n"], 2),
        "worst": round(v["worst"], 2),
    }

out = {
    "started": pd.Timestamp.utcnow().isoformat(),
    "note": "exp384b corrected: wing cost INCLUDED (exp379 wing-premium bug fixed); daily pnl dumped",
    "variants": variants,
    "daily_pnl": {k: v for k, v in daily.items() if k in (
        "w5_99_h10", "w5_99_h15", "w5_995_h10", "w5_995_h15",
        "w10_99_h10", "w10_99_h15", "w10_995_h10", "w10_995_h15")},
    "wall_s": round(time.time() - t0, 1),
}
with open(OUT, "w") as fh:
    json.dump(out, fh)
print("DONE", OUT, f"{time.time()-t0:.0f}s", flush=True)
