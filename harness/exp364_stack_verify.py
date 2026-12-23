"""EXP364 — accepted strad1 honest-overlay + exp363 lowbreak seekh STACKED verify.

Control: STRAD1_ONLY should EXACT reproduce exp358b (+13,761.13 / -2,996.42).
Variants: +LOWBREAK_150, +HIGHBREAK_075, +COMBO (day_lev_scale product merge).

Usage: python3 harness/exp364_stack_verify.py [--par 6]
Output: harness/data/exp364_stack_verify.json
"""
import csv, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV10, BJ10 = "/tmp/spy_10y_5m.csv", "/tmp/breadth_10y.json"
STAGE = "/tmp/A10Y_OV"
OUT = os.path.join(REPO, "harness", "data", "exp364_stack_verify.json")
RXRE = re.compile(r"([\w]+): (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+) boosted (\d+)")
VARIANTS = [
    ("STRAD1_ONLY", f"{STAGE}/ov_STRAD1_ONLY.json"),
    ("STRAD1_LB150", f"{STAGE}/ov_STRAD1_LB150.json"),
    ("STRAD1_HB075", f"{STAGE}/ov_STRAD1_HB075.json"),
    ("STRAD1_COMBO", f"{STAGE}/ov_STRAD1_COMBO.json"),
]

def main():
    par = 6
    if "--par" in sys.argv:
        par = int(sys.argv[sys.argv.index("--par") + 1])
    header, days = None, {}
    with open(CSV10) as f:
        r = csv.reader(f); header = next(r)
        for row in r: days.setdefault(row[0][:10], []).append(row)
    dl = sorted(days); per = (len(dl) + 59) // 60
    chunks = []
    for i in range(60):
        cd = dl[i*per:(i+1)*per]
        if not cd: continue
        path = f"{STAGE}/chunk_{i:03d}.csv"
        if not os.path.exists(path):
            with open(path, "w", newline="") as f:
                w = csv.writer(f); w.writerow(header)
                for d in cd: w.writerows(days[d])
        chunks.append((i, path))
    jobs = [(n, i, cf) for n, _ in VARIANTS for i, cf in chunks]
    print(f"jobs={len(jobs)} PAR={par}", flush=True)

    def run_one(job):
        n, i, cf = job
        out = f"{STAGE}/x364_{n}__{i:03d}.json"
        if os.path.exists(out): return job, json.load(open(out))
        env = dict(os.environ, HARNESS_SPY_CSV=cf, HARNESS_BREADTH_JSON=BJ10,
                   HARNESS_LEV_SCALE_JSON=dict(VARIANTS)[n], VLABEL=n)
        p = subprocess.run([sys.executable, os.path.join(REPO, "harness", "variant_run.py")],
                           capture_output=True, text=True, env=env, cwd=REPO, timeout=900)
        m = RXRE.search(p.stdout)
        if not m:
            json.dump({"error": (p.stdout[-200:] + p.stderr[-200:])}, open(out, "w"))
            return job, {"error": "parse"}
        tr, net, wr, dd, boost = m.groups()[-5:]
        r = {"trades": int(tr), "net": float(net), "wr": float(wr), "dd": float(dd)}
        json.dump(r, open(out, "w"))
        return job, r

    done = errs = 0
    with ThreadPoolExecutor(max_workers=par) as ex:
        for job, r in ex.map(run_one, jobs):
            done += 1
            if "error" in r:
                errs += 1
                if errs <= 3: print(f"  !! {job[0]} {job[1]}: {r['error']}", flush=True)
            if done % 60 == 0: print(f"  ...{done}/{len(jobs)} (errors {errs})", flush=True)

    agg = {}
    for n, _ in VARIANTS:
        rows = []
        for i, _ in chunks:
            p = f"{STAGE}/x364_{n}__{i:03d}.json"
            if os.path.exists(p):
                d = json.load(open(p))
                if "error" not in d: rows.append(d)
        agg[n] = {"chunks_ok": len(rows),
                  "trades": sum(r["trades"] for r in rows),
                  "net": round(sum(r["net"] for r in rows), 2),
                  "dd_worst": round(min(r["dd"] for r in rows), 2),
                  "wr_avg": round(sum(r["wr"] for r in rows) / len(rows), 2)}
    json.dump({"variants": agg}, open(OUT, "w"), indent=1)
    print(json.dumps(agg, indent=1))

if __name__ == "__main__":
    main()
