#!/usr/bin/env python3
"""exp413: BATCH-2 vocab round - 17 new indicator classes mined from 1,965 GitHub repos
(list: harness/data/exp413_batch2_repolist.txt, per-batch JSONs: exp413_batch2_vocab_b*.json).
Faithful daily translations: ER(Kaufman), TSI, SuperTrend, PivotPoints, CPR, VWAP(rolling),
ORB(10d opening-range), FibRetracement, Squeeze(BB-in-KC), ZigZag swing-state, Envelope,
Keltner, CMF, VIDYA, FRAMA, PSAR, Williams %R, HeikinAshi.
Excluded as already-covered (exp412): UltOsc(uo), HMA(hull), RVI(rvgi/vigor).
Excluded as noise/hard: wave, elliott, gann, harmonic, zug, renko, trend, volume, efficiency(=er).
Grid: singles + ALL pairwise AND/OR + sampled triples/quads + NOT/XOR + voting.
Same honest rig + BEAT bar (train>1.67 AND oos>1.67). Output: harness/data/exp413_batch2grid.json
MULTIPLE-TESTING NOTE: ~6M variants sampled; single-beat = candidate only, needs stack-improver
check (dd vs bot) + replication before any claim.
"""
import json, os, itertools
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
rng = np.random.default_rng(613)

spy = pd.read_csv(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
spy.columns = [c.lower() for c in spy.columns]
spy["date"] = pd.to_datetime(spy["date"])
spy = spy.set_index("date").sort_index()
c = spy["close"].values.astype(float).copy()
h = spy["high"].values.astype(float).copy()
l = spy["low"].values.astype(float).copy()
o = spy["open"].values.astype(float).copy()
vol = spy["volume"].values.astype(float).copy()
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)
idx = pd.DatetimeIndex(spy.index)
tr_mask = np.asarray(idx < "2017-01-01")
SQ = np.sqrt(252)
S = pd.Series(c)
ema = lambda p: S.ewm(span=p, adjust=False).mean().values
sma = lambda p: S.rolling(p).mean().values

atoms = {}


def add(tag, cond):
    cond = np.nan_to_num(np.asarray(cond, dtype=float), nan=0.0) > 0
    cnt = int(cond.sum())
    if 50 <= cnt <= int(0.95 * n):
        atoms[tag] = cond


tr = np.maximum.reduce([h - l, np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1))])
tr[0] = h[0] - l[0]
atr14 = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().values

# --- ER (Kaufman Efficiency Ratio) ---
for p in (10, 20):
    change = np.abs(c[p:] - c[:-p])
    volsum = pd.Series(np.abs(np.diff(c, prepend=c[0]))).rolling(p + 1).sum().values[p:]
    er = np.zeros(n); er[p:] = change / np.where(volsum == 0, 1, volsum)
    add(f"ER{p}>0.5", er > 0.5)
    add(f"ER{p}>0.3", er > 0.3)
    add(f"ER{p}rising", er > np.roll(er, 5))

# --- TSI (True Strength Index) ---
for f, s_ in ((25, 13),):
    m = np.diff(c, prepend=c[0])
    m1 = pd.Series(m).ewm(span=f, adjust=False).mean().values
    tsi = 100 * pd.Series(m1).ewm(span=s_, adjust=False).mean().values / np.where(
        pd.Series(np.abs(m)).ewm(span=f, adjust=False).mean().values == 0, 1,
        pd.Series(np.abs(m1)).ewm(span=s_, adjust=False).mean().values)
    sig = pd.Series(tsi).ewm(span=7, adjust=False).mean().values
    add("TSI>0", tsi > 0)
    add("TSI<0", tsi < 0)
    add("TSIxUP", (tsi > sig) & (np.roll(tsi, 1) <= np.roll(sig, 1)))
    add("TSIxDN", (tsi < sig) & (np.roll(tsi, 1) >= np.roll(sig, 1)))

