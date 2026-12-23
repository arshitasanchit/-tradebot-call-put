"""exp173 Stage-B — TP15 (tp_pct 9->15) 10y chunk verify.

Official window pe TP15 RULE PASS hua (+5638.01 vs +5598.75, dd same).
Ab 120 era163 chunks PAR=8 pe BASE (micro172 se) vs TP15 (fresh run).
Era-split 2022-01-01 mandatory. Bake tabhi jab 10y net bade + dd profile kharab na ho.
"""
import os, re, sys, json, glob, time, subprocess
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAR = 8
JOBS = sorted(glob.glob("/tmp/era163_*.csv"))
JOBS = [p for p in JOBS if "bj" not in p]


def chunk_start(csv_path):
    with open(csv_path) as f:
        f.readline()
        return f.readline().split(",")[0][:10]


def run_tp15(i, csv_path):
    bj = csv_path.replace(".csv", "_bj.json").replace("era163_", "era163_bj_")
    bj = bj.replace("_bj_bj", "_bj")
    if not os.path.exists(bj):
        cand = glob.glob("/tmp/era163_bj_%03d.json" % i)
        bj = cand[0] if cand else None
    out = "/tmp/exp173_tp15_%03d.json" % i
    if os.path.exists(out):
        return json.load(open(out))
    env = dict(os.environ, HARNESS_SPY_CSV=csv_path, HARNESS_BREADTH_JSON=bj)
    code = ("import sys,os;sys.path.insert(0,%r);sys.path.insert(0,os.path.join(%r,'harness'));"
            "from official_stack import run_official;"
            "run_official('exp173tp15', None, {'tp_pct': 15.0})" % (REPO, REPO))
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=REPO)
    m = re.search(r"exp173tp15: (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+)", p.stdout)
    if not m:
        return None
    tr, net, wr, dd = m.groups()
    r = dict(trades=int(tr), net=float(net), wr=float(wr), dd=float(dd), start=chunk_start(csv_path))
    json.dump(r, open(out, "w"))
    return r


def base_chunk(i):
    try:
        t = json.load(open("/tmp/micro172_%03d.json" % i))
        return dict(trades=len(t), net=sum(x["pnl"] for x in t),
                    start=t[0]["entry_ts"][:10] if t else chunk_start(JOBS[i]))
    except Exception:
        return None


def summarize(rows, tag):
    rows = [r for r in rows if r]
    tot_t = sum(r["trades"] for r in rows)
    tot_n = sum(r["net"] for r in rows)
    pos = sum(1 for r in rows if r["net"] > 0)
    worst = min(r["net"] for r in rows)
    era = {"pre2022": [0, 0.0], "post2022": [0, 0.0]}
    for r in rows:
        k = "pre2022" if r["start"] < "2022-01-01" else "post2022"
        era[k][0] += r["trades"]
        era[k][1] += r["net"]
    print(f"[{tag}] {len(rows)}/120 {tot_t}t net {tot_n:+.2f} pos {pos}/120 worst-chunk {worst:+.0f} "
          f"| era pre2022 {era['pre2022'][0]}t {era['pre2022'][1]:+.0f} / post2022 {era['post2022'][0]}t {era['post2022'][1]:+.0f}", flush=True)
    return dict(trades=tot_t, net=tot_n, pos=pos, worst=worst, era=era)


t0 = time.time()
res, errs = [], []
with ThreadPoolExecutor(max_workers=PAR) as ex:
    futs = {ex.submit(run_tp15, i, c): i for i, c in enumerate(JOBS)}
    for f in futs:
        i = futs[f]
        r = f.result()
        if r:
            res.append(r)
        else:
            errs.append(i)
print(f"TP15 chunks done in {time.time()-t0:.0f}s, errors {len(errs)} {errs[:5]}", flush=True)

tp15 = summarize(res, "TP15")
base = summarize([base_chunk(i) for i in range(len(JOBS))], "BASE")

out = dict(tp15=tp15, base=base, errors=errs)
json.dump(out, open("/tmp/exp173_10y_results.json", "w"), indent=1)
print("STAGED /tmp/exp173_10y_results.json", flush=True)
print("EXP173 10Y CHUNK VERIFY DONE", flush=True)
