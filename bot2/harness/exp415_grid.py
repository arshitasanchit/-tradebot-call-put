#!/usr/bin/env python3
"""exp415: MQL4/5 + Pine NEW-FAMILY grid — 8 families mined from 393 MetaTrader/
TradingView repos (list: harness/data/exp415_mqlpine_repolist.txt, vocab:
exp415_mql_pine_vocab_b1/b2.json). Faithful daily translations:
DeMarker, ALMA, BearsPower, BullsPower, OsMA(MACD hist), Gator, SWMA, CoG(Ehlers).
Grid: singles + ALL pairwise AND/OR + sampled triples/quads + NOT/XOR + voting.
Same honest rig + BEAT bar. Output: harness/data/exp415_mqlpine_grid.json
MULTIPLE-TESTING note: ~6M sampled variants; any beat = candidate only.
"""
import json, os
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
rng = np.random.default_rng(615)

spy = pd.read_csv(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
spy.columns = [c.lower() for c in spy.columns]
spy["date"] = pd.to_datetime(spy["date"])
spy = spy.set_index("date").sort_index()
c = spy["close"].values.astype(float).copy()
h = spy["high"].values.astype(float).copy()
l = spy["low"].values.astype(float).copy()
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)
idx = pd.DatetimeIndex(spy.index)
tr_mask = np.asarray(idx < "2017-01-01")
SQ = np.sqrt(252)
S = pd.Series(c)
ema = lambda p: S.ewm(span=p, adjust=False).mean().values

atoms = {}


def add(tag, cond):
    cond = np.nan_to_num(np.asarray(cond, dtype=float), nan=0.0) > 0
    cnt = int(cond.sum())
    if 50 <= cnt <= int(0.95 * n):
        atoms[tag] = cond


# --- DeMarker (14) ---
P = 14
demax = np.zeros(n); demin = np.zeros(n)
dh = np.diff(h, prepend=h[0]); dl = np.diff(l, prepend=l[0])
demax[1:] = np.where(dh[1:] > 0, dh[1:], 0.0)
demin[1:] = np.where(dl[1:] < 0, -dl[1:], 0.0)
smax = pd.Series(demax).rolling(P).sum().values
smin = pd.Series(demin).rolling(P).sum().values
dem = smax / np.where(smax + smin == 0, 1, smax + smin)
add("DEMARKER>0.7", dem > 0.7)
add("DEMARKER<0.3", dem < 0.3)
add("DEMARKER>0.5", dem > 0.5)
add("DEMARKERrising", dem > np.roll(dem, 5))

# --- ALMA (Arnaud Legoux MA, window 21, offset 0.85, sigma 6) ---
W, OFF, SIG = 21, 0.85, 6.0
m = OFF * (W - 1)
s_ = W / SIG
wsum = 0.0; weights = np.zeros(W)
for i in range(W):
    weights[i] = np.exp(-((i - m) ** 2) / (2 * s_ * s_))
    wsum += weights[i]
weights /= wsum
alma = np.full(n, np.nan)
cv = S.values
for i in range(W - 1, n):
    alma[i] = np.dot(cv[i - W + 1:i + 1][::-1], weights)
add("ALMA>", c > alma)
add("ALMA<", c < alma)
add("ALMAxUP", (c > alma) & (np.roll(c, 1) <= np.roll(alma, 1)))
add("ALMAxDN", (c < alma) & (np.roll(c, 1) >= np.roll(alma, 1)))

# --- BearsPower / BullsPower (13) ---
e13 = ema(13)
bears = l - e13
bulls = h - e13
add("BEARS<-atr", bears < -pd.Series(h - l).ewm(alpha=1/13, adjust=False).mean().values)
add("BEARS<0", bears < 0)
add("BULLS>atr", bulls > pd.Series(h - l).ewm(alpha=1/13, adjust=False).mean().values)
add("BULLS>0", bulls > 0)
add("BULLS-(-BEARS)>atr", (bulls - bears) > pd.Series(h - l).ewm(alpha=1/13, adjust=False).mean().values)

