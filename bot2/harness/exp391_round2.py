#!/usr/bin/env python3
"""exp391: autopilot hunt ROUND 2 - 12 fresh systems (GitHub/Reddit/literature harvest).
Rig: 1-day lag (signal t -> pos t+1), 1bp costs, honest. BEAT bar: Sharpe > 1.67 on >=10y.
Output: harness/data/exp391_round2.json
"""
import json, os
import numpy as np
import pandas as pd
import requests

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
res = {}


def run(pos, ret, name, extra=None, trades=None):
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
                 **({"trades": int(np.abs(np.diff(pos)).sum())} if trades is None else {}), **(extra or {})}
    print(name, res[name], flush=True)


def yfetch(sym, rng="30y"):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d"
    j = requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=20).json()
    rr = j["chart"]["result"][0]
    s = pd.Series(rr["indicators"]["quote"][0]["close"],
                  index=pd.to_datetime(rr["timestamp"], unit="s", utc=True).tz_convert(None))
    return s.groupby(s.index.date).last()


spy = pd.read_csv(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
spy.columns = [c.lower() for c in spy.columns]
spy["date"] = pd.to_datetime(spy["date"])
spy = spy.set_index("date").sort_index()
c = spy["close"].values
h = spy["high"].values
l = spy["low"].values
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)
idx = spy.index
run(np.ones(n), r, "BnH_30y")

ma200 = pd.Series(c).rolling(200).mean().values
above200 = np.where(np.isnan(ma200), 0, (c > ma200).astype(float))

# 1+2: CNN Fear & Greed (2021+, 6y window)
fng = json.load(open(os.path.join(REPO, "harness/data/cnn_fng_daily.json")))
fs = pd.Series(fng)
fs.index = pd.to_datetime(fs.index)
f = fs.reindex(idx).ffill().values
mask6 = ~np.isnan(f)
pos = np.where(mask6 & (f < 15), 1.0, 0.0)
run(pos, r, "F1_FNG_fear15_buy5d", {"window_years": 6})
pos = np.where(mask6 & (f > 80), 1.0, 0.0)
run(pos, r, "F2_FNG_greed80_long", {"window_years": 6})
pos = np.where(mask6 & (f < 25) & (above200 > 0), 1.0, 0.0)
run(pos, r, "F3_FNG25_200DMA", {"window_years": 6})

# 3+4: Bollinger %B
sma20 = pd.Series(c).rolling(20).mean().values
sd20 = pd.Series(c).rolling(20).std().values
pb = (c - (sma20 - 2 * sd20)) / (4 * sd20)
pos = np.where((pb < 0.05) & (above200 > 0), 1.0, 0.0)
run(pos, r, "G1_BOLL%b_0.05_buy")
upper = sma20 + 2 * sd20
pos = np.where(c > upper, 1.0, 0.0)
run(pos, r, "G2_BOLL_breakout_ride")

# 5: Keltner trend
ema20 = pd.Series(c).ewm(span=20, adjust=False).mean().values
tr = np.maximum(h - l, np.maximum(np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1))))
atr10 = pd.Series(tr).rolling(10).mean().values
pos = np.where(c > ema20 + 2 * atr10, 1.0, np.where(c < ema20 - 2 * atr10, -1.0, np.nan))
pos = pd.Series(pos).ffill().fillna(0).values
run(pos, r, "G3_KELTNER_trend")

# 6: Williams %R(14)
hh14 = pd.Series(h).rolling(14).max().values
ll14 = pd.Series(l).rolling(14).min().values
wr = -100 * (hh14 - c) / np.where(hh14 - ll14 == 0, 1, hh14 - ll14)
pos = np.where((wr < -90) & (above200 > 0), 1.0, 0.0)
run(pos, r, "G4_W%R14_buy")

# 7: VIX/VIX3M > 1.2 backwardation -> long 5d
vix = pd.read_csv(os.path.join(REPO, "harness/data/vix_daily_1996_2026_yahoo.csv.gz"))
vix.columns = [cc.lower() for cc in vix.columns]
vcol = "adj close" if "adj close" in vix.columns else "close"
vix["date"] = pd.to_datetime(vix["date"])
s1 = pd.Series(np.asarray(vix[vcol], dtype=float).copy(), index=pd.DatetimeIndex(vix["date"].values))
v3 = pd.read_csv("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv", engine="python")
v3.columns = [x.strip().upper() for x in v3.columns]
v3["DATE"] = pd.to_datetime(v3["DATE"], format="%m/%d/%Y")
s3 = pd.Series(np.asarray(v3["CLOSE"], dtype=float).copy(), index=pd.DatetimeIndex(v3["DATE"].values))
ratio = (s1 / s3).reindex(idx).values
pos = np.zeros(n)
i = 0
while i < n:
    if not np.isnan(ratio[i]) and ratio[i] > 1.2:
        pos[i + 1:i + 6] = 1
        i += 5
    else:
        i += 1
run(pos, r, "H1_VIX_ratio1.2_long5d", extra={"trades": int(np.abs(np.diff(pos)).sum())})

# 8: 3 down days streak above 200DMA -> buy 3d
down3 = (c < np.roll(c, 1)) & (np.roll(c, 1) < np.roll(c, 2)) & (np.roll(c, 2) < np.roll(c, 3))
pos = np.zeros(n)
i = 0
while i < n:
    if down3[i] and above200[i]:
        pos[i + 1:i + 4] = 1
        i += 3
    else:
        i += 1
run(pos, r, "H2_3downstreak_buy3d")

# 9: Short the rip: RSI2>95 AND backwardation -> short 3d
delta = np.diff(c, prepend=c[0])
gain = np.where(delta > 0, delta, 0.0); loss = np.where(delta < 0, -delta, 0.0)
ag = pd.Series(gain).ewm(alpha=0.5, adjust=False).mean().values
al = pd.Series(loss).ewm(alpha=0.5, adjust=False).mean().values
rsi2 = 100 - 100 / (1 + np.where(al == 0, np.inf, ag / al))
pos = np.zeros(n)
i = 0
while i < n:
    if rsi2[i] > 95 and not np.isnan(ratio[i]) and ratio[i] > 1.0:
        pos[i + 1:i + 4] = -1
        i += 3
    else:
        i += 1
run(pos, r, "H3_SHORT_RIP_rsi95")

# 10: 5-day lowest close pullback above 200DMA
ll5 = pd.Series(l).rolling(5).min().values
pos = np.where((c <= ll5 * 1.001) & (above200 > 0), 1.0, 0.0)
run(pos, r, "H4_5daylow_pullback")

# 11: Tue-buy -> Fri-sell (above 200DMA only)
dow = np.array([d.dayofweek for d in idx])
pos = np.where((dow == 1) & (above200 > 0), 1.0, 0.0)
pos = np.where((dow == 4) & (np.roll(pos, 1) > 0) | (np.roll(pos, 2) > 0) & (above200 > 0), 1.0, pos)
pos = np.where(dow == 4, 0.0, pos)
run(pos, r, "H5_TUE_FRI_dow")

# 12: Regime long-only: 3m momentum>0 AND VIX<20 -> 1.5x, else 0
m3 = pd.Series(c).pct_change(63).values
v = s1.reindex(idx).ffill().values
pos = np.where((m3 > 0) & (v < 20), 1.5, 0.0)
run(pos, r, "H6_REGIME_1.5x")

res["_meta"] = {"beat_bar": "sharpe>1.67 on >=10y", "rig": "1-day lag, 1bp costs"}
out = os.path.join(REPO, "harness/data/exp391_round2.json")
json.dump(res, open(out, "w"), indent=1)
print("DONE", flush=True)