# --- SuperTrend ---
for p, mult in ((10, 3.0), (14, 2.0), (20, 3.0)):
    hl2 = (h + l) / 2
    ub = hl2 + mult * atr14 if p == 14 else hl2 + mult * pd.Series(tr).ewm(alpha=1 / p, adjust=False).mean().values
    lb = hl2 - mult * atr14 if p == 14 else hl2 - mult * pd.Series(tr).ewm(alpha=1 / p, adjust=False).mean().values
    direction = np.ones(n)
    for i in range(1, n):
        if c[i] > ub[i - 1]:
            direction[i] = 1
        elif c[i] < lb[i - 1]:
            direction[i] = -1
        else:
            direction[i] = direction[i - 1]
    add(f"ST{p}_{mult}LONG", direction > 0)
    add(f"ST{p}_{mult}FLIP_UP", (direction > 0) & (np.roll(direction, 1) < 0))

# --- Pivot Points (classic daily PP from prev day H/L/C) ---
ph, pl, pc = np.roll(h, 1), np.roll(l, 1), np.roll(c, 1)
pp = (ph + pl + pc) / 3
r1 = 2 * pp - pl
s1 = 2 * pp - ph
add("PP>cR1", c > r1)
add("PP<cS1", c < s1)
add("PP>PP", c > pp)
add("PPinR1S1", (c < r1) & (c > s1))

# --- CPR (Central Pivot Range: pp, bc, tc from prev day) ---
bc = (ph + pl) / 2
tc_lo = np.minimum(pp, bc); tc_hi = np.maximum(pp, bc)
add("CPR_above", c > tc_hi)
add("CPR_below", c < tc_lo)
add("CPR_inside", (c <= tc_hi) & (c >= tc_lo))

# --- Rolling VWAP ---
for p in (10, 20):
    pv = pd.Series(c * vol).rolling(p).sum().values
    vv = pd.Series(vol).rolling(p).sum().values
    vwap = pv / np.where(vv == 0, 1, vv)
    add(f"VWAP{p}>", c > vwap)
    add(f"VWAP{p}<", c < vwap)
    add(f"VWAP{p}xUP", (c > vwap) & (np.roll(c, 1) <= np.roll(vwap, 1)))

# --- ORB (10-day opening-range breakout proxy) ---
orh = pd.Series(o).rolling(10).max().shift(1).values
orl = pd.Series(o).rolling(10).min().shift(1).values
add("ORB10_breakUp", c > orh)
add("ORB10_breakDn", c < orl)
orh5 = pd.Series(o).rolling(5).max().shift(1).values
add("ORB5_breakUp", c > orh5)

# --- Fibonacci retracement of 55d swing ---
SW = 55
sh = pd.Series(h).rolling(SW).max().values
sl = pd.Series(l).rolling(SW).min().values
rng_ = np.where(sh - sl == 0, 1, sh - sl)
retr = (c - sl) / rng_
add("FIB_382_618", (retr > 0.382) & (retr < 0.618))
add("FIB_above618", retr > 0.618)
add("FIB_below382", retr < 0.382)
add("FIB_near50", (retr > 0.45) & (retr < 0.55))

# --- Squeeze (BB inside Keltner) ---
sd20 = pd.Series(c).rolling(20).std().values
bbU = sma(20) + 2 * sd20; bbL = sma(20) - 2 * sd20
kcU = ema(20) + 1.5 * atr14; kcL = ema(20) - 1.5 * atr14
squeeze_on = (bbU < kcU) & (bbL > kcL)
add("SQZ_on", squeeze_on)
add("SQZ_release", (~squeeze_on) & np.roll(squeeze_on, 1))
add("SQZ_off", ~squeeze_on)

# --- ZigZag swing-state (pivot detection, 10d window) ---
# MAHA-SEEKH #19 fix: pivot at day j uses h/l up to j+W, so it is only
# CONFIRMED (visible) W days later. No look-ahead: lp updated from confirmed pivots only.
W = 10
is_ph = np.zeros(n, dtype=bool); is_pl = np.zeros(n, dtype=bool)
for i in range(W, n - W):
    if h[i] == h[i - W:i + W + 1].max():
        is_ph[i] = True
    if l[i] == l[i - W:i + W + 1].min():
        is_pl[i] = True
