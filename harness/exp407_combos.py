#!/usr/bin/env python3
"""exp407: Pairwise combo grid - AND/OR of all exp406 atoms (~26k variants).
Honest rig identical to exp406. BEAT bar: train Sharpe > 1.67 AND OOS > 1.67.
Output: harness/data/exp407_combos.json
"""
import json, os
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"

# rebuild the exp406 atom conditions by importing its grid builder
import importlib.util
spec = importlib.util.spec_from_file_location("exp406", os.path.join(REPO, "harness/exp406_ghmine.py"))
# Instead of importing (it runs everything), rebuild conditions inline from exp406 by reading
# its grid dict is not exported; so re-run the condition builders via exec of the top part.

src = open(os.path.join(REPO, "harness/exp406_ghmine.py")).read()
head = src.split("print(\"grid variants:\"")[0]
ns = {"__name__": "exp406head"}
exec(compile(head, "exp406head", "exec"), ns)
grid = ns["grid"]

r = ns["r"]; n = ns["n"]; tr_mask = ns["tr_mask"]


def eval_rule(cond):
    cond = np.nan_to_num(np.asarray(cond, dtype=float), nan=0.0)
    on = cond > 0
    cnt = on.sum()
    if cnt < 50 or cnt > 0.95 * n:
        return None
    pos = np.roll(on.astype(float), 1); pos[0] = 0
    daily = pos * r - np.abs(np.diff(pos, prepend=0)) * 0.0001
    tr = daily[tr_mask]; te = daily[~tr_mask]
    def shar(x):
        sd = x.std()
        return x.mean() / sd * np.sqrt(252) if sd > 0 else 0.0
    eqt = np.cumprod(1 + te)
    dd = (eqt / np.maximum.accumulate(eqt) - 1).min()
    return {"train_sharpe": round(float(shar(tr)), 2), "oos_sharpe": round(float(shar(te)), 2),
            "oos_cagr_pct": round(float((eqt[-1] ** (252 / (~tr_mask).sum()) - 1) * 100), 2),
            "oos_dd_pct": round(float(dd) * 100, 1), "days_on": int(cnt)}


keys = sorted(grid.keys())
conds = [np.asarray(grid[k], dtype=bool) for k in keys]
results = {}
tested = 0
for i in range(len(keys)):
    ci = conds[i]
    for j in range(i + 1, len(keys)):
        cj = conds[j]
        both = ci & cj
        either = ci | cj
        for tag, cond in ((f"{keys[i]}&{keys[j]}", both), (f"{keys[i]}|{keys[j]}", either)):
            tested += 1
            rr = eval_rule(cond)
            if rr:
                results[tag] = rr

train_rank = sorted(results.items(), key=lambda x: -x[1]["train_sharpe"])
beaters = {k: v for k, v in results.items() if v["train_sharpe"] > 1.67 and v["oos_sharpe"] > 1.67}
oos_rank = sorted(results.items(), key=lambda x: -x[1]["oos_sharpe"])
res = {"meta": {"combos_tested": tested, "variants_scored": len(results),
                "train": "1996-2016", "oos": "2017-2026 (10y)", "cost": "1bp",
                "beat_bar": "train>1.67 AND oos>1.67", "beat_count": len(beaters)},
       "beat_found": beaters if beaters else "NONE",
       "top10_train": dict(train_rank[:10]),
       "top10_oos": dict(oos_rank[:10])}
out = os.path.join(REPO, "harness/data/exp407_combos.json")
json.dump(res, open(out, "w"), indent=1)
print("tested:", tested, "scored:", len(results), "beat_count:", len(beaters), flush=True)
for k, v in train_rank[:8]:
    print("TRAIN-TOP", k, v, flush=True)
for k, v in oos_rank[:8]:
    print("OOS-TOP", k, v, flush=True)
print("DONE", flush=True)
