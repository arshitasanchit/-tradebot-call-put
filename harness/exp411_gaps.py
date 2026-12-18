#!/usr/bin/env python3
"""exp411: GAP-FILL round - the 6 combination types NOT covered by exp406-410:
  1. NOT logic: A&~B, ~A&B, A|~B (sampled pairs)
  2. XOR: A^B (sampled pairs)
  3. Committee voting: 2-of-3, 2-of-4, 3-of-5 (sampled)
  4. Time filters: day-of-week, month, expiry-week, month-end-week, quarter-end (exhaustive atom x filter + sampled)
  5. Multi-timeframe: weekly MA gates (10/20/30wk) AND daily atoms + sampled triples
  6. Entry/exit split: enter on A, exit on B (exhaustive top-200 x top-200 + 1M sampled)
Same honest rig: SPY 30y daily, 1-day lag, 1bp cost, train 1996-2016 / OOS 2017-2026.
BEAT bar: train Sharpe > 1.67 AND OOS Sharpe > 1.67. Output: harness/data/exp411_gaps.json
"""
import json, os
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
rng = np.random.default_rng(2024)

src = open(os.path.join(REPO, "harness/exp408_scale.py")).read()
head = src.split('keys = sorted(atoms.keys())')[0]
ns = {"__name__": "exp411head"}
exec(compile(head, "exp411head", "exec"), ns)
atoms = ns["atoms"]
r = ns["r"]; n = ns["n"]; tr_mask = ns["tr_mask"]; SQ = ns["SQ"]
idx = ns["idx"]
spy_df = ns["spy"]

keys = sorted(atoms.keys())
conds = np.array([atoms[k] for k in keys], dtype=bool)
kk = len(keys)
print(f"atom pool: {kk}", flush=True)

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
    tr = daily[:, tr_mask].astype(np.float64)
    te = daily[:, ~tr_mask].astype(np.float64)
    tsd = tr.std(axis=1); osd = te.std(axis=1)
    ts = np.where(tsd > 0, tr.mean(axis=1) / np.where(tsd == 0, 1, tsd) * SQ, 0.0)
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


def note(tag, ts, os_, dd, cagr, days):
    rec = {"train_sharpe": round(float(ts), 2), "oos_sharpe": round(float(os_), 2),
           "oos_cagr_pct": round(float(cagr), 2), "oos_dd_pct": round(float(dd) * 100, 1),
           "days_on": int(days)}
    if len(top_train) < 15 or ts > top_train[-1][0]:
        top_train.append((float(ts), tag, rec)); top_train.sort(key=lambda x: -x[0]); del top_train[15:]
    if len(top_oos) < 15 or os_ > top_oos[-1][0]:
        top_oos.append((float(os_), tag, rec)); top_oos.sort(key=lambda x: -x[0]); del top_oos[15:]
    if ts > 1.67 and os_ > 1.67:
        beaters[tag] = rec


# ---------- 1+2. NOT / XOR sampled pairs ----------
NR = 2_000_000
smp = rng.integers(0, kk, size=(NR, 2))
for s in range(0, NR, CH):
    b = smp[s:s + CH]
    a1, a2 = conds[b[:, 0]], conds[b[:, 1]]
    blocks = [a1 & ~a2, ~a1 & a2, a1 | ~a2, a1 ^ a2]
    seps = ["&~", "~&", "|~", "^"]
    for blk, sp in zip(blocks, seps):
        tags = [f"{keys[x]}{sp}{keys[y]}" for x, y in b]
        eval_batch(blk, tags)
    if s % 400000 == 0:
        print(f"NOT/XOR s={s}/{NR} scored={counters[1]}", flush=True)
print(f"NOT/XOR done scored={counters[1]}", flush=True)

# ---------- 3. committee voting ----------
for depth, need in ((3, 2), (4, 2), (5, 3)):
    NR = 1_000_000
    smp = rng.integers(0, kk, size=(NR, depth))
    for s in range(0, NR, CH):
        b = smp[s:s + CH]
        cm = np.zeros((b.shape[0], n), dtype=np.int8)
        for d in range(depth):
            cm += conds[b[:, d]].astype(np.int8)
        tags = [f"V{need}of{depth}:" + "&".join(keys[x] for x in row) for row in b]
        eval_batch(cm >= need, tags)
        if s % 400000 == 0:
            print(f"vote{need}of{depth} s={s}/{NR} scored={counters[1]}", flush=True)
    print(f"vote {need}of{depth} done scored={counters[1]}", flush=True)

# ---------- 4. time filters ----------
dow = idx.weekday.values
month = idx.month.values
day = idx.day.values
# expiry week: week containing 3rd Friday -> approx: day>=15 and day<=21
exp_week = (day >= 15) & (day <= 21)
month_end = day >= 22
quarter_end = (month % 3 == 0) & month_end
filters = {}
for d in range(5):
    filters[f"DOW{d}"] = dow == d
for m_ in range(1, 13):
    filters[f"MON{m_}"] = month == m_
filters["EXPWEEK"] = exp_week
filters["MENDWEEK"] = month_end
filters["QEND"] = quarter_end
fkeys = sorted(filters.keys())
for fk in fkeys:
    fv = filters[fk]
    for i in range(kk):
        tags = [f"{fk}&{keys[i]}"]
        eval_batch((conds[i] & fv)[None, :], tags)
    counters_note = None
print(f"time-filter x atoms done scored={counters[1]}", flush=True)

