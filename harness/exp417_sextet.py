#!/usr/bin/env python3
"""exp417 KERNEL B: SEXTET-OR on the combined NEW-vocab daily pools (Kaggle).
Harvests atom pools from exp412 (105), exp413 (61), exp415 (40) grid scripts by
exec'ing each script's prefix up to its 'keys = sorted' line (atom builders only,
no grid), unions the pools, then samples 6M sextet-OR variants on the honest
daily rig (train 1996-2016 / OOS 2017-2026, 1bp, 1-day lag).
BEAT bar: train Sharpe > 1.67 AND OOS Sharpe > 1.67. Output small JSON only.
Runs in repo (paths from env REPO_OVERRIDE) or on Kaggle (repo files shipped in
dataset harness dir). Partial saves every 1M variants.
"""
import json, os
import numpy as np
import pandas as pd

rng = np.random.default_rng(617)
REPO = os.environ.get("REPO_OVERRIDE", "/workspace/github__arshitasanchit__-tradebot-call-put")
OUT = os.environ.get("OUT_OVERRIDE", os.path.join(REPO, "harness/data/exp417_sextet.json"))
CH = int(os.environ.get("SEXTET_CH", "400"))

# --- harvest atom dicts from the three new-vocab grid scripts ---
def find_file(names):
    if isinstance(names, str):
        names = [names]
    for root, _d, files in os.walk(REPO):
        for nm in names:
            if nm in files:
                return os.path.join(root, nm)
    raise FileNotFoundError(names)


CSV_PATH = find_file(["spy_daily_1996_2026_yahoo.csv.gz", "spy_daily_30y.csv"])
harvested = {}


def harvest_atoms(path, marker="keys = sorted"):
    src = open(path).read()
    prefix = src.split(marker)[0]
    prefix = prefix.replace(
        'REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"',
        f"REPO = {REPO!r}")
    prefix = prefix.replace('"harness/data/spy_daily_1996_2026_yahoo.csv.gz"', f"{CSV_PATH!r}")
    g = {"__name__": "harvest", "os": os, "np": np, "pd": pd, "json": json}
    exec(compile(prefix, path, "exec"), g)
    return g["atoms"]


for name, rel in (("exp412", "exp412_newvocab.py"),
                  ("exp413", "exp413_grid.py"),
                  ("exp415", "exp415_grid.py")):
    p = os.path.join(REPO, rel)
    if not os.path.exists(p):
        p = find_file(rel)
    a = harvest_atoms(p)
    for k, v in a.items():
        harvested[f"{name}:{k}"] = v
    print(f"harvest {name}: {len(a)} atoms", flush=True)

keys = sorted(harvested.keys())
conds = np.array([harvested[k] for k in keys], dtype=bool)
n = conds.shape[1]
r = None
print(f"combined pool: {len(keys)} atoms, n={n}", flush=True)

# rebuild r + split from the daily csv the scripts used (same file via REPO env)
csv = CSV_PATH
spy = pd.read_csv(csv)
spy.columns = [c.lower() for c in spy.columns]
spy["date"] = pd.to_datetime(spy["date"])
spy = spy.set_index("date").sort_index()
c_ = spy["close"].values.astype(float)
assert len(c_) == n, f"csv len {len(c_)} != atom len {n}"
r = np.zeros(n); r[1:] = c_[1:] / c_[:-1] - 1
idx = spy.index
tr_mask = np.asarray(idx < "2017-01-01")
SQ = np.sqrt(252)

top_train, top_oos, beaters = [], [], {}
counters = [0, 0]
r32 = r.astype(np.float32)
cost = np.float32(1e-4)
tmask_idx = np.where(tr_mask)[0]
omask_idx = np.where(~tr_mask)[0]
oos_sum = len(omask_idx)


def eval_batch(cm, tags):
    days_on = cm.sum(axis=1)
    ok = (days_on >= 50) & (days_on <= int(0.95 * n))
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
    yrs = oos_sum / 252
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


def save(partial=True):
    res = {"meta": {"pool": len(keys), "combo": "sextet-OR (6-way OR)",
                    "variants_tested": counters[0] + counters[1], "variants_scored": counters[1],
                    "train": "1996-2016", "oos": "2017-2026 (10y)", "cost": "1bp, 1-day lag",
                    "beat_bar": "train>1.67 AND oos>1.67", "beat_count": len(beaters),
                    "partial": partial,
                    "multiple_testing": "6M sampled sextets - any beat is candidate only"},
           "beat_found": beaters if beaters else "NONE",
           "top15_train": [{"tag": t, **rec} for _, t, rec in sorted(top_train, key=lambda x: -x[0])][:15],
           "top15_oos": [{"tag": t, **rec} for _, t, rec in sorted(top_oos, key=lambda x: -x[0])][:15]}
    json.dump(res, open(OUT, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    return res


NR = 6_000_000
smp = rng.integers(0, len(keys), size=(NR, 6))
for s in range(0, NR, CH):
    b = smp[s:s + CH]
    cm = (conds[b[:, 0]] | conds[b[:, 1]] | conds[b[:, 2]] |
          conds[b[:, 3]] | conds[b[:, 4]] | conds[b[:, 5]])
    tags = [f"OR6:{keys[a]}+{keys[b2]}+{keys[c2]}+{keys[d]}+{keys[e]}+{keys[f_]}"
            for a, b2, c2, d, e, f_ in b]
    eval_batch(np.array(cm, dtype=bool), tags)
    if s % 400000 == 0:
        print(f"sextet-OR s={s}/{NR} scored={counters[1]}", flush=True)
        save()
res = save(partial=False)
print("TOTAL tested:", counters[0] + counters[1], "scored:", counters[1], "beat_count:", len(beaters), flush=True)
for x in res["top15_train"][:6]: print("TRAIN-TOP", x, flush=True)
for x in res["top15_oos"][:6]: print("OOS-TOP", x, flush=True)
print("DONE", flush=True)
