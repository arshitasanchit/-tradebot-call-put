"""K5-H8 causal baseline builder (exp298).

Full-10y single-pass EXPANDING same-interval volume mean — prior-days-ONLY
(causal), min-history guard baked in. Output feeds the exp189_batch worker
(H8_VOLSPIKE knob) because 10y runs are 120 subprocess chunks and per-chunk
expanding state can never reach minhist (21 days max per chunk — chat-4
surgery resume root-cause).

Spec match: k5h8_causal.py expanding minhist120 arm = +7.0 bps down-bounce.
"""
import csv, json, gzip, os, sys
from datetime import datetime

CSV10 = sys.argv[1] if len(sys.argv) > 1 else "harness/data/spy_10y_5m.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "harness/data/h8_iv_baseline.json.gz"
MINHIST = int(sys.argv[3]) if len(sys.argv) > 3 else 120

days = {}
with open(CSV10) as f:
    r = csv.DictReader(f)
    for row in r:
        ts = datetime.fromisoformat(row["timestamp"])
        d = ts.date().isoformat()
        hm = ts.hour * 60 + ts.minute
        days.setdefault(d, []).append((hm, float(row["volume"])))

iv_sum, iv_cnt = {}, {}
out = {}
for d in sorted(days):
    dd = {}
    for hm, vol in days[d]:
        n = iv_cnt.get(hm, 0)
        if n >= MINHIST:
            dd[str(hm)] = iv_sum[hm] / n
    if dd:
        out[d] = dd
    for hm, vol in days[d]:
        iv_sum[hm] = iv_sum.get(hm, 0.0) + vol
        iv_cnt[hm] = iv_cnt.get(hm, 0) + 1

with gzip.open(OUT, "wt") as f:
    json.dump(out, f)
print(f"baseline: {len(out)} days, minhist={MINHIST}, first={min(out)} last={max(out)}")
