"""EXP363 — seekh-apply: "naya-LOW break din = opportunity" (exp362 P5) ka
honest 10y engine test.

exp362 P5: 20d-low-break ke agle-din |ret| high-break se 2.5-3.5x (dono eras).
P6: high-IV dino pe ~2.7x. Ye day-level sizing overlay test hai (direction
nahi — volatility-magnet), PaperBroker day_lev_scale mechanism se:

  BASELINE      default-off (EXACT gate: official 10y syn reproduce hona chahiye)
  LOWBREAK_125/150/200  low-break dino pe size scale up
  HIGHBREAK_075         high-break (shaant) dino pe size scale down
  COMBO_150_075         dono ek saath

Usage: python3 harness/exp363_lowbreak_overlay.py [--par 6] [--chunks 60]
Output: harness/data/exp363_lowbreak_overlay.json
"""
import csv
import gzip
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV10 = "/tmp/spy_10y_5m.csv"
BJ10 = "/tmp/breadth_10y.json"
DAILY = os.path.join(REPO, "harness", "data", "spy_daily_2010_2026_yahoo.csv.gz")
STAGE = "/tmp/A10Y_OV"
OUT = os.path.join(REPO, "harness", "data", "exp363_lowbreak_overlay.json")
RXRE = re.compile(r"([\w]+): (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+) boosted (\d+)")


def build_overlays():
    rows = list(csv.DictReader(gzip.open(DAILY, "rt")))
    dates = [r["Date"] for r in rows]
    hi = {r["Date"]: float(r["High"]) for r in rows}
    lo = {r["Date"]: float(r["Low"]) for r in rows}
    low_break, high_break = [], []
    for i in range(20, len(rows)):
        d = dates[i]
        win = rows[i - 20:i]
        hh = max(float(r["High"]) for r in win)
        ll = min(float(r["Low"]) for r in win)
        if lo[d] < ll:
            low_break.append(d)
        elif hi[d] > hh:
            high_break.append(d)
    ov = {}
    for name, days, scale in (("LOWBREAK_125", low_break, 1.25), ("LOWBREAK_150", low_break, 1.5),
                              ("LOWBREAK_200", low_break, 2.0), ("HIGHBREAK_075", high_break, 0.75)):
        ov[name] = {d: scale for d in days}
    combo = dict(ov["LOWBREAK_150"]); combo.update(ov["HIGHBREAK_075"])
    ov["COMBO_150_075"] = combo
    return ov, len(low_break), len(high_break)


def main():
    par, nchunks = 6, 60
    args = sys.argv[1:]
    if "--par" in args:
        par = int(args[args.index("--par") + 1])
    if "--chunks" in args:
        nchunks = int(args[args.index("--chunks") + 1])
    os.makedirs(STAGE, exist_ok=True)

    ov_all, n_low, n_high = build_overlays()
    ov_files = {}
    for name, m in ov_all.items():
        p = f"{STAGE}/ov_{name}.json"
        if not os.path.exists(p):
            json.dump(m, open(p, "w"))
        ov_files[name] = p

    header, days = None, {}
    with open(CSV10) as f:
        r = csv.reader(f)
        header = next(r)
        for row in r:
            days.setdefault(row[0][:10], []).append(row)
    dl = sorted(days)
    per = (len(dl) + nchunks - 1) // nchunks
    chunks = []
    for i in range(nchunks):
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

    variants = [("BASELINE", None)] + [(n, p) for n, p in ov_files.items()]
    jobs = [(name, i, cf) for name, _ in variants for i, cf, _, _ in chunks]
    print(f"10y: {len(dl)} days -> {len(chunks)} chunks | low_break={n_low} high_break={n_high} | "
          f"jobs={len(jobs)} PAR={par}", flush=True)

    def run_one(job):
        name, i, cf = job
        out = f"{STAGE}/x363_{name}__{i:03d}.json"
        if os.path.exists(out):
            return job, json.load(open(out))
        env = dict(os.environ, HARNESS_SPY_CSV=cf, HARNESS_BREADTH_JSON=BJ10, VLABEL=name)
        ovp = dict(variants)[name]
        if ovp:
            env["HARNESS_LEV_SCALE_JSON"] = ovp
        try:
            p = subprocess.run([sys.executable, os.path.join(REPO, "harness", "variant_run.py")],
                               capture_output=True, text=True, env=env, cwd=REPO, timeout=900)
            m = RXRE.search(p.stdout)
            if not m:
                json.dump({"error": (p.stdout[-200:] + p.stderr[-300:])}, open(out, "w"))
                return job, {"error": "parse"}
            tr, net, wr, dd, boost = m.groups()[-5:]
            r = {"trades": int(tr), "net": float(net), "wr": float(wr), "dd": float(dd)}
            json.dump(r, open(out, "w"))
            return job, r
        except Exception as e:
            return job, {"error": f"{type(e).__name__}: {e}"}

    done = errs = 0
    with ThreadPoolExecutor(max_workers=par) as ex:
        for job, r in ex.map(run_one, jobs):
            done += 1
            if "error" in r:
                errs += 1
                if errs <= 3:
                    print(f"  !! {job[0]} chunk{job[1]}: {r['error']}", flush=True)
            if done % 60 == 0:
                print(f"  ...{done}/{len(jobs)} (errors {errs})", flush=True)

    agg = {}
    for name, _ in variants:
        rows_ = []
        for i, _, _, _ in chunks:
            p = f"{STAGE}/x363_{name}__{i:03d}.json"
            if os.path.exists(p):
                d = json.load(open(p))
                if "error" not in d:
                    rows_.append(d)
        if not rows_:
            agg[name] = {"error": "no rows"}
            continue
        agg[name] = {
            "chunks_ok": len(rows_), "trades": sum(r["trades"] for r in rows_),
            "net": round(sum(r["net"] for r in rows_), 2),
            "dd_worst": round(min(r["dd"] for r in rows_), 2),
            "wr_avg": round(sum(r["wr"] for r in rows_) / len(rows_), 2),
        }

    result = {
        "low_break_days": n_low, "high_break_days": n_high,
        "note": "low/high break = prior-20d range break (daily, committed yahoo data)",
        "variants": agg,
    }
    json.dump(result, open(OUT, "w"), indent=1)
    print(json.dumps(agg, indent=1))


if __name__ == "__main__":
    main()
