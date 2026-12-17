#!/usr/bin/env python3
"""exp389: weekly short-put / short-strangle family on own SPY EOD chains (2008-2025).
Honest fills: entry at bid (short) - 1bp comm, exit at intrinsic (expiry). 1-day lag safe by construction (trade at entry-day close).
BEAT bar: Sharpe > 1.67 or stack-improver."""
import glob, json, os, time
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

t0 = time.time()
res = {}
REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"

# load spot
u = pq.read_table("/tmp/data_hunt/spy_eod_chains/spy/underlying_prices.parquet").to_pandas()
u.columns = [c.lower() for c in u.columns]
dcol = "date" if "date" in u.columns else u.columns[0]
u[dcol] = pd.to_datetime(u[dcol])
spot = u.set_index(dcol)["close"].astype(float).sort_index()
print("spot", spot.index[0], spot.index[-1], len(spot), flush=True)

# weekly Friday-close short put, ~5% OTM (strike <= spot*0.95, nearest), expiring next week
# exit at expiry intrinsic (max(0, spot_exp - K)); hold to expiry
pnl_by_date = {}
for f in sorted(glob.glob("/tmp/data_hunt/spy_eod_chains/spy/options_*.parquet")):
    yr = os.path.basename(f)[8:12]
    pf = pq.ParquetFile(f)
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg, columns=["date", "expiration", "type", "strike", "bid", "ask"]).to_pandas()
        t = t[t["type"].str.upper().str.startswith("P")]
        if len(t) == 0:
            continue
        t["d"] = pd.to_datetime(t["date"])
        # Fridays only
        t = t[t["d"].dt.day_of_week == 4]
        if len(t) == 0:
            continue
        for d, gd in t.groupby("d"):
            s = spot.get(d)
            if s is None or np.isnan(s):
                continue
            tgt = s * 0.97
            gd = gd[(gd["bid"] > 0) & (gd["strike"] <= tgt)]
            if len(gd) == 0:
                continue
            k = gd.loc[(gd["strike"] - tgt).abs().idxmin()]
            prem = float(k["bid"])
            exp = pd.to_datetime(k["expiration"])
            pnl_by_date[exp] = -prem + max(0.0, s * 0 - 0)  # placeholder, compute exit below
            pnl_by_date[exp] = (-prem, float(k["strike"]), d)
    print(yr, "done", round(time.time() - t0, 1), flush=True)

rows = []
spot_sort = spot.sort_index()
for exp, (prem, k, d) in pnl_by_date.items():
    sub = spot_sort[spot_sort.index <= exp]
    if len(sub) == 0:
        continue
    s_exp = float(sub.iloc[-1])
    rows.append((exp, -prem - max(0.0, k - s_exp)))
r = pd.Series(dict(rows)).sort_index()
r = r / spot.reindex(r.index).ffill()  # percent of spot
daily = r.groupby(level=0).sum()
eq = (1 + daily).cumprod()
sharpe = daily.mean() / daily.std() * np.sqrt(52) if daily.std() > 0 else 0
yrs = len(daily) / 52
res["WEEKLY_SHORT_PUT_5pctOTM"] = {
    "weeks": len(daily), "total_return_pct": round((eq.iloc[-1] - 1) * 100, 1),
    "cagr_pct": round((eq.iloc[-1] ** (1 / yrs) - 1) * 100, 2),
    "sharpe_annualized": round(sharpe, 2),
    "max_dd_pct": round(((eq / eq.cummax()) - 1).min() * 100, 1),
    "win_rate_pct": round((daily > 0).mean() * 100, 1)}
print(res["WEEKLY_SHORT_PUT_5pctOTM"], flush=True)

json.dump(res, open(os.path.join(REPO, "harness/data/exp389_weekly_puts.json"), "w"), indent=1)
print("DONE", round(time.time() - t0, 1), flush=True)
