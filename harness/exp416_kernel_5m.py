#!/usr/bin/env python3
"""exp416 KERNEL A: 5-minute intraday combo grid on SPY 10y 5m (Kaggle).
NEW DATA DIMENSION: all prior 4.48 crore tests were daily bars; this is the
first systematic intraday combo hunt.
Data: /kaggle/input/spy-hunt-data/spy_10y_5m.csv (2016-12-05 .. 2026-11-25, 210,622 bars).
Split: train 2016-12-01..2021-12-31, OOS 2022-01-01..end. Cost 1bp per position change.
1-bar lag (signal at bar t trades bar t+1). Sharpe annualized sqrt(252*78).
BEAT bar: train Sharpe > 1.67 AND OOS Sharpe > 1.67 (bot = 1.67/12y daily, dd -11.3%).
Grid: singles + ALL pairwise AND/OR + 1.5M sampled triples + 1.5M quads + 1M NOT/XOR
+ 1M 2of3 voting = ~6.0M variants (CH=400, full grid, no cuts).
Partial saves every 1M variants -> /kaggle/working/exp416_5m_grid.json (timeout-proof).
MULTIPLE-TESTING sach: ~6M sampled variants; any beat = candidate only.
"""
import json, os
import numpy as np
import pandas as pd

rng = np.random.default_rng(616)
DATA = "/kaggle/input/datasets/saanchitkannsra/spy-hunt-data/spy_10y_5m.csv"
OUT = "/kaggle/working/exp416_5m_grid.json"

d = pd.read_csv(DATA)
d.columns = [c.lower() for c in d.columns]
d["ts"] = pd.to_datetime(d["timestamp"], utc=True)
d = d.sort_values("ts").reset_index(drop=True)
c = d["close"].values.astype(np.float64)
h = d["high"].values.astype(np.float64)
l = d["low"].values.astype(np.float64)
o = d["open"].values.astype(np.float64)
vol = d["volume"].values.astype(np.float64)
ts = d["ts"]
n = len(c)
r = np.zeros(n); r[1:] = c[1:] / c[:-1] - 1

dates = ts.dt.date.values
ut = ts.dt.hour * 60 + ts.dt.minute  # UTC minutes
day_ids = pd.factorize(dates)[0]
first_bar = np.zeros(n, dtype=bool); first_bar[1:] = day_ids[1:] != day_ids[:-1]
day_idx = np.cumsum(first_bar) - 1
n_days = day_idx[-1] + 1
bars_per_day = 78
tr_mask = (ts.dt.year < 2022).values
SQ = np.sqrt(252 * bars_per_day)
S = pd.Series(c)
ema = lambda p: S.ewm(span=p, adjust=False).mean().values
sma = lambda p: S.rolling(p).mean().values

atoms = {}

def add(tag, cond):
    cond = np.nan_to_num(np.asarray(cond, dtype=np.float64), nan=0.0) > 0
    cnt = int(cond.sum())
    if 50 <= cnt <= int(0.95 * n):
        atoms[tag] = cond

# day-context (uses only same-day/prev-day info = causal)
day_open = np.zeros(n); day_high = np.full(n, -1e18); day_low = np.full(n, 1e18)
prev_close = np.zeros(n); prev_high = np.zeros(n); prev_low = np.zeros(n)
for i in range(n):
    di = day_idx[i]
    if first_bar[i]:
        day_open[i] = o[i]; day_high[i] = h[i]; day_low[i] = l[i]
    else:
        day_open[i] = day_open[i - 1]
        day_high[i] = max(day_high[i - 1], h[i])
        day_low[i] = min(day_low[i - 1], l[i])
