#!/usr/bin/env python3
"""exp409: DEEP-SPACE sampling - random quads AND/OR + quints AND from the exp408 798-atom pool.
Target ~6M sampled variants (seeded, reproducible). Same honest rig + BEAT bar.
Output: harness/data/exp409_deepspace.json
"""
import json, os
import numpy as np

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
rng = np.random.default_rng(7)

src = open(os.path.join(REPO, "harness/exp408_scale.py")).read()
head = src.split('keys = sorted(atoms.keys())')[0]
ns = {"__name__": "exp409head"}
exec(compile(head, "exp409head", "exec"), ns)
atoms = ns["atoms"]
r = ns["r"]; n = ns["n"]; tr_mask = ns["tr_mask"]; SQ = ns["SQ"]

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


def sample_loop(nrows, depth, op):
    smp = rng.integers(0, kk, size=(nrows, depth))
    for s in range(0, nrows, CH):
        b = smp[s:s + CH]
        if op == "and":
            cm = conds[b[:, 0]].copy()
            for d in range(1, depth):
                cm &= conds[b[:, d]]
            sep = "&"
        else:
            cm = conds[b[:, 0]].copy()
            for d in range(1, depth):
                cm |= conds[b[:, d]]
            sep = "|"
        tags = [sep.join(keys[x] for x in row) for row in b]
        eval_batch(cm, tags)
        if s % 200000 == 0:
            print(f"{op}{depth} s={s}/{nrows} scored={counters[1]} beats={len(beaters)}", flush=True)


sample_loop(2_000_000, 4, "and")
sample_loop(2_000_000, 4, "or")
sample_loop(2_000_000, 5, "and")

tt = [{"tag": t, **rec} for _, t, rec in sorted(top_train, key=lambda x: -x[0])]
oo = [{"tag": t, **rec} for _, t, rec in sorted(top_oos, key=lambda x: -x[0])]
res = {"meta": {"variants_tested": counters[0] + counters[1], "variants_scored": counters[1],
                "atom_pool": kk, "train": "1996-2016", "oos": "2017-2026 (10y)", "cost": "1bp float32 batch rig",
                "sampling": "seeded rng(7), quads AND/OR + quints AND",
                "beat_bar": "train>1.67 AND oos>1.67", "beat_count": len(beaters)},
       "beat_found": beaters if beaters else "NONE",
       "top15_train": tt, "top15_oos": oo}
print("TOTAL tested:", res["meta"]["variants_tested"], "scored:", counters[1], "beat_count:", len(beaters), flush=True)
for x in tt[:5]: print("TRAIN-TOP", x, flush=True)
for x in oo[:5]: print("OOS-TOP", x, flush=True)
out = os.path.join(REPO, "harness/data/exp409_deepspace.json")
json.dump(res, open(out, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("DONE", flush=True)
