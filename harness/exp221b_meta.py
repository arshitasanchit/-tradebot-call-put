"""exp221-bridge STEP-2: 4y meta re-run (BUG-FREE causal pdchg) + separator study.

Lost-session redo. Purana meta contaminated tha (day_stats['chg'] same-day =
look-ahead). Ab worker me causal PDCHG map hai (prev-day close[k-1]/close[k-2],
chunk day-1/2 = None = skip). Meta run: 10 chunks x ~100d (spy_4y_5m.csv),
log_meta=True, gates OFF — sirf separator study. Trailing-20d context valid
(105d chunks, exp221 chunk-context lesson).

Stage: build chunks (once) -> run chunks PAR resume-safe -> aggregate
separator (pdchg DOWN/UP, tod, bs) -> staged JSON harness/data/.
"""
import os, sys, json, glob, gzip, subprocess, time
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "harness"))
PAR = 5
OUT = "/tmp/exp221b"
os.makedirs(OUT, exist_ok=True)
CSV4 = os.path.join(REPO, "harness/data/spy_4y_5m.csv")
BR_GZ = os.path.join(REPO, "harness/data/breadth_10y.json.gz")
STAGED = os.path.join(REPO, "harness/data/exp221b_meta_results.json")

# ---------- stage 1: chunk CSVs (10 x ~100 trading days) ----------
def build_chunks():
    days = {}
    order = []
    with open(CSV4) as f:
        header = f.readline()
        for line in f:
            dy = line[:10]
            if dy not in days:
                days[dy] = []
                order.append(dy)
            days[dy].append(line)
    n = len(order)
    size = (n + 9) // 10
    jobs = []
    for i in range(10):
        lo, hi = i * size, min((i + 1) * size, n)
        if lo >= hi:
            break
        p = f"{OUT}/c4y_%02d.csv" % i
        if not os.path.exists(p):
            with open(p, "w") as f:
                f.write(header)
                for dy in order[lo:hi]:
                    f.writelines(days[dy])
        jobs.append((i, p, order[lo], order[hi - 1]))
    return jobs

# ---------- stage 2: breadth slices (chunk window + 5d margin) ----------
def build_bj(jobs):
    with gzip.open(BR_GZ, "rt") as f:
        breadth = json.load(f)
    for i, p, d0, d1 in jobs:
        out = f"{OUT}/c4y_bj_%02d.json" % i
        if os.path.exists(out):
            continue
        lo = (datetime.strptime(d0, "%Y-%m-%d") - timedelta(days=7)).strftime("%Y-%m-%d")
        hi = (datetime.strptime(d1, "%Y-%m-%d") + timedelta(days=7)).strftime("%Y-%m-%d")
        sl = {}
        for s, closes in breadth.items():
            sl[s] = {t: v for t, v in closes.items() if lo <= t[:10] <= hi}
        json.dump(sl, open(out, "w"))
    return None

def parse_out(txt):
    for line in txt.splitlines():
        if line.startswith("EXP189R:"):
            return json.loads(line[8:])
    return None

def run_chunk(i, csv_path, d0, d1):
    out = f"{OUT}/meta_%02d.json" % i
    if os.path.exists(out):
        return json.load(open(out))
    env = dict(os.environ, EXP189_OVERRIDES=json.dumps({"log_meta": True, "log_trades": True}),
               HARNESS_SPY_CSV=csv_path, HARNESS_BREADTH_JSON=f"{OUT}/c4y_bj_%02d.json" % i)
    from exp189_batch import WORKER
    p = subprocess.run([sys.executable, "-c", WORKER], capture_output=True, text=True,
                       env=env, cwd=REPO)
    r = parse_out(p.stdout)
    if r is None:
        print(f"chunk{i} FAIL:", p.stderr[-200:], flush=True)
        return None
    r["start"], r["end"] = d0, d1
    json.dump(r, open(out, "w"))
    print(f"chunk{i:02d}: {r['trades']}t net {r['net']:+.2f} [{d0}..{d1}]", flush=True)
    return r

if __name__ == "__main__":
    t0 = time.time()
    jobs = build_chunks()
    build_bj(jobs)
    print(f"chunks ready: {len(jobs)}", flush=True)
    with ThreadPoolExecutor(max_workers=PAR) as ex:
        futs = {ex.submit(run_chunk, *j): j[0] for j in jobs}
        res = {futs[f]: f.result() for f in futs}
    rows = [res[i] for i in sorted(res) if res[i]]
    base_net = round(sum(r["net"] for r in rows), 2)
    tot_t = sum(r["trades"] for r in rows)
    print(f"META RUN: {len(rows)} chunks {tot_t}t net {base_net:+.2f}", flush=True)

    trades = []
    for r in rows:
        for t in r.get("trade_log", []):
            t = dict(t)
            t["chunk_start"] = r["start"]
            trades.append(t)

    def agg(sel, name):
        sel = [t for t in trades if sel(t)]
        n = len(sel)
        if not n:
            return dict(bucket=name, n=0)
        net = round(sum(t["pnl"] for t in sel), 2)
        w = sum(1 for t in sel if t["pnl"] > 0)
        return dict(bucket=name, n=n, net=net, win=round(100.0 * w / n, 1))

    nz = [t for t in trades if not t.get("brkdn")]
    study = dict(
        total=dict(n=len(trades), net=round(sum(t["pnl"] for t in trades), 2),
                   meta_run_net=base_net),
        nonbrkdn_total=agg(lambda t: not t.get("brkdn"), "non-brkdn ALL"),
        pdchg_down=agg(lambda t: not t.get("brkdn") and t.get("pdchg") is not None and t["pdchg"] < 0, "pdchg<0"),
        pdchg_up=agg(lambda t: not t.get("brkdn") and t.get("pdchg") is not None and t["pdchg"] >= 0, "pdchg>=0"),
        pdchg_none=agg(lambda t: not t.get("brkdn") and t.get("pdchg") is None, "pdchg None (chunk-start)"),
    )
    out = dict(meta_run=dict(chunks=len(rows), trades=tot_t, net=base_net),
               study=study, n_trades_logged=len(trades))
    json.dump(out, open(STAGED, "w"), indent=1)
    json.dump(trades, open(f"{OUT}/trades_all.json", "w"), indent=1)
    print("SEPARATOR STUDY (non-brkdn):", json.dumps({k: v for k, v in study.items()}, indent=1), flush=True)
    print(f"DONE in {time.time()-t0:.0f}s — staged: {STAGED}", flush=True)
