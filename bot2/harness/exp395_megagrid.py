#!/usr/bin/env python3
"""exp395: MEGA-GRID 10k+ variants - honest multiple-testing exercise.
Rigs: train 1996-2016 / test 2017-2026 (OOS). Pre-registered BEAT bar: train Sharpe > 1.67 AND OOS Sharpe > 1.67.
Output: harness/data/exp395_megagrid.json
"""
import json, os
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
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
tr_mask = idx < "2017-01-01"
ma200 = pd.Series(c).rolling(200).mean().values
above = np.where(np.isnan(ma200), 0.0, (c > ma200).astype(float))
vix = pd.read_csv(os.path.join(REPO, "harness/data/vix_daily_1996_2026_yahoo.csv.gz"))
vix.columns = [cc.lower() for cc in vix.columns]
vcol = "adj close" if "adj close" in vix.columns else "close"
vix["date"] = pd.to_datetime(vix["date"])
v = pd.Series(np.asarray(vix[vcol], dtype=float).copy(), index=pd.DatetimeIndex(vix["date"].values)).reindex(idx).ffill().values

S = pd.Series(c)
sma = lambda p: S.rolling(p).mean().values
ema = lambda p: S.ewm(span=p, adjust=False).mean().values


def rsi(per):
    d = np.diff(c, prepend=c[0])
    g = np.where(d > 0, d, 0.0); lo = np.where(d < 0, -d, 0.0)
    ag = pd.Series(g).ewm(alpha=1 / per, adjust=False).mean()
    al = pd.Series(lo).ewm(alpha=1 / per, adjust=False).mean()
    return (100 - 100 / (1 + ag / al.replace(0, np.inf))).values


def eval_rule(cond):
    cond = np.nan_to_num(np.asarray(cond, dtype=float), nan=0.0)
    if cond.sum() < 50 or cond.sum() > 0.95 * n:
        return None
    pos = np.roll(cond, 1); pos[0] = 0
    daily = pos * r - np.abs(np.diff(pos, prepend=0)) * 0.0001
    tr = daily[tr_mask]
    te = daily[~tr_mask]
    def shar(x):
        sd = x.std()
        return x.mean() / sd * np.sqrt(252) if sd > 0 else 0.0
    eqt = np.cumprod(1 + te)
    dd = (eqt / np.maximum.accumulate(eqt) - 1).min()
    return {"train_sharpe": round(shar(tr), 2), "oos_sharpe": round(shar(te), 2),
            "oos_cagr_pct": round(((eqt[-1]) ** (252 / (~tr_mask).sum()) - 1) * 100, 2),
            "oos_dd_pct": round(dd * 100, 1), "days_on": int(cond.sum())}


grid = {}
# RSI family mega-grid
for per in range(2, 16):
    rv = rsi(per)
    for e1 in range(5, 45, 2):
        for e2 in range(45, 85, 2):
            for dm in (0, 1):
                cond = (rv < e1) & (above >= dm) if dm else (rv < e1)
                grid[f"RSI{per}<{e1}_exit{e2}_dma{dm}"] = cond
# MA crosses
for f in (5, 10, 20, 50, 100):
    for s in (100, 150, 200, 250, 300):
        if f >= s:
            continue
        grid[f"MA{f}>{s}"] = np.array(ema(f) > ema(s), dtype=float)
# Bollinger %b
sma20s = {p: sma(p) for p in (10, 20, 40)}
sds = {p: S.rolling(p).std().values for p in (10, 20, 40)}
for p in (10, 20, 40):
    for k in (1.5, 2.0, 2.5):
        lo = sma20s[p] - k * sds[p]
        up = sma20s[p] + k * sds[p]
        pb = (c - lo) / np.where(up - lo == 0, 1, up - lo)
        for th in (0.0, 0.05, 0.1):
            for dm in (0, 1):
                grid[f"BB{p}_{k}%b<{th}_dma{dm}"] = (pb < th) & (above >= dm)