# ---------- 5. multi-timeframe weekly gates ----------
close_s = pd.Series(ns["c"], index=idx)
wk = close_s.resample("W-FRI").last()
gates = {}
for p in (10, 20, 30, 40):
    wma = wk.rolling(p).mean()
    gd = (wk > wma).reindex(idx).ffill()
    gates[f"W{p}wkUP"] = np.nan_to_num(np.asarray(gd), nan=0.0).astype(bool) > 0
    gd2 = (wk < wma).reindex(idx).ffill()
    gates[f"W{p}wkDN"] = np.nan_to_num(np.asarray(gd2), nan=0.0).astype(bool) > 0
gkeys = sorted(gates.keys())
for gk in gkeys:
    gv = gates[gk]
    for i in range(kk):
        tags = [f"{gk}&{keys[i]}"]
        eval_batch((conds[i] & gv)[None, :], tags)
print(f"weekly-gate x atoms done scored={counters[1]}", flush=True)

# ---------- 6. entry/exit split ----------
def eval_ee(entry_cm, exit_cm, tags):
    K = entry_cm.shape[0]
    sig = np.where(entry_cm, np.float32(1.0), np.where(exit_cm, np.float32(0.0), np.float32(np.nan)))
    df = pd.DataFrame(sig)
    pos = df.ffill(axis=1).fillna(0.0).values
    days_on = pos.sum(axis=1)
    ok = (days_on >= 50) & (days_on <= int(0.95 * n))
    counters[0] += int((~ok).sum())
    if not ok.any():
        return
    pos = pos[ok]; tags = [t for t, o in zip(tags, ok) if o]
    counters[1] += int(ok.sum())
    pos = np.roll(pos, 1, axis=1); pos[:, 0] = 0
    diff = np.diff(pos, axis=1, prepend=np.zeros((pos.shape[0], 1), dtype=np.float64))
    daily = pos * r - np.abs(diff) * 1e-4
    tr = daily[:, tr_mask]; te = daily[:, ~tr_mask]
    tsd = tr.std(axis=1); osd = te.std(axis=1)
    ts = np.where(tsd > 0, tr.mean(axis=1) / np.where(tsd == 0, 1, tsd) * SQ, 0.0)
    os_ = np.where(osd > 0, te.mean(axis=1) / np.where(osd == 0, 1, osd) * SQ, 0.0)
    eq = np.cumprod(1 + te, axis=1)
    peak = np.maximum.accumulate(eq, axis=1)
    dd = (eq / np.where(peak == 0, 1, peak) - 1).min(axis=1)
    cagr = (eq[:, -1] ** (252 / (~tr_mask).sum()) - 1) * 100
    for i in range(pos.shape[0]):
        note(tags[i], ts[i], os_[i], dd[i], cagr[i], days_on[ok][i])


# quick single-signal train-sharpe rank for top-200 entries/exits
srank = {}
for i, k in enumerate(keys):
    cm = conds[i:i + 1]
    p = np.zeros_like(cm, dtype=np.float32); p[:, 1:] = cm[:, :-1]
    d = np.diff(p, axis=1, prepend=np.zeros((1, 1), dtype=np.float32))
    daily = p * r.astype(np.float32) - np.abs(d) * np.float32(1e-4)
    tr = daily[:, tr_mask].astype(np.float64)
    sd = tr.std()
    srank[k] = float(tr.mean() / sd * SQ) if sd > 0 else 0.0
top200 = [k for k, _ in sorted(srank.items(), key=lambda x: -x[1])[:200]]
t200i = [keys.index(k) for k in top200]
pairs = [(a, b) for a in range(200) for b in range(200) if a != b]
print(f"entry/exit exhaustive pairs: {len(pairs)}", flush=True)
for s in range(0, len(pairs), CH):
    b = pairs[s:s + CH]
    ec = np.array([conds[t200i[a]] for a, _ in b], dtype=bool)
    xc = np.array([conds[t200i[bb]] for _, bb in b], dtype=bool)
    tags = [f"EE:{top200[a]}->{top200[bb]}" for a, bb in b]
    eval_ee(ec, xc, tags)
    if s % 8000 == 0:
        print(f"EE s={s}/{len(pairs)} scored={counters[1]}", flush=True)
print(f"EE exhaustive done scored={counters[1]}", flush=True)

NR = 1_000_000
smp = rng.integers(0, kk, size=(NR, 2))
for s in range(0, NR, CH):
    b = smp[s:s + CH]
    ec = conds[b[:, 0]]; xc = conds[b[:, 1]]
    tags = [f"EE:{keys[x]}->{keys[y]}" for x, y in b]
    eval_ee(ec, xc, tags)
    if s % 400000 == 0:
        print(f"EE-rand s={s}/{NR} scored={counters[1]}", flush=True)

tt = [{"tag": t, **rec} for _, t, rec in sorted(top_train, key=lambda x: -x[0])]
oo = [{"tag": t, **rec} for _, t, rec in sorted(top_oos, key=lambda x: -x[0])]
res = {"meta": {"variants_tested": counters[0] + counters[1], "variants_scored": counters[1],
                "atom_pool": kk, "train": "1996-2016", "oos": "2017-2026 (10y)", "cost": "1bp batch rig",
                "gap_types": "NOT/XOR, voting 2of3-2of4-3of5, time filters, weekly MTF gates, entry/exit split",
                "beat_bar": "train>1.67 AND oos>1.67", "beat_count": len(beaters)},
       "beat_found": beaters if beaters else "NONE",
       "top15_train": tt, "top15_oos": oo}
print("TOTAL tested:", res["meta"]["variants_tested"], "scored:", counters[1], "beat_count:", len(beaters), flush=True)
for x in tt[:6]: print("TRAIN-TOP", x, flush=True)
for x in oo[:6]: print("OOS-TOP", x, flush=True)
out = os.path.join(REPO, "harness/data/exp411_gaps.json")
json.dump(res, open(out, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("DONE", flush=True)
