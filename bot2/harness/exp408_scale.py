#!/usr/bin/env python3
"""exp408: SCALE-UP round - batch vectorized evaluator, target ~2.4M variants.
Atom pool ~600 fine-grain conditions ->
  - all singles (~600)
  - ALL pairwise AND (179,700)
  - ALL pairwise OR (179,700)
  - ALL triples AND of top-150 by train Sharpe (551,300)
  - 1.5M random-sampled triples AND/OR (seeded, reproducible)
Honest rig: SPY 30y daily, 1-day lag, 1bp cost, train 1996-2016 / OOS 2017-2026.
BEAT bar: train Sharpe > 1.67 AND OOS Sharpe > 1.67. Multiple-testing disclosed.
Output: harness/data/exp408_scale.json
"""
import json, os, itertools
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
rng = np.random.default_rng(42)

spy = pd.read_csv(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
spy.columns = [c.lower() for c in spy.columns]
spy["date"] = pd.to_datetime(spy["date"])
spy = spy.set_index("date").sort_index()
c = spy["close"].values
h = spy["high"].values
l = spy["low"].values
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)
idx = pd.DatetimeIndex(spy.index)
tr_mask = np.asarray(idx < "2017-01-01")
SQ = np.sqrt(252)

S = pd.Series(c)
sma = lambda p: S.rolling(p).mean().values
ema = lambda p: S.ewm(span=p, adjust=False).mean().values
ret = lambda p: S.pct_change(p).values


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

atoms = {}


def add(tag, cond):
    cond = np.nan_to_num(np.asarray(cond, dtype=float), nan=0.0) > 0
    cnt = int(cond.sum())
    if 50 <= cnt <= int(0.95 * n):
        atoms[tag] = cond


# RSI buy-threshold fine grid
for p in range(2, 31, 2):
    rv = rsi(p)
    for th in range(10, 61, 5):
        add(f"RSI{p}<{th}", rv < th)
        add(f"RSI{p}>{100-th}", rv > 100 - th)
# EMA crosses
for f in (3, 5, 8, 10, 13, 20, 21, 30, 50):
    for s in (30, 50, 100, 150, 200, 250):
        if f < s:
            add(f"EMA{f}>EMA{s}", ema(f) > ema(s))
# SMA crosses
for f in (10, 20, 50):
    for s in (100, 150, 200, 250):
        if f < s:
            add(f"SMA{f}>SMA{s}", sma(f) > sma(s))
# price vs MA
for p in (20, 50, 100, 150, 200, 250):
    m = sma(p)
    add(f"C>SMA{p}", c > m)
    add(f"C<SMA{p}", c < m)
# Bollinger %b fine
for p in (10, 15, 20, 30, 40):
    m = sma(p); sd = S.rolling(p).std().values
    for k in (1.0, 1.5, 2.0, 2.5, 3.0):
        lo = m - k * sd; up = m + k * sd
        pb = (c - lo) / np.where(up - lo == 0, 1, up - lo)
        for th in (0.0, 0.05, 0.1, 0.2, 0.5):
            add(f"BB{p}_{k}pb<{th}", pb < th)
            add(f"BB{p}_{k}pb>{1-th}", pb > 1 - th)
# TSM
for m_ in range(1, 25):
    add(f"TSM{m_}m", ret(21 * m_) > 0)
    add(f"TSMneg{m_}m", ret(21 * m_) < 0)
# 52w high
for th in (0.88, 0.90, 0.92, 0.95, 0.97, 0.99):
    hh = S.rolling(252).max().values
    add(f"52w{th}", c >= hh * th)
# Stoch / StochF
for p in (5, 9, 14, 21, 28):
    hh = pd.Series(h).rolling(p).max().values
    ll = pd.Series(l).rolling(p).min().values
    k = 100 * (c - ll) / np.where(hh - ll == 0, 1, hh - ll)
    for th in (5, 10, 15, 20, 25, 30):
        add(f"STOCH{p}<{th}", k < th)
        add(f"STOCH{p}>{100-th}", k > 100 - th)