last_of_day = np.zeros(n, dtype=bool); last_of_day[:-1] = first_bar[1:]; last_of_day[-1] = True
for i in range(n):
    if first_bar[i] and i > 0:
        prev_close[i] = c[i - 1]; prev_high[i] = day_high[i - 1]; prev_low[i] = day_low[i - 1]
    elif not first_bar[i] and i > 0:
        prev_close[i] = prev_close[i - 1]; prev_high[i] = prev_high[i - 1]; prev_low[i] = prev_low[i - 1]
prev_close[0] = c[0]; prev_high[0] = h[0]; prev_low[0] = l[0]
gap = np.where(prev_close > 0, o / prev_close - 1, 0.0)
day_range = np.where(day_high > day_low, day_high - day_low, 1e-9)
pos_in_day = (c - day_low) / day_range

# --- momentum / mean-reversion atoms ---
for p in (14, 84):
    de = np.diff(c, prepend=c[0])
    up = pd.Series(np.where(de > 0, de, 0.0)).ewm(alpha=1 / p, adjust=False).mean().values
    dn = pd.Series(np.where(de < 0, -de, 0.0)).ewm(alpha=1 / p, adjust=False).mean().values
    rsi = 100 * up / np.where(up + dn == 0, 1, up + dn)
    add(f"RSI{p}<20", rsi < 20); add(f"RSI{p}>80", rsi > 80)
    add(f"RSI{p}<30", rsi < 30); add(f"RSI{p}>70", rsi > 70)

for f, s_ in ((50, 200), (12, 26), (21, 55)):
    add(f"EMA{f}>EMA{s_}", ema(f) > ema(s_))
    add(f"EMA{f}<EMA{s_}", ema(f) < ema(s_))

mids = sma(20); sd = pd.Series(c).rolling(20).std().values
pb = (c - mids) / np.where(2 * sd == 0, 1, 2 * sd)
add("BBpb<-1", pb < -1); add("BBpb>1", pb > 1); add("BBpb<-2", pb < -2); add("BBpb>2", pb > 2)

for p in (14, 78):
    hh = pd.Series(h).rolling(p).max().values
    ll = pd.Series(l).rolling(p).min().values
    st = 100 * (c - ll) / np.where(hh - ll == 0, 1, hh - ll)
    add(f"STOCH{p}<10", st < 10); add(f"STOCH{p}>90", st > 90)

roc = lambda p: np.concatenate([np.zeros(p), c[p:] / c[:-p] - 1])
add("ROC12>0.0005", roc(12) > 0.0005); add("ROC12<-0.0005", roc(12) < -0.0005)
add("ROC78>0.002", roc(78) > 0.002); add("ROC78<-0.002", roc(78) < -0.002)

tp = (h + l + c) / 3
mfm = (c - l - (h - c)) / np.where(h - l == 0, 1, h - l)
mfl = mfm * vol
ad = np.cumsum(mfl)
add("ADslope>slopeMA", ad > pd.Series(ad).rolling(78).mean().values)

volma = pd.Series(vol).rolling(78).mean().values
volz = (vol - volma) / np.where(pd.Series(vol).rolling(78).std().values == 0, 1, pd.Series(vol).rolling(78).std().values)
add("VOLz>2", volz > 2); add("VOLz<-1", volz < -1)

# --- intraday structure atoms ---
add("GAP>0.3%", gap > 0.003); add("GAP<-0.3%", gap < -0.003); add("GAPflat", np.abs(gap) < 0.001)
add("POSday>0.9", pos_in_day > 0.9); add("POSday<0.1", pos_in_day < 0.1)
add("POSday>0.5", pos_in_day > 0.5); add("POSday<0.5", pos_in_day < 0.5)
# first-30min opening range (bars 1..6 of day), causal from bar 7 of each day
orh = np.zeros(n); orl = np.zeros(n); in_or_ok = np.zeros(n, dtype=bool)
day_bar_num = np.arange(n)
run = 0
for i in range(n):
    run = run + 1 if not first_bar[i] else 1
    day_bar_num[i] = run
