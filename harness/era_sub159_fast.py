"""exp159 FAST SCREEN — 2022+ era sub-audit, 5-min budget (FAST AUDIT THUMB RULE).

Two-stage pattern:
  Stage 1 (YE SCRIPT): screen — 2022-26 se 6 evenly-spaced 21d windows
    (~126 din), saare 13 leave-one-out configs + fresh baseline on SAME
    windows. Ranking ke liye kaafi, final verdict ke liye nahi.
  Stage 2: sirf top |delta| configs FULL 15x84d window pe verify
    (era_sub159.py staged results + anchors reuse).

Anti-stuck: nohup + -u + staged json + PAR=8.
delta = net_without_bake - baseline (sample windows):
  delta > 0 -> bake recent-era me nuksaan; delta < 0 -> carrier.
"""
import os, re, sys, csv, json, time, subprocess
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV10 = os.environ.get("ERA_CSV", "/tmp/spy_10y_5m.csv")
STAGE = "/tmp/era159_fast_results.json"
PAR = 8
PER = 21
N_WIN = 6

BAKES = {
    "round_near_mult": 2.5, "secret_mult": 2.5, "bullseye_mult": 5.0,
    "crook_up_mult": 2.0, "operator_mult": 2.0, "gamma_expiry_mult": 2.0,
    "delta_fade_mult": 2.0, "va_breakout_mult": 2.0, "crowd_rush_mult": 2.0,
    "gap_dn_mult": 2.0, "doji_mult": 2.0, "no_csd_mult": 2.0,
    "tight_cross_mult": 1.5,
}

hdr, days = None, {}
with open(CSV10) as f:
    r = csv.reader(f)
    hdr = next(r)
    for row in r:
        ts = datetime.fromisoformat(row[0]).date().isoformat()
        if ts >= "2022-01-01":
            days.setdefault(ts, []).append(row)
dl = sorted(days)
total = len(dl)
starts = [int(i * total / N_WIN) for i in range(N_WIN)]
chunks = [dl[s:s + PER] for s in starts]
chunks = [c for c in chunks if c]
print(f"SCREEN windows: {len(chunks)} x {PER}d, days {chunks[0][0]}..{chunks[-1][-1]} "
      f"({sum(len(c) for c in chunks)}/{total} din)", flush=True)

# breadth slices in windows se pehle ek baar margin ke saath (full parse x1)
import json as _json
from datetime import timedelta, timezone
def naive(ts):
    return ts.astimezone(timezone.utc).replace(tzinfo=None) if ts.tzinfo else ts
full_bj = _json.load(open("/tmp/breadth_10y.json"))
MARGIN = timedelta(days=5)
slice_files = []
t0 = time.time()
for i, ch in enumerate(chunks):
    sf = f"/tmp/era159f_bj_{i:02d}.json"
    slice_files.append(sf)
    if not os.path.exists(sf):
        lo = naive(datetime.fromisoformat(ch[0] + "T00:00:00")) - MARGIN
        hi = naive(datetime.fromisoformat(ch[-1] + "T23:59:59"))
        sl = {s: {t: v for t, v in cl.items() if lo <= naive(datetime.fromisoformat(t)) <= hi}
              for s, cl in full_bj.items()}
        _json.dump(sl, open(sf, "w"))
print(f"slices ready ({time.time()-t0:.1f}s)", flush=True)

def run_one(wi, risk_over, tag):
    path = f"/tmp/era159f_{wi:02d}.csv"
    if not os.path.exists(path):
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(hdr)
            for d in chunks[wi]:
                w.writerows(days[d])
    env = dict(os.environ, HARNESS_SPY_CSV=path, HARNESS_BREADTH_JSON=slice_files[wi],
               ERA_RISK_OVER=json.dumps(risk_over))
    code = ("import sys,os,json;sys.path.insert(0,%r);sys.path.insert(0,os.path.join(%r,'harness'));"
            "from official_stack import run_official;"
            "run_official('era159f', json.loads(os.environ.get('ERA_RISK_OVER','{}')))" % (REPO, REPO))
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=REPO)
    m = re.search(r"era159f: (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+)", p.stdout)
    if not m:
        return (wi, None, f"win {wi:02d} [{tag}] PARSE FAIL {p.stdout[-150:]}{p.stderr[-150:]}")
    tr, net, wr, dd = m.groups()
    return (wi, dict(trades=int(tr), net=float(net), wr=float(wr), dd=float(dd)), None)

def stage_load():
    return json.load(open(STAGE)) if os.path.exists(STAGE) else {}

def run_config(tag, risk_over):
    prev = stage_load().get(tag)
    if prev and prev.get("chunks_done") == prev.get("chunks_total") and not prev.get("errors"):
        print(f"[{tag}] SKIP ({prev['trades']}t net {prev['net']:+.2f})", flush=True)
        return prev
    t0 = time.time()
    res, errs = {}, []
    with ThreadPoolExecutor(max_workers=PAR) as ex:
        futs = [ex.submit(run_one, i, risk_over, tag) for i in range(len(chunks))]
        for f in futs:
            wi, rr, e = f.result()
            if rr:
                res[wi] = rr
            elif e:
                errs.append(e)
    tot_t = sum(v["trades"] for v in res.values())
    tot_n = sum(v["net"] for v in res.values())
    out = dict(tag=tag, risk_over=risk_over, windows=len(res), trades=tot_t,
               net=round(tot_n, 2), per_window={str(k): v for k, v in sorted(res.items())},
               errors=errs[:2], seconds=round(time.time() - t0, 1))
    st = stage_load()
    st[tag] = out
    json.dump(st, open(STAGE, "w"), indent=1)
    print(f"[{tag}] {len(res)}/{len(chunks)} win {tot_t}t net {tot_n:+.2f} "
          f"({out['seconds']}s){' ERR:' + str(len(errs)) if errs else ''}", flush=True)
    return out

if __name__ == "__main__":
    base = run_config("BASELINE", {})
    for bake in BAKES:
        run_config(f"minus_{bake}", {bake: 1.0})
    b = stage_load().get("BASELINE", {})
    print("\n=== SCREEN RANKING (delta = minus - baseline; negative = CARRIER) ===", flush=True)
    rows = []
    for bake in BAKES:
        o = stage_load().get(f"minus_{bake}")
        if o and b:
            rows.append((o["net"] - b["net"], bake, o["trades"]))
    for d, bake, tr in sorted(rows):
        print(f"{d:+10.2f}  minus_{bake:18s} ({tr}t)", flush=True)
    print("ERA159F DONE", flush=True)