last_pivot = np.zeros(n)  # 1 = last confirmed pivot low (upswing), -1 = last pivot high
lp = 0
for i in range(n):
    j = i - W
    if j >= 0:
        if is_pl[j]:
            lp = 1
        if is_ph[j]:
            lp = -1
    last_pivot[i] = lp
add("ZZ_upswing", last_pivot > 0)
add("ZZ_downswing", last_pivot < 0)

# --- Envelope (SMA +/- x%) ---
for p, pct in ((20, 0.03), (50, 0.05)):
    mid = sma(p)
    add(f"ENV{p}_{int(pct*100)}>up", c > mid * (1 + pct))
    add(f"ENV{p}_{int(pct*100)}<dn", c < mid * (1 - pct))

# --- Keltner ---
for p, mult in ((20, 2.0), (20, 1.5)):
    ema_p = ema(p)
    atr_p = pd.Series(tr).ewm(alpha=1 / p, adjust=False).mean().values
    add(f"KC{p}_{mult}>up", c > ema_p + mult * atr_p)
    add(f"KC{p}_{mult}<dn", c < ema_p - mult * atr_p)

# --- CMF (Chaikin Money Flow, 20) ---
clv = ((c - l) - (h - c)) / np.where(h - l == 0, 1, h - l)
mfv = clv * vol
cmf = pd.Series(mfv).rolling(20).sum().values / np.where(pd.Series(vol).rolling(20).sum().values == 0, 1, pd.Series(vol).rolling(20).sum().values)
add("CMF>0", cmf > 0)
add("CMF<0", cmf < 0)
add("CMF>0.1", cmf > 0.1)
add("CMF<-0.1", cmf < -0.1)

# --- VIDYA (CMO-weighted EMA) ---
for p in (14,):
    ret = np.diff(c, prepend=c[0])
    up = pd.Series(np.where(ret > 0, ret, 0.0)).rolling(p).sum().values
    dn = pd.Series(np.where(ret < 0, -ret, 0.0)).rolling(p).sum().values
    cmo = np.abs(up - dn) / np.where(up + dn == 0, 1, up + dn)
    alpha = 2 / (p + 1)
    vidya = np.zeros(n); vidya[0] = c[0]
    for i in range(1, n):
        vidya[i] = alpha * cmo[i] * c[i] + (1 - alpha * cmo[i]) * vidya[i - 1]
    add("VIDYA14>", c > vidya)
    add("VIDYA14<", c < vidya)

