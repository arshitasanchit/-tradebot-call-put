"""exp221-bridge STEP-3: 10y screen of upday_block (causal pdchg gate).

Rebuilds /tmp/era163_*.csv (120 x 21d chunks) + /tmp/era163_bj_%03d.json
(5d margin) exactly per era163_10y.py pattern (wiped /tmp), then runs
exp189_batch.run_10y: BASE sanity (expect +9,093.68 ref) then upday_block
th family. Resume-safe at both stages.
"""
import os, sys, csv, json, gzip, time
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "harness"))
CSV10 = os.path.join(REPO, "harness/data/spy_10y_5m.csv")
BR_GZ = os.path.join(REPO, "harness/data/breadth_10y.json.gz")
PER = 21
PAR = 8

from exp189_batch import run_10y


def naive(ts):
    if ts.tzinfo is None:
        return ts
    return ts.astimezone(timezone.utc).replace(tzinfo=None)


def build_chunks():
    hdr, days = None, {}
    with open(CSV10) as f:
        r = csv.reader(f)
        hdr = next(r)
        for row in r:
            ts = datetime.fromisoformat(row[0]).date().isoformat()
            days.setdefault(ts, []).append(row)
    dl = sorted(days)
    chunks = [dl[i * PER:(i + 1) * PER] for i in range((len(dl) + PER - 1) // PER)]
    chunks = [c for c in chunks if c]
    print(f"10y: {len(dl)} trading days -> {len(chunks)} chunks x ~{PER}d "
          f"({chunks[0][0]} .. {chunks[-1][-1]})", flush=True)

    with gzip.open(BR_GZ, "rt") as f:
        full_bj = json.load(f)
    MARGIN = timedelta(days=5)
    for i, ch in enumerate(chunks):
        sf = f"/tmp/era163_bj_{i:03d}.json"
        if not os.path.exists(sf):
            lo = naive(datetime.fromisoformat(ch[0] + "T00:00:00")) - MARGIN
            hi = naive(datetime.fromisoformat(ch[-1] + "T23:59:59"))
            sl = {s: {t: v for t, v in cl.items() if lo <= naive(datetime.fromisoformat(t)) <= hi}
                  for s, cl in full_bj.items()}
            json.dump(sl, open(sf, "w"))
    del full_bj
    print("slices ready", flush=True)

    for i, ch in enumerate(chunks):
        path = f"/tmp/era163_{i:03d}.csv"
        if not os.path.exists(path):
            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(hdr)
                for d in ch:
                    w.writerows(days[d])
    print("csv chunk files ready", flush=True)
    return len(chunks)


if __name__ == "__main__":
    t0 = time.time()
    n = build_chunks()
    screens = []
    base = run_10y("e221b_base", {})
    if not base or abs(base["net"] - 9093.68) > 5.0:
        print("BASE10Y MISMATCH vs ref +9093.68 - STOP (chunk/bj build wrong)", flush=True)
        sys.exit(1)
    print("BASE10Y SANITY PASS (+9093.68 EXACT-match window)", flush=True)
    screens.append(("base", base))
    for th in (0.0, 0.5, 1.0):
        r = run_10y("e221b_upday_%s" % str(th).replace("-", "m").replace(".", "p"),
                    {"upday_block": True, "upday_th": th})
        screens.append((f"upday_th={th}", r))
    print("=== STEP-3 SCREEN SUMMARY (10y, ref base +9093.68) ===", flush=True)
    for tag, r in screens:
        if r:
            print(f"{tag:14s} {r['trades']}t net {r['net']:+.2f} "
                  f"era pre {r['era']['pre2022']:+.0f} post {r['era']['post2022']:+.0f} "
                  f"errs {r['errors']}", flush=True)
    print(f"DONE in {time.time()-t0:.0f}s", flush=True)
