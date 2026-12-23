#!/usr/bin/env python3
"""exp406: GitHub strategy-repo mega-grid + sizing variants (martingale/anti-martingale/Kelly).
Part of the 1-crore-strategies sweep. Mines 9 GitHub repos (476 strategy files) for atoms,
dedupes vs exp394 (486 freqtrade files), builds parameterized families on the honest rig
(train 1996-2016 / OOS 2017-2026, 1-day lag, 1bp cost). BEAT bar: train Sharpe > 1.67 AND OOS > 1.67.
Output: harness/data/exp406_ghmine.json
"""
import json, os, re, glob
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
GH = "/tmp/ghmine"

# ---------- data (same rig as exp395) ----------
spy = pd.read_csv(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
spy.columns = [c.lower() for c in spy.columns]
spy["date"] = pd.to_datetime(spy["date"])
spy = spy.set_index("date").sort_index()
c = spy["close"].values
h = spy["high"].values
l = spy["low"].values
v_vol = spy["volume"].values.astype(float)
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)
idx = spy.index
tr_mask = np.asarray(pd.DatetimeIndex(idx) < "2017-01-01")

S = pd.Series(c)
sma = lambda p: S.rolling(p).mean().values
ema = lambda p: S.ewm(span=p, adjust=False).mean().values


def rsi(per):
    d = np.diff(c, prepend=c[0])
    g = np.where(d > 0, d, 0.0); lo = np.where(d < 0, -d, 0.0)
    ag = pd.Series(g).ewm(alpha=1 / per, adjust=False).mean()
    al = pd.Series(lo).ewm(alpha=1 / per, adjust=False).mean()
    return (100 - 100 / (1 + ag / al.replace(0, np.inf))).values


ma200 = sma(200)
above = np.where(np.isnan(ma200), 0.0, (c > ma200).astype(float))
vix = pd.read_csv(os.path.join(REPO, "harness/data/vix_daily_1996_2026_yahoo.csv.gz"))
vix.columns = [cc.lower() for cc in vix.columns]
vcol = "adj close" if "adj close" in vix.columns else "close"
vix["date"] = pd.to_datetime(vix["date"])
v = pd.Series(np.asarray(vix[vcol], dtype=float).copy(),
              index=pd.DatetimeIndex(vix["date"].values)).reindex(idx).ffill().values

# ---------- 1. mine GitHub files for atoms ----------
pat = re.compile(r"(?:ta\.|talib\.|indicators?\.)(rsi|ema|sma|cci|mfi|adx|sar|stochf|stoch|roc|cti|atr|macd|bbands|wma|hma|zlema|tsi|uo|willr|ao|cmo|trix|dpo|kama|supertrend|psar)\s*\(", re.I)
atom_counts = {}
files_mined = 0
for f in glob.glob(os.path.join(GH, "**", "*.*"), recursive=True):
    if not f.endswith((".py", ".pine", ".mq4", ".mq5", ".cs")):
        continue
    try:
        txt = open(f, errors="ignore").read()
    except OSError:
        continue
    files_mined += 1
    for m in pat.findall(txt):
        atom_counts[m.lower()] = atom_counts.get(m.lower(), 0) + 1

# dedupe vs exp394 mined atoms (they mined 486 freqtrade files: rsi/ema/sma/etc. same vocab)
old = json.load(open(os.path.join(REPO, "harness/data/exp394_mined.json")))
new_atoms = {k: v for k, v in sorted(atom_counts.items(), key=lambda x: -x[1])
             if k not in old["all"]}

# ---------- 2. build families ----------
grid = {}

# CTI (correlation trend indicator, length 20, from NostalgiaForInfinity)
def cti(length, src=None):
    s = pd.Series(src if src is not None else c)
    def _c(win):
        if len(win) < 2 or np.std(win) == 0:
            return 0.0
        t = np.arange(len(win), dtype=float)
        return np.corrcoef(t, win)[0, 1]
    return s.rolling(length).apply(_c, raw=True).values