orh_arr = np.zeros(n); orl_arr = np.zeros(n)
cur_h = np.nan; cur_l = np.nan
for i in range(n):
    if first_bar[i]:
        cur_h = h[i]; cur_l = l[i]
    elif day_bar_num[i] <= 6:
        cur_h = max(cur_h, h[i]); cur_l = min(cur_l, l[i])
    orh_arr[i] = cur_h; orl_arr[i] = cur_l
or_ok = day_bar_num > 6
add("ORB30_breakUp", (c > orh_arr) & or_ok)
add("ORB30_breakDn", (c < orl_arr) & or_ok)
add("ORB30_inside", or_ok & (c <= orh_arr) & (c >= orl_arr))
add("NEWDAY_high", c > day_high - 1e-12)
add("NEWDAY_low", c < day_low + 1e-12)

# --- time-of-day gates (ET = UTC-5: 9:30-16:00 -> 14:30-21:00 UTC) ---
et_min = ut - 300
add("TOD_first30", (et_min >= 570) & (et_min < 600))
add("TOD_lunch", (et_min >= 720) & (et_min < 810))
add("TOD_last60", et_min >= 930)
add("TOD_last30", et_min >= 960)
add("TOD_am", et_min < 720)
add("TOD_pm", et_min >= 810)

hh = pd.Series(h).rolling(78).max().values
ll = pd.Series(l).rolling(78).min().values
tr5 = np.maximum.reduce([h - l, np.abs(h - np.roll(c, 1)), np.abs(l - np.roll(c, 1))])
atr = pd.Series(tr5).rolling(78).mean().values
add("RANGEbreak_up", c > hh - 0.25 * atr)
add("RANGEbreak_dn", c < ll + 0.25 * atr)

keys = sorted(atoms.keys())
conds = np.array([atoms[k] for k in keys], dtype=bool)
print(f"exp416 5m atom pool: {len(keys)}, bars={n}, days={n_days}", flush=True)

top_train, top_oos, beaters = [], [], {}
counters = [0, 0]
CH = 400
r32 = r.astype(np.float32)
cost = np.float32(1e-4)
tmask_idx = np.where(tr_mask)[0]
omask_idx = np.where(~tr_mask)[0]
tr_sum = len(tmask_idx); oos_sum = len(omask_idx)


def eval_batch(cm, tags):
    days_on = cm.sum(axis=1)
    ok = (days_on >= int(50 * bars_per_day / 78)) & (days_on <= int(0.95 * n))
    counters[0] += int((~ok).sum())
    if not ok.any():
        return
    cm = cm[ok].astype(np.float32); tags = [t for t, o_ in zip(tags, ok) if o_]
    counters[1] += int(ok.sum())
    pos = np.zeros_like(cm)
    pos[:, 1:] = cm[:, :-1]
    diff = np.abs(np.diff(pos, axis=1, prepend=np.zeros((cm.shape[0], 1), dtype=np.float32)))
    daily = pos * r32[None, :] - diff * cost
    tr_ = daily[:, tmask_idx].astype(np.float64)
    te = daily[:, omask_idx].astype(np.float64)
    tsd = tr_.std(axis=1); osd = te.std(axis=1)
    ts = np.where(tsd > 0, tr_.mean(axis=1) / np.where(tsd == 0, 1, tsd) * SQ, 0.0)
    os_ = np.where(osd > 0, te.mean(axis=1) / np.where(osd == 0, 1, osd) * SQ, 0.0)
    eq = np.cumprod(1 + te, axis=1)
    peak = np.maximum.accumulate(eq, axis=1)
    dd = (eq / np.where(peak == 0, 1, peak) - 1).min(axis=1)
    yrs = oos_sum / (252 * bars_per_day)
    cagr = (np.maximum(eq[:, -1], 1e-12) ** (1 / max(yrs, 1e-9)) - 1) * 100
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