# --- FRAMA (fractal adaptive MA, 16) ---
p = 16
hh = pd.Series(h).rolling(p).max().values
ll = pd.Series(l).rolling(p).min().values
hh1 = pd.Series(h).rolling(p // 2).max().shift(p // 2).values  # older half
ll1 = pd.Series(l).rolling(p // 2).min().shift(p // 2).values
hh2 = pd.Series(h).rolling(p // 2).max().values                # newer half
ll2 = pd.Series(l).rolling(p // 2).min().values
n1 = (hh - ll) / p
n2 = (hh1 - ll1) / (p // 2) + (hh2 - ll2) / (p // 2)
fr = np.where((n1 > 0) & (n2 > 0), np.log(n1 / n2) / np.log(2), 1.0)
frama = np.zeros(n); frama[0] = c[0]
al_ = np.clip(np.exp(-4.6 * (fr - 1)), 0.01, 1.0)
for i in range(1, n):
    frama[i] = al_[i] * c[i] + (1 - al_[i]) * frama[i - 1]
add("FRAMA16>", c > frama)
add("FRAMA16<", c < frama)

# --- PSAR (simplified standard) ---
psar = np.zeros(n); psar[0] = l[0]
trend_up = True; ep = h[0]; af = 0.02
psar_trend = np.ones(n)
for i in range(1, n):
    psar[i] = psar[i - 1] + af * (ep - psar[i - 1])
    if trend_up:
        if l[i] < psar[i]:
            trend_up = False; psar[i] = ep; ep = l[i]; af = 0.02
        elif h[i] > ep:
            ep = h[i]; af = min(af + 0.02, 0.2)
    else:
        if h[i] > psar[i]:
            trend_up = True; psar[i] = ep; ep = h[i]; af = 0.02
        elif l[i] < ep:
            ep = l[i]; af = min(af + 0.02, 0.2)
    psar_trend[i] = 1 if trend_up else -1
add("PSAR_long", psar_trend > 0)
add("PSAR_flipUp", (psar_trend > 0) & (np.roll(psar_trend, 1) < 0))
add("PSAR_flipDn", (psar_trend < 0) & (np.roll(psar_trend, 1) > 0))

# --- Williams %R ---
for p in (14, 21):
    hh = pd.Series(h).rolling(p).max().values
    ll = pd.Series(l).rolling(p).min().values
    wr = -100 * (hh - c) / np.where(hh - ll == 0, 1, hh - ll)
    add(f"W%R{p}>-20", wr > -20)
    add(f"W%R{p}<-80", wr < -80)
    add(f"W%R{p}>-50", wr > -50)

# --- Heikin-Ashi ---
hc = (o + h + l + c) / 4
ha_o = np.zeros(n); ha_o[0] = (o[0] + c[0]) / 2
for i in range(1, n):
    ha_o[i] = (ha_o[i - 1] + hc[i - 1]) / 2
ha_green = hc > ha_o
streak = np.zeros(n, dtype=int)
for i in range(1, n):
    streak[i] = streak[i - 1] + 1 if ha_green[i] else 0
add("HA_green", ha_green)
add("HA_red", ~ha_green)
add("HA_streak>=3", streak >= 3)

keys = sorted(atoms.keys())
conds = np.array([atoms[k] for k in keys], dtype=bool)
print(f"exp413 new-atom pool: {len(keys)}", flush=True)

top_train, top_oos, beaters = [], [], {}
counters = [0, 0]
CH = 4000


def eval_batch(cm, tags):
    K = cm.shape[0]
    days_on = cm.sum(axis=1)
    ok = (days_on >= 50) & (days_on <= int(0.95 * n))
    counters[0] += int((~ok).sum())
    if not ok.any():
        return
    cm = cm[ok]; tags = [t for t, o_ in zip(tags, ok) if o_]
    counters[1] += int(ok.sum())
    pos = np.zeros_like(cm, dtype=np.float32)
    pos[:, 1:] = cm[:, :-1]
    diff = np.diff(pos, axis=1, prepend=np.zeros((cm.shape[0], 1), dtype=np.float32))
    daily = pos * r.astype(np.float32) - np.abs(diff) * np.float32(1e-4)
    tr_ = daily[:, tr_mask].astype(np.float64)
    te = daily[:, ~tr_mask].astype(np.float64)
    tsd = tr_.std(axis=1); osd = te.std(axis=1)
    ts = np.where(tsd > 0, tr_.mean(axis=1) / np.where(tsd == 0, 1, tsd) * SQ, 0.0)
    os_ = np.where(osd > 0, te.mean(axis=1) / np.where(osd == 0, 1, osd) * SQ, 0.0)
    eq = np.cumprod(1 + te, axis=1)
    peak = np.maximum.accumulate(eq, axis=1)
    dd = (eq / np.where(peak == 0, 1, peak) - 1).min(axis=1)
    cagr = (eq[:, -1] ** (252 / (~tr_mask).sum()) - 1) * 100
    for i in range(cm.shape[0]):
        rec = {"train_sharpe": round(float(ts[i]), 2), "oos_sharpe": round(float(os_[i]), 2),
               "oos_cagr_pct": round(float(cagr[i]), 2), "oos_dd_pct": round(float(dd[i]) * 100, 1),
               "days_on": int(days_on[ok][i])}
        if len(top_train) < 15 or ts[i] > top_train[-1][0]:
            top_train.append((float(ts[i]), tags[i], rec)); top_train.sort(key=lambda x: -x[0]); del top_train[15:]
        if len(top_oos) < 15 or os_[i] > top_oos[-1][0]:
            top_oos.append((float(os_[i]), tags[i], rec)); top_oos.sort(key=lambda x: -x[0]); del top_oos[15:]
        if ts[i] > 1.67 and os_[i] > 1.67:
            beaters[tags[i]] = rec


for i in range(0, len(keys), CH):
    eval_batch(conds[i:i + CH], keys[i:i + CH])
print(f"singles done scored={counters[1]}", flush=True)

for op in ("and", "or"):
    for i in range(len(keys) - 1):
        ci = conds[i]
        chunks, tags_c = [], []
        for j in range(i + 1, len(keys)):
            chunks.append(ci & conds[j] if op == "and" else ci | conds[j])
            tags_c.append(f"{keys[i]}{'&' if op=='and' else '|'}{keys[j]}")
            if len(chunks) == CH:
                eval_batch(np.array(chunks, dtype=bool), tags_c); chunks, tags_c = [], []
        if chunks:
            eval_batch(np.array(chunks, dtype=bool), tags_c)
    print(f"{op.upper()} pairs done scored={counters[1]}", flush=True)

NR = 1_500_000
smp = rng.integers(0, len(keys), size=(NR, 3))
for s in range(0, NR, CH):
    b = smp[s:s + CH]
    cm = conds[b[:, 0]] & conds[b[:, 1]] & conds[b[:, 2]]
    tags = [f"{keys[a]}&{keys[b2]}&{keys[c2]}" for a, b2, c2 in b]
    eval_batch(cm, tags)
    if s % 300000 == 0:
        print(f"triple s={s}/{NR} scored={counters[1]}", flush=True)
NR = 1_500_000
smp = rng.integers(0, len(keys), size=(NR, 4))
for s in range(0, NR, CH):
    b = smp[s:s + CH]
    cm = conds[b[:, 0]] & conds[b[:, 1]] & conds[b[:, 2]] & conds[b[:, 3]]
    tags = [f"{keys[a]}&{keys[b2]}&{keys[c2]}&{keys[d]}" for a, b2, c2, d in b]
    eval_batch(cm, tags)
    if s % 300000 == 0:
        print(f"quad s={s}/{NR} scored={counters[1]}", flush=True)
NR = 1_000_000
smp = rng.integers(0, len(keys), size=(NR, 2))
for s in range(0, NR, CH):
    b = smp[s:s + CH]
    a1, a2 = conds[b[:, 0]], conds[b[:, 1]]
    for blk, sp in ((a1 & ~a2, "&~"), (a1 ^ a2, "^")):
        tags = [f"{keys[x]}{sp}{keys[y]}" for x, y in b]
        eval_batch(blk, tags)
    if s % 300000 == 0:
        print(f"NOT/XOR s={s}/{NR} scored={counters[1]}", flush=True)
NR = 1_000_000
smp = rng.integers(0, len(keys), size=(NR, 3))
for s in range(0, NR, CH):
    b = smp[s:s + CH]
    cm = conds[b[:, 0]].astype(np.int8) + conds[b[:, 1]] + conds[b[:, 2]]
    tags = [f"V2of3:{keys[a]}+{keys[b2]}+{keys[c2]}" for a, b2, c2 in b]
    eval_batch(cm >= 2, tags)
    if s % 300000 == 0:
        print(f"vote s={s}/{NR} scored={counters[1]}", flush=True)

tt = [{"tag": t, **rec} for _, t, rec in sorted(top_train, key=lambda x: -x[0])]
oo = [{"tag": t, **rec} for _, t, rec in sorted(top_oos, key=lambda x: -x[0])]
res = {"meta": {"new_indicator_classes": 17, "new_atom_pool": len(keys),
                "variants_tested": counters[0] + counters[1], "variants_scored": counters[1],
                "train": "1996-2016", "oos": "2017-2026 (10y)", "cost": "1bp batch rig",
                "beat_bar": "train>1.67 AND oos>1.67", "beat_count": len(beaters),
                "multiple_testing": "~6M sampled variants - any beat is candidate only"},
       "beat_found": beaters if beaters else "NONE",
       "top15_train": tt, "top15_oos": oo}
print("TOTAL tested:", res["meta"]["variants_tested"], "scored:", counters[1], "beat_count:", len(beaters), flush=True)
for x in tt[:6]: print("TRAIN-TOP", x, flush=True)
for x in oo[:6]: print("OOS-TOP", x, flush=True)
out = os.path.join(REPO, "harness/data/exp413_batch2grid.json")
json.dump(res, open(out, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("DONE", flush=True)
