"""exp172 MICRO-CURL LOSS HUNTER — master (PAR=8 subprocess chunks, resume-safe).

10y baseline ko per-chunk chala kar har trade ka micro-record nikalta hai,
phir LOSS TAXONOMY banata hai: har micro/mini-micro reason quantified.
"""
import os, sys, json, time, subprocess
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NCH = 120
PAR = 8
STAGE = "/tmp/micro172_all.json"

def run_chunk(ci):
    p = subprocess.run([sys.executable, "-u", os.path.join(REPO, "harness", "micro172_worker.py"), str(ci)],
                       capture_output=True, text=True, cwd=REPO, timeout=900)
    if p.returncode != 0:
        return f"chunk {ci:03d} FAIL: {p.stderr[-200:]}"
    return None

t0 = time.time()
errs = []
with ThreadPoolExecutor(max_workers=PAR) as ex:
    for r in ex.map(run_chunk, range(NCH)):
        if r:
            errs.append(r)
            print(r, flush=True)
done = sum(1 for i in range(NCH) if os.path.exists(f"/tmp/micro172_{i:03d}.json"))
print(f"chunks done {done}/{NCH} ({time.time()-t0:.0f}s), errors {len(errs)}", flush=True)
if done < NCH:
    sys.exit(1)

all_trades = []
for i in range(NCH):
    all_trades.extend(json.load(open(f"/tmp/micro172_{i:03d}.json")))
json.dump(all_trades, open(STAGE, "w"))
win = [t for t in all_trades if t["pnl"] > 0]
lose = [t for t in all_trades if t["pnl"] <= 0]
print(f"TOTAL {len(all_trades)} trades: {len(win)} win / {len(lose)} lose, "
      f"net {sum(t['pnl'] for t in all_trades):+.2f}", flush=True)
print("STAGED", STAGE, flush=True)
