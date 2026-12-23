#!/usr/bin/env python3
"""exp393: hunt ROUND 3 full power - CBOE PUT/BXM real option indices + 99y SPX + intraday + ensemble.
Rig: 1-day lag, 1bp costs. BEAT bar: Sharpe > 1.67 on >=10y.
Output: harness/data/exp393_fullpower.json
"""
import io, json, os
import numpy as np
import pandas as pd
import requests

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
res = {}


def run(pos, ret, name, extra=None):
    pos = np.roll(np.array(pos, dtype=float, copy=True), 1)
    pos[0] = 0
    daily = pos * ret - np.abs(np.diff(pos, prepend=0)) * 0.0001
    eq = np.cumprod(1 + daily)
    peak = np.maximum.accumulate(eq)
    dd = (eq / peak - 1).min()
    sd = daily.std()
    sh = daily.mean() / sd * np.sqrt(252) if sd > 0 else 0
    yrs = len(ret) / 252
    res[name] = {"total_return_pct": round((eq[-1] - 1) * 100, 1),
                 "cagr_pct": round((eq[-1] ** (1 / yrs) - 1) * 100, 2) if yrs else 0,
                 "max_dd_pct": round(dd * 100, 1), "sharpe": round(sh, 2),
                 "trades": int(np.abs(np.diff(pos)).sum()), **(extra or {})}
    print(name, res[name], flush=True)


def idx_fetch(code):
    u = f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{code}_History.csv"
    t = pd.read_csv(io.StringIO(requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text))
    t.columns = [x.strip().upper() for x in t.columns]
    t["DATE"] = pd.to_datetime(t["DATE"], format="%m/%d/%Y")
    return t.set_index("DATE")[code]


# 1: CBOE PUT (put-writing index 1991-2026) + BXM (covered call 2002-2026)
for code in ("PUT", "BXM"):
    try:
        s = idx_fetch(code)
        r = s.pct_change().dropna()
        eq = (1 + r).cumprod()
        peak = eq.cummax()
        yrs = len(r) / 252
        sh = r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0
        res[f"J1_CBOE_{code}"] = {"start": str(r.index[0].date()), "days": len(r),
                                  "cagr_pct": round((eq.iloc[-1] ** (1 / yrs) - 1) * 100, 2),
                                  "sharpe": round(sh, 2),
                                  "max_dd_pct": round((eq / peak - 1).min() * 100, 1)}
        print(f"J1_CBOE_{code}", res[f"J1_CBOE_{code}"], flush=True)
    except Exception as e:
        res[f"J1_CBOE_{code}"] = {"error": str(e)[:120]}
        print(code, "ERR", e, flush=True)

# 2: PUT index regime-gated by SPX 200DMA (1-day lag)
try:
    put = idx_fetch("PUT")
    spx = pd.read_csv(os.path.join(REPO, "harness/data/spx_daily_1927_2026.csv.gz"))
    spx.columns = [cc.lower() for cc in spx.columns]
    spx["date"] = pd.to_datetime(spx["date"])
    spx = spx[spx["date"] >= "1991-01-01"].set_index("date")
    ma = spx["close"].rolling(200).mean()
    ab = (spx["close"] > ma).astype(float)
    pr = put.pct_change()
    common = put.index.intersection(spx.index)
    pr = pr.reindex(common).fillna(0)
    ab = ab.reindex(common).ffill()
    ab_lag = ab.shift(1).fillna(0)
    r2 = np.zeros(len(pr)); r2[1:] = pr.values[1:]
    gated = ab_lag.values * r2
    eq = np.cumprod(1 + gated); peak = np.maximum.accumulate(eq)
    sd = pd.Series(gated).std(); sh = pd.Series(gated).mean() / sd * np.sqrt(252) if sd > 0 else 0
    yrs = len(gated) / 252
    res["J2_PUT_200DMA_gated"] = {"cagr_pct": round((eq[-1] ** (1 / yrs) - 1) * 100, 2),
                                  "sharpe": round(sh, 2),
                                  "max_dd_pct": round((eq / peak - 1).min() * 100, 1)}
    print("J2_PUT_200DMA_gated", res["J2_PUT_200DMA_gated"], flush=True)