for length in (12, 20, 40):
    cv = cti(length)
    for th in (0.5, 0.7, 0.9):
        for dm in (0, 1):
            grid[f"CTI{length}>{th}_dma{dm}"] = (cv > th) & (above >= dm)
            grid[f"CTI{length}<{-th}_dma{dm}"] = (cv < -th) & (above >= dm)

# STOCHF fast stoch
for pk, sk in ((5, 3), (14, 3), (14, 5)):
    hh = pd.Series(h).rolling(pk).max().values
    ll = pd.Series(l).rolling(pk).min().values
    kk = 100 * (c - ll) / np.where(hh - ll == 0, 1, hh - ll)
    kf = pd.Series(kk).rolling(sk).mean().values
    for th in (10, 20, 30):
        for dm in (0, 1):
            grid[f"STOCHF{pk}_{sk}<{th}_dma{dm}"] = (kf < th) & (above >= dm)

# SAR (simplified: close vs 20d extrema flip with accel grid)
for p in (10, 20, 40):
    hi = pd.Series(h).rolling(p).max().values
    lo = pd.Series(l).rolling(p).min().values
    for dm in (0, 1):
        grid[f"SAR{p}long_dma{dm}"] = ((c > np.roll(hi, 1)) & (above >= dm)).astype(float)

# ADX-regime gated trend (ADX>th AND ema fast>slow)
def adx(p):
    up = np.diff(h, prepend=h[0]); dn = -np.diff(l, prepend=l[0])
    plus_dm = np.where((up > dn) & (up > 0), up, 0.0)
    minus_dm = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = np.maximum(np.maximum(h - l, np.abs(h - np.roll(c, 1))), np.abs(l - np.roll(c, 1)))
    tr[0] = h[0] - l[0]
    atr = pd.Series(tr).ewm(alpha=1 / p, adjust=False).mean().values
    pdi = 100 * pd.Series(plus_dm).ewm(alpha=1 / p, adjust=False).mean().values / np.where(atr == 0, 1, atr)
    mdi = 100 * pd.Series(minus_dm).ewm(alpha=1 / p, adjust=False).mean().values / np.where(atr == 0, 1, atr)
    dx = 100 * np.abs(pdi - mdi) / np.where(pdi + mdi == 0, 1, pdi + mdi)
    return pd.Series(dx).ewm(alpha=1 / p, adjust=False).mean().values, pdi, mdi

for p in (14, 20):
    av, pdi, mdi = adx(p)
    for th in (20, 25, 30):
        for dm in (0, 1):
            grid[f"ADX{p}>{th}_pdihunt_dma{dm}"] = ((av > th) & (pdi > mdi)) & (above >= dm)
            grid[f"ADX{p}>{th}_mdidom_dma{dm}"] = ((av > th) & (mdi > pdi)) & (above >= dm)

# ROC momentum (freqtrade uses ROC3)
for p in (3, 5, 10, 21):
    roc = S.pct_change(p).values
    for th in (0.0, 0.01, 0.02):
        for dm in (0, 1):
            grid[f"ROC{p}>{th}_dma{dm}"] = (roc > th) & (above >= dm)

# TSI / UO / CMO approximations
def cmo(p):
    d = np.diff(c, prepend=c[0])
    g = np.where(d > 0, d, 0.0); lo = np.where(d < 0, -d, 0.0)
    return 100 * (pd.Series(g).rolling(p).sum() / (pd.Series(g).rolling(p).sum() + pd.Series(lo).rolling(p).sum()) - 0.5).values * 2

for p in (14, 20):
    cm = cmo(p)
    for th in (-50, -30, 0):
        for dm in (0, 1):
            grid[f"CMO{p}<{th}_dma{dm}"] = (cm < th) & (above >= dm)

# WillR
for p in (10, 14, 21):
    hh = pd.Series(h).rolling(p).max().values
    ll = pd.Series(l).rolling(p).min().values
    wr = -100 * (hh - c) / np.where(hh - ll == 0, 1, hh - ll)
    for th in (-90, -80, -70):
        for dm in (0, 1):
            grid[f"WILLR{p}<{th}_dma{dm}"] = (wr < th) & (above >= dm)

