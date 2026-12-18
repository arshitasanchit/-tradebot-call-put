#!/usr/bin/env python3
"""exp412: NEW-VOCAB round - 25+ indicator classes mined from 740 GitHub repos that the
798-atom pool did NOT cover. Faithful daily translations:
Aroon, AD/ADOSC(Chaikin), PPO, APO, BOP, OBV, TSF, LinReg slope, TEMA, DEMA, TRIMA,
UltOsc, StochRSI, VWMA, HMA, Donchian-mid, Alligator, Ichimoku, Williams fractal,
Z-score, Vortex, Fisher, Choppiness, Force Index, EOM, Coppock, KST, RVI, Chandelier, ADXR.
Grid: singles + ALL pairwise AND/OR + sampled triples/quads + NOT pairs + voting.
Same honest rig + BEAT bar. Output: harness/data/exp412_newvocab.json
"""
import json, os, itertools
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
rng = np.random.default_rng(555)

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
wma = lambda x, p: pd.Series(x).rolling(p).apply(lambda w: np.dot(w, np.arange(1, p + 1)[::-1] / np.arange(1, p + 1)[::-1].sum()), raw=True).values if False else pd.Series(x).rolling(p).apply(lambda w: np.average(w, weights=np.arange(1, p + 1)), raw=True).values

atoms = {}


def add(tag, cond):
    cond = np.nan_to_num(np.asarray(cond, dtype=float), nan=0.0) > 0
    cnt = int(cond.sum())
    if 50 <= cnt <= int(0.95 * n):
        atoms[tag] = cond


tr = np.maximum.reduce([h - l, np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1))])
tr[0] = h[0] - l[0]

# --- Aroon ---
for p in (14, 25):
    bars_hi = pd.Series(h).rolling(p + 1, min_periods=1).apply(lambda w: p - int(np.argmax(w)), raw=True).values
    bars_lo = pd.Series(l).rolling(p + 1, min_periods=1).apply(lambda w: p - int(np.argmin(w)), raw=True).values
    a_up = 100 * (p - bars_hi) / p
    a_dn = 100 * (p - bars_lo) / p
    add(f"AROON{p}up>70", a_up > 70)
    add(f"AROON{p}dn>70", a_dn > 70)
    add(f"AROON{p}up>dn", a_up > a_dn)
    add(f"AROON{p}up>90", a_up > 90)

# --- AD / ADOSC (Chaikin) ---
clv = ((c - l) - (h - c)) / np.where(h - l == 0, 1, h - l)
ad = np.cumsum(clv * vol)
add("AD>ema20", ad > pd.Series(ad).ewm(span=20, adjust=False).mean().values)
add("ADslope10>0", ad > np.roll(ad, 10))
adosc = pd.Series(ad).diff().ewm(span=3, adjust=False).mean().values - pd.Series(ad).diff().ewm(span=10, adjust=False).mean().values
add("ADOSC>0", adosc > 0)
add("ADOSC<0", adosc < 0)

# --- PPO / APO ---
for f, s_ in ((12, 26), (5, 20), (8, 21)):
    e1, e2 = ema(f), ema(s_)
    ppo = (e1 - e2) / np.where(e2 == 0, 1, e2) * 100
    sig = pd.Series(ppo).ewm(span=9, adjust=False).mean().values
    add(f"PPO{f}_{s_}>0", ppo > 0)
    add(f"PPO{f}_{s_}xUP", (ppo > sig) & (np.roll(ppo, 1) <= np.roll(sig, 1)))
    apo = e1 - e2
    add(f"APO{f}_{s_}>0", apo > 0)

# --- BOP ---
bop = (c - o) / np.where(h - l == 0, 1, h - l)
for p in (14, 20):
    bm = pd.Series(bop).rolling(p).mean().values
    add(f"BOP{p}>0", bm > 0)
    add(f"BOP{p}<0", bm < 0)

# --- OBV ---
obv = np.cumsum(np.sign(np.diff(c, prepend=c[0])) * vol)
add("OBV>ema20", obv > pd.Series(obv).ewm(span=20, adjust=False).mean().values)
add("OBV>slope10", obv > np.roll(obv, 10))

# --- TSF / LinReg slope ---
def linreg_ts(x, p):
    t = np.arange(p)
    tm = t.mean(); tvar = ((t - tm) ** 2).sum()
    def f(w):
        b = ((t - tm) * (w - w.mean())).sum() / tvar
        return w[-1] + b
    return pd.Series(x).rolling(p).apply(f, raw=True).values

def linreg_slope(x, p):
    t = np.arange(p)
    tm = t.mean(); tvar = ((t - tm) ** 2).sum()
    return pd.Series(x).rolling(p).apply(lambda w: ((t - tm) * (w - w.mean())).sum() / tvar, raw=True).values

