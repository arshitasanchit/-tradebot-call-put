"""exp168 — Theta Gainers book (499 videos, option-selling) ka ek testable tinka:
TIME-OF-DAY entry filter ("9:20 entry criteria" — straddle book).

Scan: 10y SPY 5m bars ko intraday time-buckets me baanto, har bucket ka
next-12-bar mean return + %positive + era-split. Agar koi bucket distinctly
strong/weak hai to entry-time gate/mult candidate ban sakta hai.
Control: poore din ka average.
Anti-stuck: in-process linear, staged json, background.
"""
import os, json, time
from datetime import datetime

CSV10 = os.environ.get("ERA_CSV", "/tmp/spy_10y_5m.csv")
STAGE = "/tmp/nature168_results.json"
ERA_SPLIT = "2022-01-01"

t0 = time.time()
rows = []
with open(CSV10) as f:
    next(f)
    for line in f:
        p = line.strip().split(",")
        rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4]), int(p[5])))
n = len(rows)
print(f"bars {n} ({rows[0][0][:10]} .. {rows[-1][0][:10]}) load {time.time()-t0:.1f}s", flush=True)

C = [r[4] for r in rows]
T = [r[0][11:16] for r in rows]  # HH:MM UTC
ERA = [r[0][:10] >= ERA_SPLIT for r in rows]

HOLD = 12
buckets = {}
for i in range(n - HOLD):
    hm = T[i]
    buckets.setdefault(hm, []).append(i)

out = {}
for hm, idxs in sorted(buckets.items()):
    if len(idxs) < 500: continue
    rets = [(C[i + HOLD] - C[i]) / C[i] * 10000 for i in idxs]
    old = [(C[i + HOLD] - C[i]) / C[i] * 10000 for i in idxs if not ERA[i]]
    new = [(C[i + HOLD] - C[i]) / C[i] * 10000 for i in idxs if ERA[i]]
    f = lambda a: [round(sum(a) / len(a), 2), round(100 * sum(1 for v in a if v > 0) / len(a), 1)] if a else None
    out[hm] = {"n": len(idxs), "all": f(rets), "old": f(old), "new": f(new)}

for hm, v in sorted(out.items()):
    print(f"{hm}  n={v['n']:6d}  all={v['all']}  old={v['old']}  new={v['new']}", flush=True)

json.dump(out, open(STAGE, "w"))
print(f"STAGED {STAGE} ({time.time()-t0:.1f}s)", flush=True)