# TSM months
for m in range(1, 16):
    grid[f"TSM{m}m"] = (S.pct_change(21 * m) > 0).values.astype(float)
# 52w high proximity
for th in (0.90, 0.92, 0.95, 0.97, 0.99):
    hh = S.rolling(252).max().values
    for dm in (0, 1):
        grid[f"52w{th}_dma{dm}"] = ((c >= hh * th) & (above >= dm)).astype(float)
# Stoch
for p in (5, 9, 14, 21):
    hh = pd.Series(h).rolling(p).max().values
    ll = pd.Series(l).rolling(p).min().values
    k = 100 * (c - ll) / np.where(hh - ll == 0, 1, hh - ll)
    for th in (10, 20, 30):
        for dm in (0, 1):
            grid[f"STOCH{p}<{th}_dma{dm}"] = (k < th) & (above >= dm)
# CCI
tp = (pd.Series(h) + pd.Series(l) + S) / 3
for p in (14, 20, 30):
    cci = (tp - tp.rolling(p).mean()) / (0.015 * tp.rolling(p).std())
    for th in (-200, -150, -100):
        for dm in (0, 1):
            grid[f"CCI{p}<{th}_dma{dm}"] = (cci < th) & (above >= dm)
# MFI
tpv = tp.values
mf = tpv * spy["volume"].values
for p in (10, 14, 21):
    posm = pd.Series(np.where(tpv > np.roll(tpv, 1), mf, 0)).rolling(p).sum().values
    negm = pd.Series(np.where(tpv < np.roll(tpv, 1), mf, 0)).rolling(p).sum().values
    mfi = 100 - 100 / (1 + posm / np.where(negm == 0, 1, negm))
    for th in (20, 30):
        for dm in (0, 1):
            grid[f"MFI{p}<{th}_dma{dm}"] = (mfi < th) & (above >= dm)
# Dip-week
for x in (2, 3, 4, 5, 7, 10):
    wk = pd.Series(c).pct_change(5).values
    for dm in (0, 1):
        grid[f"DIP{x}pct_dma{dm}"] = (wk < -x / 100) & (above >= dm)
# VIX regime + momentum
m12 = S.pct_change(252).values
for vt in (15, 20, 25):
    for dm in (0, 1):
        cond = (v < vt) & (above >= dm)
        grid[f"VIX<{vt}_dma{dm}"] = cond.astype(float)
        grid[f"VIX<{vt}_mom12"] = ((v < vt) & (m12 > 0)).astype(float)

print("total variants:", len(grid), flush=True)
results = {}
for tag, cond in grid.items():
    rr = eval_rule(np.asarray(cond, dtype=bool) if cond.dtype == bool else cond)
    if rr:
        results[tag] = rr

train_rank = sorted(results.items(), key=lambda x: -x[1]["train_sharpe"])
beaters = {k: v for k, v in results.items() if v["train_sharpe"] > 1.67 and v["oos_sharpe"] > 1.67}
oos_rank = sorted(results.items(), key=lambda x: -x[1]["oos_sharpe"])
res = {"meta": {"variants_tested": len(results), "train": "1996-2016", "oos": "2017-2026 (10y)",
                "beat_bar": "train>1.67 AND oos>1.67", "beat_count": len(beaters)},
       "beat_found": beaters if beaters else "NONE",
       "top10_train": dict(train_rank[:10]),
       "top10_oos": dict(oos_rank[:10])}
out = os.path.join(REPO, "harness/data/exp395_megagrid.json")
json.dump(res, open(out, "w"), indent=1)
print("beat_count:", len(beaters), flush=True)
for k, v in train_rank[:8]:
    print("TRAIN-TOP", k, v, flush=True)
for k, v in oos_rank[:8]:
    print("OOS-TOP", k, v, flush=True)
print("DONE", flush=True)