# WillR
for p in (5, 10, 14, 21, 28):
    hh = pd.Series(h).rolling(p).max().values
    ll = pd.Series(l).rolling(p).min().values
    wr = -100 * (hh - c) / np.where(hh - ll == 0, 1, hh - ll)
    for th in (-95, -90, -85, -80, -70):
        add(f"WILLR{p}<{th}", wr < th)
# CCI
tp = (pd.Series(h) + pd.Series(l) + S) / 3
for p in (10, 14, 20, 30):
    cci = (tp - tp.rolling(p).mean()) / (0.015 * tp.rolling(p).std())
    for th in (-250, -200, -150, -100, -50):
        add(f"CCI{p}<{th}", cci < th)
# MFI
tpv = tp.values
mf = tpv * spy["volume"].values.astype(float)
for p in (5, 10, 14, 21):
    posm = pd.Series(np.where(tpv > np.roll(tpv, 1), mf, 0)).rolling(p).sum().values
    negm = pd.Series(np.where(tpv < np.roll(tpv, 1), mf, 0)).rolling(p).sum().values
    mfi = 100 - 100 / (1 + posm / np.where(negm == 0, 1, negm))
    for th in (10, 15, 20, 25, 30):
        add(f"MFI{p}<{th}", mfi < th)
# CMO
def cmo(p):
    d = np.diff(c, prepend=c[0])
    g = np.where(d > 0, d, 0.0); lo = np.where(d < 0, -d, 0.0)
    sg = pd.Series(g).rolling(p).sum(); sl = pd.Series(lo).rolling(p).sum()
    return (100 * (sg / (sg + sl) - 0.5) * 2).values

for p in (5, 10, 14, 20, 30):
    cm = cmo(p)
    for th in (-80, -60, -50, -30, 0):
        add(f"CMO{p}<{th}", cm < th)
# ROC
for p in (3, 5, 10, 21, 42, 63):
    roc = ret(p)
    for th in (-0.05, -0.02, 0.0, 0.02, 0.05):
        add(f"ROC{p}>{th}", roc > th)
# VIX regime
for vt in (12, 15, 18, 20, 22, 25, 28, 32):
    add(f"VIX<{vt}", v < vt)
    add(f"VIX>{vt}", v > vt)
# DMA gate variants of dip
for x in (1, 2, 3, 4, 5, 7, 10):
    wk = ret(5)
    for dm in (0, 1):
        add(f"DIP{x}pct_dma{dm}", (wk < -x / 100) & (above >= dm))
# TRIX
def trix(p):
    e3 = S.ewm(span=p, adjust=False).mean().ewm(span=p, adjust=False).mean().ewm(span=p, adjust=False).mean()
    return (e3.pct_change() * 100).values

for p in (5, 9, 15, 30):
    tx = trix(p)
    add(f"TRIX{p}>0", tx > 0)
    add(f"TRIX{p}<0", tx < 0)
