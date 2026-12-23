"""exp221-bridge STEP-4: bake-bar screens for upday_block th=0.0.

A) official window (60d): net AND dd vs baseline 22t +5731.07 / -17.19
B) 10y sensitivity th=-0.5 / -1.0 (monotonicity of the th family)
C) 4y chunk-audit: 10 chunks (exp221b c4y) base vs upday0 -> 6/10 bar
"""
import os, sys, json, time, subprocess
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "harness"))
os.environ["HARNESS_SPY_CSV"] = "/tmp/spy_60d_5m.csv"
os.environ["HARNESS_BREADTH_JSON"] = "/tmp/breadth_5m.json"
PAR4 = 5
OUT4 = "/tmp/exp221b"
STAGED = os.path.join(REPO, "harness/data/exp221d_bakebar_results.json")

from exp189_batch import run_local, run_10y, WORKER, parse_out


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


def audit4y():
    csvs = sorted(f"{OUT4}/c4y_%02d.csv" % i for i in range(10)
                  if os.path.exists(f"{OUT4}/c4y_%02d.csv" % i))
    jobs = [(i, c) for i, c in enumerate(csvs)]
    with ThreadPoolExecutor(max_workers=PAR4) as ex:
        f1 = {i: ex.submit(run_4y_chunk, i, c, {}, "e221d_c4y_base") for i, c in jobs}
        f2 = {i: ex.submit(run_4y_chunk, i, c, {"upday_block": True, "upday_th": 0.0}, "e221d_c4y_up0") for i, c in jobs}
        base = {i: f1[i].result() for i in f1}
        up0 = {i: f2[i].result() for i in f2}
    rows, better, worse, same = [], 0, 0, 0
    for i in sorted(base):
        b, u = base.get(i), up0.get(i)
        if not b or not u:
            continue
        d = round(u["net"] - b["net"], 2)
        rows.append(dict(chunk=i, start=b.get("start", ""), base=dict(trades=b["trades"], net=b["net"]),
                         up0=dict(trades=u["trades"], net=u["net"]), delta=d))
        better += d > 0
        worse += d < 0
        same += d == 0
    tot_b = round(sum(r["base"]["net"] for r in rows), 2)
    tot_u = round(sum(r["up0"]["net"] for r in rows), 2)
    print(f"4y AUDIT: {better} better / {worse} worse / {same} same "
          f"(bar: 6/10+) base {tot_b:+.2f} -> up0 {tot_u:+.2f}", flush=True)
    for r in rows:
        print(f"  chunk{r['chunk']:02d}: {r['base']['net']:+8.2f} -> {r['up0']['net']:+8.2f}  d {r['delta']:+8.2f}", flush=True)
    return dict(better=better, worse=worse, same=same, bar_pass=better >= 6,
                base_net=tot_b, up0_net=tot_u, per_chunk=rows)


if __name__ == "__main__":
    t0 = time.time()
    res = {}
    print("=== A: OFFICIAL WINDOW ===", flush=True)
    res["official_base"] = run_local("OFF-BASE", {})
    res["official_up0"] = run_local("OFF-UP0", {"upday_block": True, "upday_th": 0.0})
    print("=== B: 10y SENSITIVITY (th below 0) ===", flush=True)
    res["y10_up_m0p5"] = run_10y("e221b_upday_m0p5", {"upday_block": True, "upday_th": -0.5})
    res["y10_up_m1p0"] = run_10y("e221b_upday_m1p0", {"upday_block": True, "upday_th": -1.0})
    print("=== C: 4y CHUNK-AUDIT (6/10 bar) ===", flush=True)
    res["audit4y"] = audit4y()
    json.dump(res, open(STAGED, "w"), indent=1)
    print(f"DONE in {time.time()-t0:.0f}s - staged: {STAGED}", flush=True)
