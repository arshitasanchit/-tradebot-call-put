"""EXP369 — missing-era engine run (2010-2015, SPX/10 proxy, honest approximations).

Data: histdata SPX 1-min (REAL price) -> 5m SPY-proxy (x0.1), volume MODELED
(84-slot U-shape profile x real Yahoo daily vol), breadth NEUTRAL (flat sectors
-> fracs (0,0), feature-off, conservative). ENGINE RESULTS = APPROXIMATION,
never bake-able; era-generalization evidence only.

Variants: NO_OV (no overlay) vs BREAK_OV (LB150+HB075 merged, break days only).
Parallel: 30 chunks x 2 variants, variant_run.py official stack.
"""
import os, sys, json, re, subprocess
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE = "/tmp/MISSINGERA"
CHUNKS = 30
PAR = 8
OUT = os.path.join(REPO, "harness", "data", "exp369_missingera_engine.json")
RXRE = re.compile(r"(\S+): (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd ([+-]?[\d.]+)")

def run_one(job):
    name, i, ov = job
    cf = f"{STAGE}/chunk_{i:03d}.csv"
    out = f"{STAGE}/x369_{name}__{i:03d}.json"
    if os.path.exists(out):
        return job, json.load(open(out))
    env = dict(os.environ, HARNESS_SPY_CSV=cf,
               HARNESS_BREADTH_JSON="/tmp/breadth_neutral_2010_2015.json",
               VLABEL=f"{name}_c{i:03d}")
    if ov:
        env["HARNESS_LEV_SCALE_JSON"] = ov
    try:
        p = subprocess.run([sys.executable, os.path.join(REPO, "harness", "variant_run.py")],
                           capture_output=True, text=True, env=env, cwd=REPO, timeout=900)
        m = RXRE.search(p.stdout)
        if not m:
            json.dump({"error": (p.stdout[-200:] + p.stderr[-300:])}, open(out, "w"))
            return job, {"error": "parse"}
        tr, net, wr, dd = m.groups()[1:]
        r = {"trades": int(tr), "net": float(net), "wr": float(wr), "dd": float(dd)}
        json.dump(r, open(out, "w"))
        return job, r
    except Exception as e:
        return job, {"error": f"{type(e).__name__}: {e}"}

def main():
    os.makedirs(STAGE, exist_ok=True)
    jobs = []
    for i in range(CHUNKS):
        if not os.path.exists(f"{STAGE}/chunk_{i:03d}.csv"):
            sys.exit(f"chunk_{i:03d}.csv missing — pehle chunking karo")
        jobs.append(("NO_OV", i, None))
        jobs.append(("BREAK_OV", i, f"{STAGE}/ov_BREAK.json"))
    done = errs = 0
    with ThreadPoolExecutor(max_workers=PAR) as ex:
        for job, r in ex.map(run_one, jobs):
            done += 1
            if "error" in r:
                errs += 1
                if errs <= 3:
                    print(f"  !! {job[0]} chunk{job[1]:03d}: {r['error']}", flush=True)
            if done % 12 == 0:
                print(f"  ...{done}/{len(jobs)} (errors {errs})", flush=True)
    print(f"runs done: {done}, errors: {errs}", flush=True)

    agg = {}
    for name in ("NO_OV", "BREAK_OV"):
        rows = [json.load(open(f"{STAGE}/x369_{name}__{i:03d}.json"))
                for i in range(CHUNKS)
                if os.path.exists(f"{STAGE}/x369_{name}__{i:03d}.json")
                and "error" not in json.load(open(f"{STAGE}/x369_{name}__{i:03d}.json"))]
        if not rows:
            continue
        agg[name] = {"trades": sum(r["trades"] for r in rows),
                     "net": round(sum(r["net"] for r in rows), 2),
                     "worst_dd": min(r["dd"] for r in rows),
                     "wr": round(sum(r["wr"] for r in rows) / len(rows), 1),
                     "chunks_ok": len(rows)}

    result = {"exp": "exp369 missing-era engine (2010-2015 SPX/10 proxy, MODELED volume, NEUTRAL breadth — APPROXIMATION, not bake-able)",
              "variants": agg,
              "delta_noov_to_breakov": round(agg.get("BREAK_OV", {}).get("net", 0) - agg.get("NO_OV", {}).get("net", 0), 2) if agg else None,
              "labels": {"price": "REAL (SPX 1-min x0.1)", "volume": "MODELED (84-slot U-shape x Yahoo daily)",
                         "breadth": "NEUTRAL flat (feature-off)", "premise_check": "exp368 corrected break-ratio SPX 2010-15 = 1.29 (era-consistent vs SPY 2016-25 = 1.43)"}}
    json.dump(result, open(OUT, "w"), indent=1)
    for name, a in agg.items():
        print(f"{name:10s}: {a['trades']:5d}t net {a['net']:>+12.2f} wr {a['wr']}% worst-chunk-dd {a['worst_dd']:>9.2f} ({a['chunks_ok']}/30 chunks)", flush=True)
    print(f"detail -> {OUT}", flush=True)

if __name__ == "__main__":
    main()
