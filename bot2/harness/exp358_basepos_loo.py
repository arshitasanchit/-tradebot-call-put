"""EXP358 — BASE/POS entry-side baked knobs ka honest 10y LOO (SACH CARD gap).

11 knobs: 7 FX (min_flags, bullseye_th, min_truth_score, crowd_rush_th,
gap_dn_boost_th, doji_body_frac, csd_lookback) + 4 POS (mult, fl_mult,
box_th, ign_th, fl_th — 5 me se). Neutral = documented weaker alternative
(config comments); delta sign = fraud detector (weaken IMPROVE -> baked
strictness fraud; weaken HURT -> KEEP). Overlay ON (exp355 infra).

POS_JSON env ke through — run_official(pos_over) default-off EXACT-verified.

Usage: python3 harness/exp358_basepos_loo.py [--par 6] [--chunks 60]
"""
import csv
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV10 = "/tmp/spy_10y_5m.csv"
BJ10 = "/tmp/breadth_10y.json"
LEVSCALE = os.path.join(REPO, "harness", "data", "strad1_lev_scale.json")
STAGE = "/tmp/A10Y_OV3"
OUT = os.path.join(REPO, "harness", "data", "exp358_basepos_loo.json")
RXRE = re.compile(r"([\w]+): (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+) boosted (\d+)")

VARIANTS = [
    ("mf2",       {}, {"min_flags": 2}, {}),
    ("be05",      {}, {"bullseye_th": 0.5}, {}),
    ("truth4",    {}, {"min_truth_score": 4}, {}),
    ("crowd2",    {}, {"crowd_rush_th": 2.0}, {}),
    ("gapdn0",    {}, {"gap_dn_boost_th": 0.0}, {}),
    ("doji015",   {}, {"doji_body_frac": 0.15}, {}),
    ("csd2",      {}, {"csd_lookback": 2}, {}),
    ("mult1",     {}, {}, {"mult": 1.0}),
    ("flmult1",   {}, {}, {"fl_mult": 1.0}),
    ("box25",     {}, {}, {"box_th": 2.5}),
    ("ign1",      {}, {}, {"ign_th": 1.0}),
    ("fl15",      {}, {}, {"fl_th": 1.5}),
]

def main():
    par, nchunks = 6, 60
    args = sys.argv[1:]
    if "--par" in args: par = int(args[args.index("--par") + 1])
    if "--chunks" in args: nchunks = int(args[args.index("--chunks") + 1])
    os.makedirs(STAGE, exist_ok=True)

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
    print(f"10y: {len(dl)} days -> {len(chunks)} chunks ({chunks[0][2]}..{chunks[-1][3]}) PAR={par} overlay=ON", flush=True)

    variants = [("BASELINE", {}, {}, {})] + list(VARIANTS)
    jobs = [(name, i, cf, r_over, f_over, p_over) for name, r_over, f_over, p_over in variants for i, cf, _, _ in chunks]
    print(f"jobs: {len(jobs)} ({len(variants)} variants x {len(chunks)} chunks)", flush=True)

    def run_one(job):
        name, i, cf, r_over, f_over, p_over = job
        out = f"{STAGE}/{name}__{i:03d}.json"
        if os.path.exists(out):
            return job, json.load(open(out))
        env = dict(os.environ, HARNESS_SPY_CSV=cf, HARNESS_BREADTH_JSON=BJ10,
                   HARNESS_LEV_SCALE_JSON=LEVSCALE,
                   RISKX_JSON=json.dumps(r_over), FX_JSON=json.dumps(f_over),
                   POS_JSON=json.dumps(p_over), VLABEL=name)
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
            if done % 24 == 0:
                print(f"  ...{done}/{len(jobs)} (errors {errs})", flush=True)
    print(f"runs done: {done}, errors: {errs}", flush=True)

    agg = {}
    for name, _, _, _ in variants:
        rows = [json.load(open(f"{STAGE}/{name}__{i:03d}.json"))
                for i, _, _, _ in chunks if os.path.exists(f"{STAGE}/{name}__{i:03d}.json")
                and "error" not in json.load(open(f"{STAGE}/{name}__{i:03d}.json"))]
        if not rows:
            continue
        agg[name] = {"trades": sum(r["trades"] for r in rows), "net": round(sum(r["net"] for r in rows), 2),
                     "worst_dd": min(r["dd"] for r in rows), "chunks_ok": len(rows)}

    base = agg.get("BASELINE")
    if not base:
        sys.exit("BASELINE fail — dekho kya hua")
    result = {"exp": "exp358 BASE/POS entry-knobs honest 10y LOO (overlay ON, neutral=weaker alt; weaken IMPROVE -> fraud)",
              "overlay": {"file": "harness/data/strad1_lev_scale.json", "days": 906, "dte1_filter": 1},
              "baseline": base, "variants": {}}
    print(f"\nBASELINE (overlay ON): {base['trades']}t net {base['net']:+.2f} worst-chunk-dd {base['worst_dd']} ({base['chunks_ok']} chunks)", flush=True)
    print("=== RANKING (delta = baseline - variant; POSITIVE = variant better = baked strictness FRAUD) ===", flush=True)
    for name, a in sorted(agg.items(), key=lambda kv: kv[1]["net"] - base["net"], reverse=True):
        if name == "BASELINE":
            continue
        delta = round(a["net"] - base["net"], 2)
        verdict = "FRAUD (weaken improve -> un-bake/loosen candidate)" if delta > 0 else "KEEP (baked value better)"
        result["variants"][name] = {**a, "delta": delta, "verdict": verdict}
        print(f"{name:10s}: {a['trades']:5d}t net {a['net']:>+12.2f} delta {delta:>+11.2f} dd {a['worst_dd']:>9.2f} ({a['chunks_ok']} chunks) -> {verdict}", flush=True)
    json.dump(result, open(OUT, "w"), indent=1)
    print(f"detail -> {OUT}", flush=True)

if __name__ == "__main__":
    main()
