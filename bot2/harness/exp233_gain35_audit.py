#!/usr/bin/env python3
"""exp233 STEP-2: 4y chunk-audit for time_stop_min_gain_pct 3.5 (fresh base per base-refresh rule).

10 chunks (/tmp/exp221b/c4y_*.csv, Dec-2022+ window): current-defaults base vs gain3.5 -> 6/10 bar.
"""
import os, sys, json
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "harness"))
PAR4 = 5
OUT4 = "/tmp/exp221b"
STAGED = os.path.join(REPO, "harness/data/exp233_gain35_audit.json")

from exp189_batch import WORKER, parse_out


def run_4y_chunk(i, csv_path, over, tag):
    out = f"{OUT4}/{tag}_%02d.json" % i
    if os.path.exists(out):
        return json.load(open(out))
    env = dict(os.environ, EXP189_OVERRIDES=json.dumps(over),
               HARNESS_SPY_CSV=csv_path,
               HARNESS_BREADTH_JSON=f"{OUT4}/c4y_bj_%02d.json" % i)
    import subprocess
    p = subprocess.run([sys.executable, "-c", WORKER], capture_output=True, text=True,
                       env=env, cwd=REPO)
    r = parse_out(p)
    if r is None:
        print(f"{tag} chunk{i} FAIL:", p.stderr[-200:], flush=True)
        return None
    json.dump(r, open(out, "w"))
    return r


def main():
    csvs = sorted(f"{OUT4}/c4y_%02d.csv" % i for i in range(10)
                  if os.path.exists(f"{OUT4}/c4y_%02d.csv" % i))
    jobs = [(i, c) for i, c in enumerate(csvs)]
    over = {"fx": {"time_stop_min_gain_pct": 3.5}}
    with ThreadPoolExecutor(max_workers=PAR4) as ex:
        f1 = {i: ex.submit(run_4y_chunk, i, c, {}, "e233_c4y_base") for i, c in jobs}
        f2 = {i: ex.submit(run_4y_chunk, i, c, over, "e233_c4y_g35") for i, c in jobs}
        base = {i: f1[i].result() for i in f1}
        g35 = {i: f2[i].result() for i in f2}
    rows, better, worse, same = [], 0, 0, 0
    for i in sorted(base):
        b, u = base.get(i), g35.get(i)
        if not b or not u:
            continue
        d = round(u["net"] - b["net"], 2)
        rows.append(dict(chunk=i, start=b.get("start", ""), base_net=b["net"], base_trades=b["trades"],
                         g35_net=u["net"], g35_trades=u["trades"], delta=d))
        better += d > 0
        worse += d < 0
        same += d == 0
    tot_b = round(sum(r["base_net"] for r in rows), 2)
    tot_u = round(sum(r["g35_net"] for r in rows), 2)
    verdict = f"4y AUDIT: {better} better / {worse} worse / {same} same | base {tot_b} -> g35 {tot_u} ({round(tot_u-tot_b,2)}) | bar 6/10: {'PASS' if better >= 6 else 'FAIL'}"
    print(verdict)
    out = {"round": "exp233 gain3.5 4y chunk-audit (fresh base = current defaults)", "rows": rows,
           "better": better, "worse": worse, "same": same, "base_total": tot_b, "g35_total": tot_u,
           "verdict": verdict}
    json.dump(out, open(STAGED, "w"), indent=1)


if __name__ == "__main__":
    main()
