"""exp221-bridge adaptive-gate screens: 10y K-family + 4y chunk-audit."""
import os, sys, json, time, subprocess
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "harness"))
PAR4 = 5
OUT4 = "/tmp/exp221b"
STAGED = os.path.join(REPO, "harness/data/exp221e_adapt_results.json")

from exp189_batch import run_10y, WORKER, parse_out


def run_4y_chunk(i, csv_path, over, tag):
    out = f"{OUT4}/{tag}_%02d.json" % i
    if os.path.exists(out):
        return json.load(open(out))
    env = dict(os.environ, EXP189_OVERRIDES=json.dumps(over),
               HARNESS_SPY_CSV=csv_path,
               HARNESS_BREADTH_JSON=f"{OUT4}/c4y_bj_%02d.json" % i)
    p = subprocess.run([sys.executable, "-c", WORKER], capture_output=True, text=True,
                       env=env, cwd=REPO)
    r = parse_out(p)
    if r is None:
        print(f"{tag} chunk{i} FAIL:", p.stderr[-200:], flush=True)
        return None
    json.dump(r, open(out, "w"))
    return r


if __name__ == "__main__":
    t0 = time.time()
    res = {}
    print("=== 10y ADAPT K-FAMILY (era163 chunks resume-safe) ===", flush=True)
    for k in (10, 20, 40):
        res["y10_adapt_k%d" % k] = run_10y("e221c_adapt_k%d" % k,
                                           {"upday_adapt": True, "upday_adapt_k": k})
    print("=== 4y CHUNK-AUDIT K=20 (base cached e221d_c4y_base) ===", flush=True)
    csvs = [f"{OUT4}/c4y_%02d.csv" % i for i in range(10)]
    jobs = [(i, c) for i, c in enumerate(csvs) if os.path.exists(c)]
    with ThreadPoolExecutor(max_workers=PAR4) as ex:
        f2 = {i: ex.submit(run_4y_chunk, i, c, {"upday_adapt": True, "upday_adapt_k": 20}, "e221e_c4y_adapt20") for i, c in jobs}
        up = {i: f2[i].result() for i in f2}
    rows, better, worse, same = [], 0, 0, 0
    for i in sorted(j[0] for j in jobs):
        b = json.load(open(f"{OUT4}/e221d_c4y_base_%02d.json" % i)) if os.path.exists(f"{OUT4}/e221d_c4y_base_%02d.json" % i) else None
        u = up.get(i)
        if not b or not u:
            continue
        d = round(u["net"] - b["net"], 2)
        rows.append(dict(chunk=i, base_net=b["net"], adapt_net=u["net"], delta=d))
        better += d > 0
        worse += d < 0
        same += d == 0
    res["audit4y_k20"] = dict(better=better, worse=worse, same=same, bar_pass=better >= 6,
                              base_net=round(sum(r["base_net"] for r in rows), 2),
                              adapt_net=round(sum(r["adapt_net"] for r in rows), 2),
                              per_chunk=rows)
    print(f"4y AUDIT K=20: {better} better / {worse} worse / {same} same (bar 6/10+)", flush=True)
    for r in rows:
        print(f"  chunk{r['chunk']:02d}: {r['base_net']:+8.2f} -> {r['adapt_net']:+8.2f}  d {r['delta']:+8.2f}", flush=True)
    json.dump(res, open(STAGED, "w"), indent=1)
    print(f"DONE in {time.time()-t0:.0f}s - staged: {STAGED}", flush=True)
