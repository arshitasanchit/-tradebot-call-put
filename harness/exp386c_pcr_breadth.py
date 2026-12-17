#!/usr/bin/env python3
"""exp386c: PCR contrarian (from OUR SPY EOD chains 2008-2025) + Zweig-proxy breadth (9 sector ETFs).
Honest rig: 1-day lag, 1bp costs. Output: harness/data/exp386c_pcr_breadth.json
"""
import glob, json, os, time
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
OUT = os.path.join(REPO, "harness/data/exp386c_pcr_breadth.json")
COST = 1.0 / 10000
t0 = time.time()
res = {}

df = pd.read_csv(os.path.join(REPO, "harness/data/spx_daily_1927_2026.csv.gz"))
df.columns = [c.lower() for c in df.columns]
df["date"] = pd.to_datetime(df["date"])
df = df[df["date"] >= "2008-01-01"].reset_index(drop=True)
c = df["close"].values
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)


def run(pos, ret, name, trades=None):
    pos = np.roll(np.asarray(pos, dtype=float), 1)
    pos[0] = 0
    daily = pos * ret
    eq = np.cumprod(1 + daily)
    peak = np.maximum.accumulate(eq)
    dd = (eq / peak - 1).min()
    sd = daily.std()
    sh = daily.mean() / sd * np.sqrt(252) if sd > 0 else 0
    yrs = len(ret) / 252
    res[name] = {"total_return_pct": round((eq[-1] - 1) * 100, 1),
                 "cagr_pct": round((eq[-1] ** (1 / yrs) - 1) * 100, 2) if yrs else 0,
                 "max_dd_pct": round(dd * 100, 1), "sharpe": round(sh, 2),
                 "trades": trades if trades is not None else int(np.abs(np.diff(pos)).sum())}
    print(f"{name}: {res[name]}", flush=True)


run(np.ones(n), r, "BnH_2008_25y")

# ---- PCR from our chains ----
pcr_vol = {}
pcr_oi = {}
for f in sorted(glob.glob("/tmp/data_hunt/spy_eod_chains/spy/*.parquet")):
    pf = pq.ParquetFile(f)
    for rg in range(pf.num_row_groups):
        names = set(pf.schema_arrow.names)
        col_t = "type" if "type" in names else ("right" if "right" in names else None)
        if col_t is None or "volume" not in names:
            continue
        t = pf.read_row_group(rg, columns=["date", col_t, "volume", "open_interest"])
        d = t.column("date").to_pylist()
        ty = t.column(col_t).to_pylist()
        v = t.column("volume").to_pylist()
        oi = t.column("open_interest").to_pylist()
        for di, ti, vi, oii in zip(d, ty, v, oi):
            key = "P" if str(ti).upper().startswith("P") else "C"
            a, b = pcr_vol.setdefault(di, [0, 0]), pcr_oi.setdefault(di, [0, 0])
            a[0 if key == "P" else 1] += vi
            b[0 if key == "P" else 1] += oii
    print(f"{os.path.basename(f)} done {time.time()-t0:.0f}s", flush=True)

pv = pd.Series({k: (v[0] / v[1] if v[1] > 0 else np.nan) for k, v in pcr_vol.items()})
po = pd.Series({k: (v[0] / v[1] if v[1] > 0 else np.nan) for k, v in pcr_oi.items()})
pv.index = pd.to_datetime(pv.index, utc=True).tz_convert(None)
po.index = pd.to_datetime(po.index, utc=True).tz_convert(None)
pv = pv.sort_index(); po = po.sort_index()
print(f"PCR vol days: {len(pv)}, mean {pv.mean():.2f}; OI mean {po.mean():.2f}", flush=True)

sp = pd.Series(c, index=df["date"])
z_vol = (pv - pv.rolling(60).mean()) / pv.rolling(60).std()

# contrarian variants: fear (PCR high / z>2) -> long 5d / 10d
for nm, thr, hold in (("PCR_vol_z2_hold5", 2.0, 5), ("PCR_vol_z2_hold10", 2.0, 10),
                      ("PCR_vol_1.2_hold5", 1.2, 5)):
    pos = np.zeros(n)
    dates = df["date"].values
    pv_idx = pv.index
    pv_map = {d.date(): z for d, z in z_vol.items()} if nm.startswith("PCR_vol_z") else {d.date(): v for d, v in pv.items()}
    thr_use = thr if nm.startswith("PCR_vol_z") else thr
    trades = 0
    i = 0
    while i < n:
        zz = pv_map.get(pd.Timestamp(dates[i]).date())
        if zz is not None and zz > thr_use:
            for k in range(i + 1, min(i + 1 + hold, n)):
                pos[k] = 1.0
            trades += 1
            i += hold
        else:
            i += 1
    run(pos, r, nm, trades)

# ---- Zweig proxy: 9 sectors % above 20DMA ----
import gzip
br = json.load(gzip.open(os.path.join(REPO, "harness/data/breadth_10y.json.gz"), "rt"))
closes = {}
for sym, series in br.items():
    s = pd.Series(series)
    s.index = pd.to_datetime(s.index, utc=True, format="mixed").tz_convert(None)
    s = s.sort_index()
    daily = s.resample("1D").last().dropna()  # last intraday value per day
    closes[sym] = daily
px = pd.DataFrame(closes)
above = px > px.rolling(20).mean()
breadth = above.sum(axis=1) / above.count(axis=1)
breadth = breadth.dropna()
print(f"breadth days: {len(breadth)}", flush=True)

# thrust: 10EMA < 0.30 then > 0.80 -> long 30d
ema10 = breadth.ewm(span=10, adjust=False).mean()
b_map = {d.date(): v for d, v in ema10.items()}
pos = np.zeros(n)
trades = 0
i = 0
dates = df["date"].values
while i < n:
    e = b_map.get(pd.Timestamp(dates[i]).date())
    if e is not None and e < 0.30:
        # armed; wait for cross above 0.80 within 10 days
        armed_until = i + 10
        j = i
        fired = False
        while j < min(armed_until, n):
            e2 = b_map.get(pd.Timestamp(dates[j]).date())
            if e2 is not None and e2 > 0.80:
                for k in range(j + 1, min(j + 1 + 30, n)):
                    pos[k] = 1.0
                trades += 1
                fired = True
                i = j + 30
                break
            j += 1
        if not fired:
            i = j + 1
        continue
    i += 1
run(pos, r, "ZWEIG_PROXY_sectors_10y", trades)

res["_meta"] = {"wall_s": round(time.time() - t0, 1),
                "note": "PCR built from OWN spy EOD chains (vol ratio); Zweig proxy = 9 sector ETFs 20DMA breadth (not classic NYSE A/D)"}
json.dump(res, open(OUT, "w"), indent=1)
print("DONE", OUT, flush=True)