# --- OsMA (MACD histogram 12/26/9) ---
macd_line = ema(12) - ema(26)
sig9 = pd.Series(macd_line).ewm(span=9, adjust=False).mean().values
hist = macd_line - sig9
add("OSMA>0", hist > 0)
add("OSMA<0", hist < 0)
add("OSMAxUP", (hist > 0) & (np.roll(hist, 1) <= 0))
add("OSMAxDN", (hist < 0) & (np.roll(hist, 1) >= 0))
add("OSMAslope>0", hist > np.roll(hist, 3))

# --- Gator (Alligator oscillator: |jaw-teeth| and |teeth-lips| activity) ---
jaw = pd.Series(hl2_ := (h + l) / 2).rolling(13).mean().shift(8).values
teeth = pd.Series(hl2_).rolling(8).mean().shift(5).values
lips = pd.Series(hl2_).rolling(5).mean().shift(3).values
g_up = np.abs(jaw - teeth)
g_dn = np.abs(teeth - lips)
add("GATORup_rise", g_up > np.roll(g_up, 1))
add("GATORdn_rise", g_dn > np.roll(g_dn, 1))
add("GATORboth_rise", (g_up > np.roll(g_up, 1)) & (g_dn > np.roll(g_dn, 1)))
add("GATORsleep", (g_up < np.roll(g_up, 3)) & (g_dn < np.roll(g_dn, 3)))

# --- SWMA (symmetric weighted [1,3,3,1]/8 on close) ---
swma = (1 * np.roll(c, 3) + 3 * np.roll(c, 2) + 3 * np.roll(c, 1) + 1 * c) / 8.0
add("SWMA>", c > swma)
add("SWMA<", c < swma)
add("SWMAxUP", (c > swma) & (np.roll(c, 1) <= np.roll(swma, 1)))

# --- CoG (Ehlers center of gravity, 10) ---
P = 10
num = np.zeros(n); den = np.zeros(n)
cs = S.values
for i in range(1, P):
    num += i * np.concatenate([np.full(i, cs[0]), cs[:-i]])
    den += np.concatenate([np.full(i, cs[0]), cs[:-i]])
cg = -num / np.where(den == 0, 1, den)
add("COG>lag1", cg > np.roll(cg, 1))
add("COG<lag1", cg < np.roll(cg, 1))
add("COGxUP", (cg > np.roll(cg, 1)) & (np.roll(cg, 1) <= np.roll(cg, 2)))
add("COGxDN", (cg < np.roll(cg, 1)) & (np.roll(cg, 1) >= np.roll(cg, 2)))

keys = sorted(atoms.keys())
conds = np.array([atoms[k] for k in keys], dtype=bool)
print(f"exp415 MQL/Pine new-atom pool: {len(keys)}", flush=True)

top_train, top_oos, beaters = [], [], {}
counters = [0, 0]
CH = 4000


def eval_batch(cm, tags):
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
res = {"meta": {"new_families": 8, "new_atom_pool": len(keys),
                "variants_tested": counters[0] + counters[1], "variants_scored": counters[1],
                "train": "1996-2016", "oos": "2017-2026 (10y)", "cost": "1bp batch rig",
                "beat_bar": "train>1.67 AND oos>1.67", "beat_count": len(beaters),
                "multiple_testing": "~6M sampled variants - any beat is candidate only"},
       "beat_found": beaters if beaters else "NONE",
       "top15_train": tt, "top15_oos": oo}
print("TOTAL tested:", res["meta"]["variants_tested"], "scored:", counters[1], "beat_count:", len(beaters), flush=True)
for x in tt[:6]: print("TRAIN-TOP", x, flush=True)
for x in oo[:6]: print("OOS-TOP", x, flush=True)
out = os.path.join(REPO, "harness/data/exp415_mqlpine_grid.json")
json.dump(res, open(out, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("DONE", flush=True)