for p in (10, 14, 25):
    tsf = linreg_ts(c, p)
    add(f"TSF{p}>price", tsf > c)
    sl = linreg_slope(c, p)
    add(f"LRSLOPE{p}>0", sl > 0)
    add(f"LRSLOPE{p}<0", sl < 0)

# --- TEMA / DEMA / TRIMA ---
def dema(p):
    e1 = pd.Series(c).ewm(span=p, adjust=False).mean()
    e2 = e1.ewm(span=p, adjust=False).mean()
    return (2 * e1 - e2).values

def tema(p):
    e1 = pd.Series(c).ewm(span=p, adjust=False).mean()
    e2 = e1.ewm(span=p, adjust=False).mean()
    e3 = e2.ewm(span=p, adjust=False).mean()
    return (3 * e1 - 3 * e2 + e3).values

for p in (10, 21, 30):
    add(f"TEMA{p}>price", tema(p) > c)
    add(f"DEMA{p}>price", dema(p) > c)
    trima = S.rolling(p).mean().rolling(p).mean().values
    add(f"TRIMA{p}>price", trima > c)

# --- UltOsc ---
bp = c - np.minimum(l, np.roll(c, 1)); bp[0] = 0
for p1, p2, p3 in ((7, 14, 28), (5, 10, 20)):
    s1b = pd.Series(bp).rolling(p1).sum(); s1t = pd.Series(tr).rolling(p1).sum()
    s2b = pd.Series(bp).rolling(p2).sum(); s2t = pd.Series(tr).rolling(p2).sum()
    s3b = pd.Series(bp).rolling(p3).sum(); s3t = pd.Series(tr).rolling(p3).sum()
    uo = 100 * (4 * s1b / np.where(s1t == 0, 1, s1t) + 2 * s2b / np.where(s2t == 0, 1, s2t) + s3b / np.where(s3t == 0, 1, s3t)) / 7
    add(f"ULTOSC<{30}_{'_'.join(map(str,(p1,p2,p3)))}", uo < 30)
    add(f"ULTOSC>{70}_{'_'.join(map(str,(p1,p2,p3)))}", uo > 70)

# --- StochRSI ---
for rp in (14,):
    d = np.diff(c, prepend=c[0])
    g = np.where(d > 0, d, 0.0); lo = np.where(d < 0, -d, 0.0)
    ag = pd.Series(g).ewm(alpha=1 / rp, adjust=False).mean()
    al = pd.Series(lo).ewm(alpha=1 / rp, adjust=False).mean()
    rv = (100 - 100 / (1 + ag / al.replace(0, np.inf))).values
    rlo = pd.Series(rv).rolling(rp).min().values
    rhi = pd.Series(rv).rolling(rp).max().values
    srsi = (rv - rlo) / np.where(rhi - rlo == 0, 1, rhi - rlo) * 100
    add("STOCHRSI<20", srsi < 20)
    add("STOCHRSI>80", srsi > 80)

# --- VWMA ---
for p in (10, 20, 50):
    vwma = (S * pd.Series(vol)).rolling(p).sum() / pd.Series(vol).rolling(p).sum()
    add(f"VWMA{p}>price", vwma > c)
    add(f"VWMA{p}<price", vwma < c)