# AO (awesome oscillator)
hl2 = (h + l) / 2
ao = pd.Series(hl2).rolling(5).mean().values - pd.Series(hl2).rolling(34).mean().values
for dm in (0, 1):
    grid[f"AO>0_dma{dm}"] = (ao > 0) & (above >= dm)
    grid[f"AOflip_up_dma{dm}"] = ((ao > 0) & (np.roll(ao, 1) <= 0)) & (above >= dm)

# TRIX
def trix(p):
    e3 = S.ewm(span=p, adjust=False).mean().ewm(span=p, adjust=False).mean().ewm(span=p, adjust=False).mean()
    return (e3.pct_change() * 100).values

for p in (9, 15, 30):
    tx = trix(p)
    for dm in (0, 1):
        grid[f"TRIX{p}>0_dma{dm}"] = (tx > 0) & (above >= dm)

# DPO
for p in (20, 40):
    dpo = c - np.roll(sma(p), p // 2 + 1)
    grid[f"DPO{p}>0"] = (dpo > 0).astype(float)

# KAMA-ish adaptive MA cross
er_p = 10
change = np.abs(np.diff(c, prepend=c[0]))
vol10 = pd.Series(change).rolling(er_p).sum().values
er = np.divide(np.abs(c - np.roll(c, er_p)), np.where(vol10 == 0, 1, vol10))
sc = (er * (2 / 3 - 2 / 31) + 2 / 31) ** 2
kama = np.zeros(n); kama[er_p] = c[er_p]
for i in range(er_p + 1, n):
    kama[i] = kama[i - 1] + sc[i] * (c[i] - kama[i - 1])
grid["KAMA>price"] = (c > kama).astype(float)
for p in (50, 200):
    grid[f"KAMA>sma{p}"] = (kama > sma(p)).astype(float)

# VIX-based: NFI-style dip protection (VIX spike => buy dip)
for vt in (25, 30, 35):
    vspike = v > vt
    dip = S.pct_change(3).values < 0
    grid[f"VIXspike{vt}_dip3"] = (vspike & dip).astype(float)
    for dm in (0, 1):
        grid[f"VIXspike{vt}_revert_dma{dm}"] = ((vspike & (S.pct_change(1).values < 0)) & (above >= dm)).astype(float)

print("grid variants:", len(grid), flush=True)

# ---------- 3. honest evaluation ----------
def eval_rule(cond):
    cond = np.nan_to_num(np.asarray(cond, dtype=float), nan=0.0)
    on = cond > 0
    if on.sum() < 50 or on.sum() > 0.95 * n:
        return None
    pos = np.roll(on.astype(float), 1); pos[0] = 0
    daily = pos * r - np.abs(np.diff(pos, prepend=0)) * 0.0001
    tr = daily[tr_mask]; te = daily[~tr_mask]
    def shar(x):
        sd = x.std()
        return x.mean() / sd * np.sqrt(252) if sd > 0 else 0.0
    eqt = np.cumprod(1 + te)
    dd = (eqt / np.maximum.accumulate(eqt) - 1).min()
    return {"train_sharpe": round(shar(tr), 2), "oos_sharpe": round(shar(te), 2),
            "oos_cagr_pct": round((eqt[-1] ** (252 / (~tr_mask).sum()) - 1) * 100, 2),
            "oos_dd_pct": round(dd * 100, 1), "days_on": int(on.sum())}


def eval_sized(cond, mode):
    """Sequential sizing: fixed / martingale / anti-martingale / kelly-half."""
    on = np.nan_to_num(np.asarray(cond, dtype=float), nan=0.0) > 0
    if on.sum() < 50 or on.sum() > 0.95 * n:
        return None
    eq = 1.0
    streak = 0
    losses = 0
    eq_curve = []
    wins = losses_w = 0
    gross_w = gross_l = 0.0
    pos_prev = 0.0
    for i in range(1, n):
        pos = 1.0
        if mode == "martingale":
            pos = min(2.0 ** min(streak, 3), 8.0)
        elif mode == "antimart":
            pos = min(1.5 ** max(streak, 0), 4.0)
        elif mode == "kelly":
            pos = 2.0 if wins + losses_w < 30 else max(0.5, min(3.0, (gross_w / max(wins, 1)) / max(abs(gross_l / max(losses_w, 1)), 1e-9)))
        if on[i - 1]:
            ret = pos * r[i]
            fee = abs(pos - pos_prev) * 0.0001 if pos_prev != pos else 0.0
            d = ret - fee
            eq *= 1 + d
            eq_curve.append(d)
            if d > 0:
                wins += 1; gross_w += d
            else:
                losses_w += 1; gross_l += d
            streak = streak + 1 if d > 0 else 0
        else:
            eq_curve.append(0.0)
        pos_prev = pos if on[i - 1] else 0.0
    ec = np.concatenate([[0.0], np.array(eq_curve)])
    tr = ec[tr_mask]; te = ec[~tr_mask]
    def shar(x):
        sd = x.std()
        return x.mean() / sd * np.sqrt(252) if sd > 0 else 0.0
    eqt = np.cumprod(1 + te)
    dd = (eqt / np.maximum.accumulate(eqt) - 1).min()
    return {"train_sharpe": round(shar(tr), 2), "oos_sharpe": round(shar(te), 2),
            "oos_cagr_pct": round((eqt[-1] ** (252 / (~tr_mask).sum()) - 1) * 100, 2),
            "oos_dd_pct": round(dd * 100, 1), "total_return_pct": round((eq - 1) * 100, 1)}


results = {}
for tag, cond in grid.items():
    rr = eval_rule(cond)
    if rr:
        results[tag] = rr

# sizing variants on the top-40 train signals (sequential loop is slow -> limit)
top40 = sorted(results.items(), key=lambda x: -x[1]["train_sharpe"])[:40]
sized = {}
for tag, _ in top40:
    base = grid[tag]
    for mode in ("martingale", "antimart", "kelly"):
        sr = eval_sized(base, mode)
        if sr:
            sized[f"{tag}__{mode}"] = sr

train_rank = sorted(results.items(), key=lambda x: -x[1]["train_sharpe"])
beaters = {k: v for k, v in results.items() if v["train_sharpe"] > 1.67 and v["oos_sharpe"] > 1.67}
beaters_sized = {k: v for k, v in sized.items() if v["train_sharpe"] > 1.67 and v["oos_sharpe"] > 1.67}
oos_rank = sorted(results.items(), key=lambda x: -x[1]["oos_sharpe"])
sized_rank = sorted(sized.items(), key=lambda x: -x[1]["oos_sharpe"])

res = {"meta": {"files_mined": files_mined, "distinct_indicator_atoms": len(atom_counts),
                "new_atoms_vs_exp394": new_atoms, "variants_tested": len(results),
                "sizing_variants_tested": len(sized),
                "train": "1996-2016", "oos": "2017-2026 (10y)", "cost": "1bp",
                "beat_bar": "train>1.67 AND oos>1.67", "beat_count": len(beaters) + len(beaters_sized)},
       "beat_found": {**beaters, **beaters_sized} if (beaters or beaters_sized) else "NONE",
       "top10_train": dict(train_rank[:10]),
       "top10_oos": dict(oos_rank[:10]),
       "top10_sized_oos": dict(sized_rank[:10])}
out = os.path.join(REPO, "harness/data/exp406_ghmine.json")
json.dump(res, open(out, "w"), indent=1)
print("beat_count:", len(beaters) + len(beaters_sized), flush=True)
for k, v in train_rank[:8]:
    print("TRAIN-TOP", k, v, flush=True)
for k, v in oos_rank[:8]:
    print("OOS-TOP", k, v, flush=True)
for k, v in sized_rank[:6]:
    print("SIZED-TOP", k, v, flush=True)
print("DONE", flush=True)