# DPO
for p in (10, 20, 40, 60):
    dpo = c - np.roll(sma(p), p // 2 + 1)
    add(f"DPO{p}>0", dpo > 0)
    add(f"DPO{p}<0", dpo < 0)
# KAMA
er_p = 10
change = np.abs(np.diff(c, prepend=c[0]))
vol10 = pd.Series(change).rolling(er_p).sum().values
er = np.divide(np.abs(c - np.roll(c, er_p)), np.where(vol10 == 0, 1, vol10))
sc = (er * (2 / 3 - 2 / 31) + 2 / 31) ** 2
kama = np.zeros(n); kama[er_p] = c[er_p]
for i in range(er_p + 1, n):
    kama[i] = kama[i - 1] + sc[i] * (c[i] - kama[i - 1])
add("KAMA>price", c > kama)
add("KAMA<price", c < kama)
for p in (50, 100, 200):
    add(f"KAMA>SMA{p}", kama > sma(p))
    add(f"KAMA<SMA{p}", kama < sma(p))
# AO
hl2 = (h + l) / 2
ao = pd.Series(hl2).rolling(5).mean().values - pd.Series(hl2).rolling(34).mean().values
add("AO>0", ao > 0)
add("AO<0", ao < 0)
add("AOfliup", (ao > 0) & (np.roll(ao, 1) <= 0))

keys = sorted(atoms.keys())
conds = np.array([atoms[k] for k in keys], dtype=bool)
print(f"atom pool: {len(keys)}", flush=True)

# ---------- batch evaluator ----------
ZERO = np.zeros((1, 1))


def eval_batch(cm, tags, results, top_train, top_oos, beaters, counters):
    K = cm.shape[0]
    days_on = cm.sum(axis=1)
    ok = (days_on >= 50) & (days_on <= int(0.95 * n))
    if not ok.any():
        counters[0] += K
        return
    cm = cm[ok]
    tags = [t for t, o in zip(tags, ok) if o]
    counters[0] += K - ok.sum()
    counters[1] += int(ok.sum())
    days_on_ok = days_on[ok]
    pos = np.zeros_like(cm, dtype=np.float32)
    pos[:, 1:] = cm[:, :-1]
    diff = np.diff(pos, axis=1, prepend=np.zeros((cm.shape[0], 1), dtype=np.float32))
    daily = pos * r.astype(np.float32) - np.abs(diff) * np.float32(1e-4)
    tr = daily[:, tr_mask].astype(np.float64)
    te = daily[:, ~tr_mask].astype(np.float64)
    with np.errstate(invalid="ignore", divide="ignore"):
        ts = np.where(tr.std(axis=1) > 0, tr.mean(axis=1) / tr.std(axis=1) * SQ, 0.0)
        os_ = np.where(te.std(axis=1) > 0, te.mean(axis=1) / te.std(axis=1) * SQ, 0.0)
    eq = np.cumprod(1 + te, axis=1)
    peak = np.maximum.accumulate(eq, axis=1)
    dd = (eq / np.where(peak == 0, 1, peak) - 1).min(axis=1)
    cagr = (eq[:, -1] ** (252 / (~tr_mask).sum()) - 1) * 100
    for i in range(cm.shape[0]):
        rec = {"train_sharpe": round(float(ts[i]), 2), "oos_sharpe": round(float(os_[i]), 2),
               "oos_cagr_pct": round(float(cagr[i]), 2), "oos_dd_pct": round(float(dd[i]) * 100, 1),
               "days_on": int(days_on_ok[i])}
        if len(top_train) < 15 or ts[i] > top_train[-1][0]:
            top_train.append((ts[i], tags[i], rec)); top_train.sort(key=lambda x: -x[0]); del top_train[15:]
        if len(top_oos) < 15 or os_[i] > top_oos[-1][0]:
            top_oos.append((os_[i], tags[i], rec)); top_oos.sort(key=lambda x: -x[0]); del top_oos[15:]
        if ts[i] > 1.67 and os_[i] > 1.67:
            beaters[tags[i]] = rec


top_train, top_oos, beaters = [], [], {}
counters = [0, 0]  # skipped, scored

CH = 4000

# singles
for i in range(0, len(keys), CH):
    eval_batch(conds[i:i + CH], keys[i:i + CH], None, top_train, top_oos, beaters, counters)
print(f"singles done, scored={counters[1]}", flush=True)

# all pairwise AND then OR
kk = len(keys)
for i in range(kk - 1):
    ci = conds[i]
    chunks, tags_c = [], []
    for j in range(i + 1, kk):
        chunks.append(ci & conds[j]); tags_c.append(f"{keys[i]}&{keys[j]}")
        if len(chunks) == CH:
            eval_batch(np.array(chunks, dtype=bool), tags_c, None, top_train, top_oos, beaters, counters)
            chunks, tags_c = [], []
    if chunks:
        eval_batch(np.array(chunks, dtype=bool), tags_c, None, top_train, top_oos, beaters, counters)
    if i % 60 == 0:
        print(f"AND pair i={i}/{kk} scored={counters[1]}", flush=True)
print(f"pairwise AND done, scored={counters[1]}", flush=True)

for i in range(kk - 1):
    ci = conds[i]
    chunks, tags_c = [], []
    for j in range(i + 1, kk):
        chunks.append(ci | conds[j]); tags_c.append(f"{keys[i]}|{keys[j]}")
        if len(chunks) == CH:
            eval_batch(np.array(chunks, dtype=bool), tags_c, None, top_train, top_oos, beaters, counters)
            chunks, tags_c = [], []
    if chunks:
        eval_batch(np.array(chunks, dtype=bool), tags_c, None, top_train, top_oos, beaters, counters)
    if i % 60 == 0:
        print(f"OR pair i={i}/{kk} scored={counters[1]}", flush=True)
print(f"pairwise OR done, scored={counters[1]}", flush=True)

# triples of top-150 by a quick pre-rank (use pairwise top list proxies: rank atoms by single train sharpe)
singles_rank = {}
for i, k in enumerate(keys):
    cm = conds[i:i + 1]
    pos = np.zeros_like(cm, dtype=np.float32); pos[:, 1:] = cm[:, :-1]
    diff = np.diff(pos, axis=1, prepend=np.zeros((1, 1), dtype=np.float32))
    daily = pos * r.astype(np.float32) - np.abs(diff) * np.float32(1e-4)
    tr = daily[:, tr_mask].astype(np.float64)
    sd = tr.std()
    singles_rank[k] = float(tr.mean() / sd * SQ) if sd > 0 else 0.0
top150 = [k for k, _ in sorted(singles_rank.items(), key=lambda x: -x[1])[:150]]
tidx = [keys.index(k) for k in top150]
triples = list(itertools.combinations(range(150), 3))
print(f"top150 triples: {len(triples)}", flush=True)
for s in range(0, len(triples), CH):
    batch = triples[s:s + CH]
    cm = np.array([conds[tidx[a]] & conds[tidx[b]] & conds[tidx[cc]] for a, b, cc in batch], dtype=bool)
    tags = [f"{top150[a]}&{top150[b]}&{top150[cc]}" for a, b, cc in batch]
    eval_batch(cm, tags, None, top_train, top_oos, beaters, counters)
    if s % 40000 == 0:
        print(f"triple s={s}/{len(triples)} scored={counters[1]}", flush=True)
print(f"top150 triples done, scored={counters[1]}", flush=True)

# random sampled triples AND/OR (1.5M)
NR = 750_000
sampled = rng.integers(0, kk, size=(NR, 3))
for s in range(0, NR, CH):
    b = sampled[s:s + CH]
    cm = np.array([conds[a] & conds[b2] & conds[c2] for a, b2, c2 in b], dtype=bool)
    tags = [f"R:{keys[a]}&{keys[b2]}&{keys[c2]}" for a, b2, c2 in b]
    eval_batch(cm, tags, None, top_train, top_oos, beaters, counters)
    if s % 100000 == 0:
        print(f"rand triple s={s}/{NR} scored={counters[1]}", flush=True)
for s in range(0, NR, CH):
    b = sampled[s:s + CH]
    cm = np.array([conds[a] | conds[b2] | conds[c2] for a, b2, c2 in b], dtype=bool)
    tags = [f"R:{keys[a]}|{keys[b2]}|{keys[c2]}" for a, b2, c2 in b]
    eval_batch(cm, tags, None, top_train, top_oos, beaters, counters)
    if s % 100000 == 0:
        print(f"rand ORtriple s={s}/{NR} scored={counters[1]}", flush=True)

tt = [{"tag": t, **rec} for _, t, rec in sorted(top_train, key=lambda x: -x[0])]
oo = [{"tag": t, **rec} for _, t, rec in sorted(top_oos, key=lambda x: -x[0])]
res = {"meta": {"variants_tested": counters[0] + counters[1], "variants_scored": counters[1],
                "atom_pool": len(keys), "train": "1996-2016", "oos": "2017-2026 (10y)", "cost": "1bp float32 batch rig",
                "beat_bar": "train>1.67 AND oos>1.67", "beat_count": len(beaters)},
       "beat_found": beaters if beaters else "NONE",
       "top15_train": tt, "top15_oos": oo}
print("TOTAL tested:", res["meta"]["variants_tested"], "beat_count:", len(beaters), flush=True)
for x in tt[:5]: print("TRAIN-TOP", x, flush=True)
for x in oo[:5]: print("OOS-TOP", x, flush=True)
out = os.path.join(REPO, "harness/data/exp408_scale.json")
json.dump(res, open(out, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("DONE", flush=True)