# --- HMA ---
for p in (16, 21, 55):
    w1 = wma(c, p // 2); w2 = wma(c, p)
    raw = 2 * w1 - w2
    hma = wma(np.nan_to_num(raw, nan=0.0), max(2, int(np.sqrt(p))))
    add(f"HMA{p}UP", (c > hma) & (hma > np.roll(hma, 1)))
    add(f"HMA{p}DN", c < hma)

# --- Donchian mid ---
for p in (20, 55):
    dc_h = pd.Series(h).rolling(p).max().values
    dc_l = pd.Series(l).rolling(p).min().values
    mid = (dc_h + dc_l) / 2
    add(f"DONMID{p}>price", mid > c)
    add(f"DONBRK{p}UP", c > np.roll(dc_h, 1))

# --- Alligator ---
def smma(x, p):
    return pd.Series(x).ewm(alpha=1 / p, adjust=False).mean().values

jaw = np.roll(smma(c, 13), 8); teeth = np.roll(smma(c, 8), 5); lips = np.roll(smma(c, 5), 3)
add("GATORfeed", (lips > teeth) & (teeth > jaw))
add("GATORsleep", (np.abs(lips - jaw) / c) < 0.01)

# --- Ichimoku ---
tenkan = (pd.Series(h).rolling(9).max() + pd.Series(l).rolling(9).min()).values / 2
kijun = (pd.Series(h).rolling(26).max() + pd.Series(l).rolling(26).min()).values / 2
spanA = np.roll((tenkan + kijun) / 2, 26)
spanB = np.roll((pd.Series(h).rolling(52).max() + pd.Series(l).rolling(52).min()).values / 2, 26)
cloud_top = np.maximum(spanA, spanB); cloud_bot = np.minimum(spanA, spanB)
add("ICHIcloudUP", c > cloud_top)
add("ICHIcloudDN", c < cloud_bot)
add("ICHItenkan>kijun", tenkan > kijun)

# --- Williams fractal direction (simplified state) ---
fu = (h == pd.Series(h).rolling(5, center=True).max().values)
fd = (l == pd.Series(l).rolling(5, center=True).min().values)
fu[-2:] = False; fd[-2:] = False
ev = np.where(np.roll(fu, 2), 1.0, np.where(np.roll(fd, 2), 0.0, np.nan))
frac_state = pd.Series(ev).ffill().fillna(0).values
add("FRACTup", frac_state > 0)
add("FRACTdn", frac_state < 1)

# --- Z-score ---
for p in (20, 50):
    z = (c - sma(p)) / np.where(S.rolling(p).std() == 0, 1, S.rolling(p).std())
    add(f"Z{p}<-2", z < -2)
    add(f"Z{p}>2", z > 2)
    add(f"Z{p}abs<1", np.abs(z) < 1)

# --- Vortex ---
vm_p = np.abs(h - np.roll(l, 1)); vm_m = np.abs(l - np.roll(h, 1))
for p in (14, 21):
    vip = pd.Series(vm_p).rolling(p).sum() / pd.Series(tr).rolling(p).sum()
    vim = pd.Series(vm_m).rolling(p).sum() / pd.Series(tr).rolling(p).sum()
    add(f"VORTEX{p}plus", vip > vim)
    add(f"VORTEX{p}minus", vim > vip)

# --- Fisher transform ---
for p in (9, 13):
    hl2 = (h + l) / 2
    mid = pd.Series(hl2).rolling(p).max().values - pd.Series(hl2).rolling(p).min().values
    pos = (hl2 - pd.Series(hl2).rolling(p).min().values) / np.where(mid == 0, 1, mid)
    x = 2 * pos - 1
    fisher = 0.5 * np.log(np.where((1 + x) / np.where(1 - x == 0, 1, 1 - x) <= 0, 1e-9, (1 + x) / np.where(1 - x == 0, 1, 1 - x)))
    add(f"FISHER{p}>0", fisher > 0)
    add(f"FISHER{p}<0", fisher < 0)

# --- Choppiness ---
for p in (14,):
    atr_sum = pd.Series(tr).rolling(p).sum()
    hh = pd.Series(h).rolling(p).max(); ll = pd.Series(l).rolling(p).min()
    rng_hl = hh - ll
    chop = 100 * np.log10(atr_sum / np.where(rng_hl == 0, 1e-9, rng_hl)) / np.log10(p)
    add(f"CHOP{p}<38", chop < 38.2)
    add(f"CHOP{p}>61", chop > 61.8)

# --- Force index / EOM ---
fi = pd.Series(np.diff(c, prepend=c[0]) * vol).ewm(span=13, adjust=False).mean().values
add("FORCE13>0", fi > 0)
add("FORCE13<0", fi < 0)
box = np.where(vol == 0, 1e-9, vol / 1e8)
em = ((h + l) / 2 - (np.roll(h, 1) + np.roll(l, 1)) / 2) / np.where(box == 0, 1e-9, box)
add("EOM14>0", pd.Series(em).rolling(14).sum().values > 0)

# --- Coppock / KST ---
roc14 = pd.Series(c).pct_change(252 // 12).values
roc11 = pd.Series(c).pct_change(231 // 21).values
w10 = wma(np.nan_to_num(roc14 + roc11, nan=0.0), 10)
add("COPPOCK>0", w10 > 0)
add("COPPOCKturnUP", (w10 > np.roll(w10, 1)) & (np.roll(w10, 1) <= np.roll(w10, 2)))
k1 = pd.Series(c).pct_change(10).rolling(10).mean().values
k2 = pd.Series(c).pct_change(30).rolling(10).mean().values
k3 = pd.Series(c).pct_change(78).rolling(10).mean().values
k4 = pd.Series(c).pct_change(195).rolling(15).mean().values
kst = 1 * k1 + 2 * k2 + 3 * k3 + 4 * k4
add("KST>signal", kst > pd.Series(kst).ewm(span=9, adjust=False).mean().values)

# --- RVI ---
num = pd.Series(((c - o) + 2 * (np.roll(c, 1) - np.roll(o, 1)) + 2 * (np.roll(c, 2) - np.roll(o, 2)) + (np.roll(c, 3) - np.roll(o, 3)))).rolling(10).sum()
den = pd.Series(((h - l) + 2 * (np.roll(h, 1) - np.roll(l, 1)) + 2 * (np.roll(h, 2) - np.roll(l, 2)) + (np.roll(h, 3) - np.roll(l, 3)))).rolling(10).sum()
rvi = num / np.where(den == 0, 1e-9, den)
add("RVI>0", rvi > 0)
add("RVI<0", rvi < 0)

# --- Chandelier ---
atr22 = pd.Series(tr).ewm(alpha=1 / 22, adjust=False).mean().values
chand = pd.Series(h).rolling(22).max().values - 3 * atr22
add("CHANDELIERlong", c > chand)
atr14 = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().values
add("ATRpct<2", (atr14 / c * 100) < 2)
add("ATRpct>3", (atr14 / c * 100) > 3)

# --- Correl(close, volume) ---
def roll_corr(x, y, p):
    xs = pd.Series(x); ys = pd.Series(y)
    mx = xs.rolling(p).mean(); my = ys.rolling(p).mean()
    sx = xs.rolling(p).std(); sy = ys.rolling(p).std()
    cov = ((xs - mx) * (ys - my)).rolling(p).mean()
    return (cov / (sx * sy)).values

cc = roll_corr(c, vol, 20)
add("CORRcv<-0.3", cc < -0.3)
add("CORRcv>0.3", cc > 0.3)

# --- ADXR/DX ---
for p in (14,):
    up = np.diff(h, prepend=h[0]); dn = -np.diff(l, prepend=l[0])
    plus_dm = np.where((up > dn) & (up > 0), up, 0.0)
    minus_dm = np.where((dn > up) & (dn > 0), dn, 0.0)
    atrp = pd.Series(tr).ewm(alpha=1 / p, adjust=False).mean().values
    pdi = 100 * pd.Series(plus_dm).ewm(alpha=1 / p, adjust=False).mean().values / np.where(atrp == 0, 1, atrp)
    mdi = 100 * pd.Series(minus_dm).ewm(alpha=1 / p, adjust=False).mean().values / np.where(atrp == 0, 1, atrp)
    dx = 100 * np.abs(pdi - mdi) / np.where(pdi + mdi == 0, 1, pdi + mdi)
    adx = pd.Series(dx).ewm(alpha=1 / p, adjust=False).mean().values
    adxr = (adx + np.roll(adx, p)) / 2
    add(f"ADXR{p}>20", adxr > 20)
    add(f"ADXR{p}>ADX", adxr > adx)

keys = sorted(atoms.keys())
conds = np.array([atoms[k] for k in keys], dtype=bool)
print(f"new-atom pool: {len(keys)}", flush=True)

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
    cm = cm[ok]; tags = [t for t, o in zip(tags, ok) if o]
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

for i in range(len(keys) - 1):
    ci = conds[i]
    chunks, tags_c = [], []
    for j in range(i + 1, len(keys)):
        chunks.append(ci & conds[j]); tags_c.append(f"{keys[i]}&{keys[j]}")
        if len(chunks) == CH:
            eval_batch(np.array(chunks, dtype=bool), tags_c); chunks, tags_c = [], []
    if chunks:
        eval_batch(np.array(chunks, dtype=bool), tags_c)
print(f"AND pairs done scored={counters[1]}", flush=True)

for i in range(len(keys) - 1):
    ci = conds[i]
    chunks, tags_c = [], []
    for j in range(i + 1, len(keys)):
        chunks.append(ci | conds[j]); tags_c.append(f"{keys[i]}|{keys[j]}")
        if len(chunks) == CH:
            eval_batch(np.array(chunks, dtype=bool), tags_c); chunks, tags_c = [], []
    if chunks:
        eval_batch(np.array(chunks, dtype=bool), tags_c)
print(f"OR pairs done scored={counters[1]}", flush=True)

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
# voting 2of3 sampled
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
res = {"meta": {"new_indicator_classes": 30, "new_atom_pool": len(keys),
                "variants_tested": counters[0] + counters[1], "variants_scored": counters[1],
                "train": "1996-2016", "oos": "2017-2026 (10y)", "cost": "1bp batch rig",
                "beat_bar": "train>1.67 AND oos>1.67", "beat_count": len(beaters)},
       "beat_found": beaters if beaters else "NONE",
       "top15_train": tt, "top15_oos": oo}
print("TOTAL tested:", res["meta"]["variants_tested"], "scored:", counters[1], "beat_count:", len(beaters), flush=True)
for x in tt[:6]: print("TRAIN-TOP", x, flush=True)
for x in oo[:6]: print("OOS-TOP", x, flush=True)
out = os.path.join(REPO, "harness/data/exp412_newvocab.json")
json.dump(res, open(out, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("DONE", flush=True)
