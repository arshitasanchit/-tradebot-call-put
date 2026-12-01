"""CHUNKED BACKTEST — 2y/4y ko N chunks (default 10 x ~2-month) me todke
har chunk PAR separately official stack chalao, end me combine karo.

KYUN: engine full 4y par ~45-90 min lega (superlinear). 10 chunks x ~35s
= ~6 min total + BONUS: per-window regime table (kaunsa mahina jeeta/hara).

HONEST CAVEATS (dhakosla nahi):
- Har chunk FRESH 10000 balance se shuru hota hai (balance-cascade across
  chunks NAHI milta) -> combined net = chunks ke nets ka SUM, ek continuous
  2y/4y run se EXACT match nahi hoga. Ye approximation hai, audit tool hai.
- dd per-chunk within-chunk hai; cross-chunk compounding dd kaat nahi
  sakte -> max(chunk dd) report karte hain, continuous-run dd se halka
  optimistic ho sakta hai.
- Chunk boundary par indicator warm-up reset hota hai (ATR/EMA 15+ bars
  chahiye) — 78-bar/day chunks me negligible.

Usage (repo root se):
    python harness/chunk_run.py                       # 10 chunks, 4y data
    python harness/chunk_run.py --chunks 10 --csv /tmp/spy_4y_5m.csv \
        --json /tmp/breadth_4y.json --label CHUNK4Y
"""
import os
import re
import csv
import json
import argparse
import subprocess
import sys
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ET = __import__("zoneinfo").ZoneInfo("America/New_York")


def load_days(path):
    """CSV -> {date: [row, ...]} (trading-day order preserved)."""
    days = {}
    with open(path) as f:
        rdr = csv.reader(f)
        header = next(rdr)
        for row in rdr:
            ts = datetime.fromisoformat(row[0])
            days.setdefault(ts.date().isoformat(), []).append(row)
    return header, days


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunks", type=int, default=10)
    ap.add_argument("--csv", default="/tmp/spy_4y_5m.csv")
    ap.add_argument("--json", default="/tmp/breadth_4y.json")
    ap.add_argument("--label", default="CHUNK")
    ap.add_argument("--parallel", type=int, default=0,
                    help="N chunks ek saath (0 = serial). 5 cores par --parallel 5 recommended")
    args = ap.parse_args()

    if not os.path.exists(args.csv):
        sys.exit(f"CSV nahi mila: {args.csv} — pehle setup_data.py --fetch --days 1460")
    if not os.path.exists(args.json):
        sys.exit(f"breadth json nahi mila: {args.json}")

    header, days = load_days(args.csv)
    dl = sorted(days)
    n = args.chunks
    per = (len(dl) + n - 1) // n
    print(f"{args.csv}: {len(dl)} trading days -> {n} chunks x ~{per} days "
          f"(~2 mahine) | breadth: {args.json}")

    results = []

    def run_chunk(i, chunk_days):
        path = f"/tmp/{args.label}_{i+1:02d}.csv"
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            for d in chunk_days:
                w.writerows(days[d])
        env = dict(os.environ,
                   HARNESS_SPY_CSV=path,
                   HARNESS_BREADTH_JSON=args.json)
        p = subprocess.run([sys.executable, os.path.join(REPO, "harness", "official_stack.py")],
                           capture_output=True, text=True, env=env, cwd=REPO)
        m = re.search(r"official_stack: (\d+) trades net ([+-][\d.]+) "
                      r"win% ([\d.]+) dd (-?[\d.]+) boosted (\d+)", p.stdout)
        if not m:
            return (None, f"chunk {i+1:02d} {chunk_days[0]}..{chunk_days[-1]}: PARSE FAIL\n"
                    f"{p.stdout[-300:]}{p.stderr[-300:]}")
        tr, net, wr, dd, boost = m.groups()
        r = dict(chunk=i + 1, start=chunk_days[0], end=chunk_days[-1],
                 days=len(chunk_days), trades=int(tr), net=float(net),
                 wr=float(wr), dd=float(dd), boosted=int(boost))
        return (r, f"chunk {r['chunk']:02d}: {r['start']}..{r['end']} ({r['days']}d) "
                f"-> {r['trades']} trades net {r['net']:+.2f} wr {r['wr']}% dd {r['dd']} boosted {r['boosted']}")

    jobs = []
    for i in range(n):
        chunk_days = dl[i * per:(i + 1) * per]
        if chunk_days:
            jobs.append((i, chunk_days))

    if args.parallel and args.parallel > 0:
        with ThreadPoolExecutor(max_workers=args.parallel) as ex:
            futs = [ex.submit(run_chunk, i, cd) for i, cd in jobs]
            for fut in futs:
                r, msg = fut.result()
                print(msg, flush=True)
                if r:
                    results.append(r)
    else:
        for i, cd in jobs:
            r, msg = run_chunk(i, cd)
            print(msg, flush=True)
            if r:
                results.append(r)

    results.sort(key=lambda r: r["chunk"])

    if not results:
        sys.exit("koi chunk parse nahi hua — upar errors dekho")

    tot_tr = sum(r["trades"] for r in results)
    tot_net = sum(r["net"] for r in results)
    wins = sum(round(r["trades"] * r["wr"] / 100) for r in results)
    wr = 100 * wins / max(tot_tr, 1)
    worst_dd = min(r["dd"] for r in results)
    pos_chunks = sum(1 for r in results if r["net"] > 0)
    best = max(results, key=lambda r: r["net"])
    worst = min(results, key=lambda r: r["net"])
    print("\n=== COMBINED (chunk-sum approximation — cascade nahi) ===")
    print(f"{args.label}_COMBINED: {tot_tr} trades net {tot_net:+.2f} win% {wr:.1f} "
          f"dd {worst_dd} (max chunk) | positive chunks {pos_chunks}/{len(results)}")
    print(f"best chunk: {best['start']}..{best['end']} net {best['net']:+.2f} | "
          f"worst chunk: {worst['start']}..{worst['end']} net {worst['net']:+.2f}")
    out = f"/tmp/{args.label}_results.json"
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"per-chunk detail -> {out}")


if __name__ == "__main__":
    main()
