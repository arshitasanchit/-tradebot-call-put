"""EXP366 — EXACT full-path dd via chunk equity-stitch.

60 date-ordered chunks (0DTE = no cross-chunk positions) -> per-chunk trade
events -> stitched equity path -> TRUE max drawdown. EXACT gate: chunk net
sums == exp364 aggregates. Replaces 2x ~2h full-path single runs.

Usage: python3 harness/exp366_fullpath_dd.py [--par 6]
Output: harness/data/exp366_fullpath_dd.json
"""
import csv
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV10, BJ10 = "/tmp/spy_10y_5m.csv", "/tmp/breadth_10y.json"
STAGE = "/tmp/A10Y_OV"
OUT = os.path.join(REPO, "harness", "data", "exp366_fullpath_dd.json")
RXRE = re.compile(r"([\w]+): (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+) boosted (\d+)")
VARIANTS = [("STRAD1_ONLY", f"{STAGE}/ov_STRAD1_ONLY.json"),
            ("STRAD1_COMBO", f"{STAGE}/ov_STRAD1_COMBO.json")]


def main():
    par = 6
    if "--par" in sys.argv:
        par = int(sys.argv[sys.argv.index("--par") + 1])
    header, days = None, {}
    with open(CSV10) as f:
        r = csv.reader(f)
        header = next(r)
        for row in r:
            days.setdefault(row[0][:10], []).append(row)
    dl = sorted(days)
    per = (len(dl) + 59) // 60
    chunks = []
    for i in range(60):
        cd = dl[i * per:(i + 1) * per]
        if not cd:
            continue
        path = f"{STAGE}/chunk_{i:03d}.csv"
        if not os.path.exists(path):
            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(header)
                for d in cd:
                    w.writerows(days[d])
        chunks.append((i, path, cd[0], cd[-1]))
    jobs = [(n, i, cf) for n, _ in VARIANTS for i, cf, _, _ in chunks]
    print(f"jobs={len(jobs)} PAR={par}", flush=True)

    def run_one(job):
        n, i, cf = job
        out = f"{STAGE}/x366_{n}__{i:03d}.json"
        if os.path.exists(out):
            return job, json.load(open(out))
        env = dict(os.environ, HARNESS_SPY_CSV=cf, HARNESS_BREADTH_JSON=BJ10,
                   HARNESS_LEV_SCALE_JSON=dict(VARIANTS)[n], VLABEL=n,
                   EXP366_DUMP=out)
        p = subprocess.run([sys.executable, os.path.join(REPO, "harness", "exp366_tradedump_worker.py")],
                           capture_output=True, text=True, env=env, cwd=REPO, timeout=900)
        m = RXRE.search(p.stdout)
        if not m:
            return job, {"error": (p.stdout[-150:] + p.stderr[-250:])}
        tr, net, wr, dd, boost = m.groups()[-5:]
        return job, {"trades": int(tr), "net": float(net), "wr": float(wr), "dd": float(dd)}

    errs = 0
    with ThreadPoolExecutor(max_workers=par) as ex:
        for job, r in ex.map(run_one, jobs):
            if "error" in r:
                errs += 1
                if errs <= 3:
                    print(f"  !! {job[0]} {job[1]}: {r['error']}", flush=True)
    print(f"chunk runs done (errors {errs})", flush=True)

    result = {}
    for n, _ in VARIANTS:
        evs = []
        tot_n = 0
        tot_net = 0.0
        for i, _, _, _ in chunks:
            p = f"{STAGE}/x366_{n}__{i:03d}.json"
            if os.path.exists(p):
                d = json.load(open(p))
                evs.extend(d.get("events", []))
                tot_n += d.get("n", 0)
                tot_net += d.get("net", 0.0)
        evs.sort(key=lambda e: e[0])
        equity = peak = 10000.0
        max_dd = 0.0
        for _, _, pnl in evs:
            equity += pnl
            peak = max(peak, equity)
            max_dd = min(max_dd, (equity - peak) / peak * 100)
        result[n] = {"n_trades": tot_n, "net_sum": round(tot_net, 2),
                     "stitched_dd_pct": round(max_dd, 2), "events": len(evs)}
        print(f"{n}: n={tot_n} net={tot_net:.2f} FULL-PATH DD={max_dd:.2f}%", flush=True)
    json.dump(result, open(OUT, "w"), indent=1)
    print("WROTE", OUT)


if __name__ == "__main__":
    main()