except Exception as e:
    res["J2_PUT_200DMA_gated"] = {"error": str(e)[:120]}

# 3: 99y SPX battery
spx = pd.read_csv(os.path.join(REPO, "harness/data/spx_daily_1927_2026.csv.gz"))
spx.columns = [cc.lower() for cc in spx.columns]
spx["date"] = pd.to_datetime(spx["date"])
spx = spx.set_index("date").sort_index()
c = spx["close"].values
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)
idx = spx.index
run(np.ones(n), r, "J3_BnH_99y")

wk = pd.Series(c).pct_change(5).values
pos = np.where(wk < -0.05, 1.0, 0.0)
run(pos, r, "J4_dip5pct_week_99y")

m12 = pd.Series(c).pct_change(252).values
pos = np.where(m12 > 0, 1.0, 0.0)
run(pos, r, "J5_TSM_12m_99y")

ma50 = pd.Series(c).rolling(50).mean().values
ma200 = pd.Series(c).rolling(200).mean().values
pos = np.where(ma50 > ma200, 1.0, 0.0)
pos[:200] = 0
run(pos, r, "J6_golden_cross_99y")

mon = np.array([d.month for d in idx])
yr = np.array([d.year for d in idx])
jan_ret = pd.Series(c).pct_change(21).values
pos = np.where((mon == 2) & (jan_ret > 0), 1.0, np.where(mon == 2, -1.0, 1.0))
run(pos, r, "J7_january_barometer_99y")

pres = (yr - np.array([1985, 1989, 1993, 1997, 2001, 2005, 2009, 2013, 2017, 2021, 2025])[np.argmin(np.abs(np.array([1985, 1989, 1993, 1997, 2001, 2005, 2009, 2013, 2017, 2021, 2025])[:, None] - yr[None, :].max(axis=0)[None, :].astype(int)))] if False else None)
pos = np.ones(n)
run(pos, r, "J8_placeholder_skip", extra={"note": "presidential-cycle dropped (leak-prone)"})

# 4: Intraday 10y - big-day follow-through + last-hour drift
d5 = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
ts5 = pd.to_datetime(d5["timestamp"], utc=True).dt.tz_convert("America/New_York")
d5.index = ts5
d5["d"] = d5.index.date
follow_pnl, lh_pnl = [], []
prev_ret = None
prev_close = None
for day, g in d5.groupby("d"):
    g = g.between_time("09:30", "15:59")
    if len(g) < 60 or prev_close is None:
        if len(g):
            prev_close = g["close"].iloc[-1]
        continue
    o = g["open"].iloc[0]
    day_ret = o / prev_close - 1
    # big down day -> next day long from open to close
    if prev_ret is not None and prev_ret < -0.015:
        cc = g["close"].iloc[-1]
        follow_pnl.append(cc / o - 1)
    # last-hour drift: 14:00 -> close
    lh = g.between_time("14:00", "15:59")
    if len(lh) >= 10:
        lh_pnl.append(lh["close"].iloc[-1] / lh["open"].iloc[0] - 1)
    prev_ret = day_ret
    prev_close = g["close"].iloc[-1]

for nm, arr in (("K1_big_down_follow", follow_pnl), ("K2_last_hour_drift", lh_pnl)):
    a = np.array(arr)
    if len(a) == 0:
        res[nm] = {"error": "no data"}; continue
    eq = np.cumprod(1 + a); peak = np.maximum.accumulate(eq)
    res[nm] = {"trades": len(a), "win_pct": round((a > 0).mean() * 100, 1),
               "total_return_pct": round((eq[-1] - 1) * 100, 1),
               "avg_trade_pct": round(a.mean() * 100, 3),
               "max_dd_pct": round((eq / peak - 1).min() * 100, 1)}
    print(nm, res[nm], flush=True)

res["_meta"] = {"beat_bar": "sharpe>1.67", "rig": "1-day lag, 1bp costs"}
out = os.path.join(REPO, "harness/data/exp393_fullpower.json")
json.dump(res, open(out, "w"), indent=1, default=str)
print("DONE", flush=True)
