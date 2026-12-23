"""exp212b — LOO over bookscore indicators (stack-minus-one analog), MASSIVE-PARALLEL.

11 variants (12 indicators, rsi_lo+rsi_hi = ek unit 'rsi_ext') x 120 chunks = 1320
chhote resume-safe jobs, 10 workers parallel — 25-50 min ka kaam ~5-8 min me.
Robustness bar: har LOO variant net_sum base (+6071.49) se kaafi upar rahe.
"""
import glob
import importlib.util
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

spec = importlib.util.spec_from_file_location("e189", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "harness", "exp189_batch.py"))
e = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)

OUTD = "/tmp/exp212loo"
os.makedirs(OUTD, exist_ok=True)
ALL_VARIANTS = ["false_brk", "jan", "dow_mon", "q2", "box_brk", "rsi_ext", "q4", "dow_tue", "cam_H3", "pb_mid", "pct_lo"]
_batch = os.environ.get("LOO_BATCH")
VARIANTS = [v.strip() for v in _batch.split(",") if v.strip()] if _batch else ALL_VARIANTS


def run_job(args):
    tag, over, i, csv_path = args
    out = f"{OUTD}/{tag}_%03d.json" % i
    if os.path.exists(out):
        return json.load(open(out))
    bj = glob.glob("/tmp/era163_bj_%03d.json" % i)
    env = dict(os.environ, EXP189_OVERRIDES=json.dumps(over),
               HARNESS_SPY_CSV=csv_path, HARNESS_BREADTH_JSON=bj[0] if bj else "")
    p = subprocess.run([sys.executable, "-c", e.WORKER], capture_output=True, text=True,
                       env=env, cwd=e.REPO)
    r = e.parse_out(p)
    if r is None:
        return None
    r["start"] = e.chunk_start(csv_path)
    json.dump(r, open(out, "w"))
    return r


jobs = []
for name in VARIANTS:
    over = {"bookscore_block": True, "bookscore_drop": [name]}
    for i, c in enumerate(e.JOBS):
        jobs.append((f"loo_{name}", over, i, c))

t0 = time.time()
done = err = 0
with ThreadPoolExecutor(max_workers=10) as ex:
    for r in ex.map(run_job, jobs):
        if r is None:
            err += 1
        else:
            done += 1
print(f"jobs done {done} err {err} in {time.time()-t0:.0f}s", flush=True)

results = {}
for name in VARIANTS:
    rs = [json.load(open(p)) for p in sorted(glob.glob(f"{OUTD}/loo_{name}_*.json"))]
    rs = [r for r in rs if r]
    nets = [r["net"] for r in rs]
    results[name] = {"chunks": len(rs), "net_sum": round(sum(nets), 2),
                     "trades": sum(r["trades"] for r in rs),
                     "pos_chunks": sum(1 for x in nets if x > 0),
                     "dd_worst": min(r["dd"] for r in rs) if rs else None,
                     "delta_vs_full_gate": round(sum(nets) - 9093.68, 2)}

print(json.dumps(results, indent=1))
json.dump(results, open(f"{OUTD}/loo_summary.json", "w"), indent=1)
mn = min(v["net_sum"] for v in results.values())
print(f"\nLOO min net_sum {mn} (base +6071.49, full gate +9093.68) -> {'ROBUST' if mn > 7000 else 'WEAK-LINK FOUND'}")