def save():
    res = {"meta": {"bars": n, "days": int(n_days), "atom_pool": len(keys),
                    "variants_tested": counters[0] + counters[1], "variants_scored": counters[1],
                    "train": "2016-12..2021-12 (5y 5m)", "oos": "2022-01..2026-11 (10y 5m)",
                    "cost": "1bp/position-change, 1-bar lag", "beat_bar": "train>1.67 AND oos>1.67",
                    "beat_count": len(beaters), "partial": True},
           "beat_found": beaters if beaters else "NONE",
           "top15_train": [{"tag": t, **rec} for _, t, rec in sorted(top_train, key=lambda x: -x[0])][:15],
           "top15_oos": [{"tag": t, **rec} for _, t, rec in sorted(top_oos, key=lambda x: -x[0])][:15]}
    json.dump(res, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))


for i in range(0, len(keys), CH):
    eval_batch(conds[i:i + CH], keys[i:i + CH])
print(f"singles done scored={counters[1]}", flush=True)
save()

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
save()

for phase, size, kind in (("triple", 1_500_000, 3), ("quad", 1_500_000, 4),
                          ("notxor", 1_000_000, 2), ("vote", 1_000_000, 3)):
    smp = rng.integers(0, len(keys), size=(size, kind))
    for s in range(0, size, CH):
        b = smp[s:s + CH]
        if kind == 3 and phase == "triple":
            cm = conds[b[:, 0]] & conds[b[:, 1]] & conds[b[:, 2]]
            tags = [f"{keys[a]}&{keys[b2]}&{keys[c2]}" for a, b2, c2 in b]
        elif kind == 4:
            cm = conds[b[:, 0]] & conds[b[:, 1]] & conds[b[:, 2]] & conds[b[:, 3]]
            tags = [f"{keys[a]}&{keys[b2]}&{keys[c2]}&{keys[d]}" for a, b2, c2, d in b]
        elif phase == "notxor":
            a1, a2 = conds[b[:, 0]], conds[b[:, 1]]
            blk = a1 & ~a2 if (s // CH) % 2 == 0 else a1 ^ a2
            sp = "&~" if (s // CH) % 2 == 0 else "^"
            cm = blk
            tags = [f"{keys[x]}{sp}{keys[y]}" for x, y in b]
        else:
            cm = conds[b[:, 0]].astype(np.int8) + conds[b[:, 1]] + conds[b[:, 2]] >= 2
            tags = [f"V2of3:{keys[a]}+{keys[b2]}+{keys[c2]}" for a, b2, c2 in b]
        eval_batch(np.array(cm, dtype=bool), tags)
        if s % 400000 == 0:
            print(f"{phase} s={s}/{size} scored={counters[1]}", flush=True)
    save()
    print(f"{phase} DONE", flush=True)

res = {"meta": {"bars": n, "days": int(n_days), "atom_pool": len(keys),
                "variants_tested": counters[0] + counters[1], "variants_scored": counters[1],
                "train": "2016-12..2021-12", "oos": "2022-01..2026-11",
                "cost": "1bp, 1-bar lag", "beat_bar": "train>1.67 AND oos>1.67",
                "beat_count": len(beaters), "partial": False,
                "multiple_testing": "~6M sampled variants - any beat is candidate only"},
       "beat_found": beaters if beaters else "NONE",
       "top15_train": [{"tag": t, **rec} for _, t, rec in sorted(top_train, key=lambda x: -x[0])][:15],
       "top15_oos": [{"tag": t, **rec} for _, t, rec in sorted(top_oos, key=lambda x: -x[0])][:15]}
json.dump(res, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("TOTAL tested:", res["meta"]["variants_tested"], "scored:", counters[1], "beat_count:", len(beaters), flush=True)
for x in res["top15_train"][:6]: print("TRAIN-TOP", x, flush=True)
for x in res["top15_oos"][:6]: print("OOS-TOP", x, flush=True)
print("DONE", flush=True)
