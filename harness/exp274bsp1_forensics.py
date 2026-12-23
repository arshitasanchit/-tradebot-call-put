"""exp274bsp1 COMPLETE bs0-bridge forensics — full 120-chunk x 2-config trade-log universe.

exp271/exp274-ab-tak ka forensics 14-chunk SAMPLE pe tha (tp15 net-delta chunks).
bs0 apna universe rakhta hai: chunk jisme tp15 net~0 (winner+loser cancel) wahan
bs0 sirf ek side uthata hai = 2026 -272 residual ka probable source.
Cause-ka-cause: poora per-trade delta table (base vs bs0, sab 120 chunks, log_meta on).
"""
import sys, os, json, time, glob, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "harness")
import exp189_batch as e

OUT = "/tmp/exp274bsp1"
os.makedirs(OUT, exist_ok=True)

BS0 = {"bs_tp_bridge": True, "bs_tp_bridge_th": 1.0}

def run_chunk(args):
    i, csvp = args
    fb, fc = f"{OUT}/base_{i:03d}.json", f"{OUT}/bs0_{i:03d}.json"
    if os.path.exists(fb) and os.path.exists(fc):
        return i
    bj = glob.glob("/tmp/era163_bj_%03d.json" % i)
    for tag, ov, fp in (("base", {}, fb), ("bs0", BS0, fc)):
        if os.path.exists(fp):
            continue
        env = dict(os.environ, EXP189_OVERRIDES=json.dumps({**ov, "log_trades": True, "log_meta": True}),
                   HARNESS_SPY_CSV=csvp, HARNESS_BREADTH_JSON=bj[0] if bj else "")
        r = subprocess.run([sys.executable, "-c", e.WORKER], capture_output=True, text=True, env=env, cwd=e.REPO)
        out = e.parse_out(r)
        if out is None:
            return i
        json.dump(out["trade_log"], open(fp, "w"))
    return i

if __name__ == "__main__":
    t0 = time.time()
    jobs = list(enumerate(e.JOBS if hasattr(e, "JOBS") else sorted(glob.glob("/tmp/era163_*.csv"))))
    print(f"=== exp274bsp1 full forensics: {len(jobs)} chunks x 2 configs ===", flush=True)
    with ThreadPoolExecutor(max_workers=8) as ex:
        done = 0
        for i in ex.map(run_chunk, jobs):
            done += 1
            if done % 24 == 0:
                print(f"progress {done}/{len(jobs)} in {time.time()-t0:.0f}s", flush=True)
    nb = len(glob.glob(f"{OUT}/base_*.json"))
    nc = len(glob.glob(f"{OUT}/bs0_*.json"))
    print(f"COMPLETE base {nb}/120 bs0 {nc}/120 in {time.time()-t0:.0f}s", flush=True)
