"""exp159 — 2022+ ERA SUB-AUDIT: stack-minus-one leave-one-out (FAST).

Sawal: 32-bake stack recent-era (2022-26) me profit kaise kamata hai —
kaunse bakes carriers hai? Method: har boost-bake (risk mult > 1.0) ko
ek-ek karke neutral (1.0) karke 2022-26 ke 84d chunks chalao.
delta = net_without_bake - baseline_2022_26
  delta > 0  -> bake recent-era me NUKSAAN karta hai
  delta < 0  -> bake recent-era profit CARRY karta hai (carrier)
Chunk-sum approximation (cascade nahi) — audit tool, continuous nahi.

FAST (user order: 10y wala chunks concept yahan bhi):
- per-chunk BREADTH SLICE (116MB parse har subprocess me ~1.4s lagta tha;
  ab sirf chunk-window slice, ~0.05s) — fracs_for bisect-right hai, isliye
  chunk_start - 5d margin ke saath slice SAFE hai
- PAR=8 workers, resume-safe staged results (/tmp/era159_results.json)
"""
import os, re, sys, csv, json, time, subprocess
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV10 = os.environ.get("ERA_CSV", "/tmp/spy_10y_5m.csv")
BJ = os.environ.get("ERA_BJ", "/tmp/breadth_10y.json")
START = "2022-01-01"
PER = 84
PAR = 8
STAGE = "/tmp/era159_results.json"

# 13 boost-bakes (official_stack.RX me mult > 1.0)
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
        if ts >= START:
            days.setdefault(ts, []).append(row)
dl = sorted(days)
chunks = [dl[i * PER:(i + 1) * PER] for i in range((len(dl) + PER - 1) // PER)]
chunks = [c for c in chunks if c]
print(f"2022-26: {len(dl)} trading days -> {len(chunks)} chunks x ~{PER}d", flush=True)

def naive(ts):
    if ts.tzinfo is None:
        return ts
    return ts.astimezone(timezone.utc).replace(tzinfo=None)

# ---- per-chunk breadth slices (ek baar full parse, phir slices likho) ----
t0 = time.time()
full_bj = json.load(open(BJ))
MARGIN = timedelta(days=5)
slice_files = []
for i, ch in enumerate(chunks):
    sfile = f"/tmp/era159_bj_{i:02d}.json"
    slice_files.append(sfile)
    if os.path.exists(sfile):
        continue
    lo = naive(datetime.fromisoformat(ch[0] + "T00:00:00")) - MARGIN
    hi = naive(datetime.fromisoformat(ch[-1] + "T23:59:59"))
    sl = {}
    for s, closes in full_bj.items():
        sl[s] = {t: v for t, v in closes.items()
                 if lo <= naive(datetime.fromisoformat(t)) <= hi}
    json.dump(sl, open(sfile, "w"))
print(f"breadth slices ready ({time.time()-t0:.1f}s)", flush=True)

def run_one(chunk_i, risk_over, tag):
    path = f"/tmp/era159_{chunk_i:02d}.csv"
    if not os.path.exists(path):
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(hdr)
            for d in chunks[chunk_i]:
                w.writerows(days[d])
    env = dict(os.environ, HARNESS_SPY_CSV=path, HARNESS_BREADTH_JSON=slice_files[chunk_i],
               ERA_RISK_OVER=json.dumps(risk_over))
    code = ("import sys,os,json;sys.path.insert(0,%r);sys.path.insert(0,os.path.join(%r,'harness'));"
            "from official_stack import run_official;"
            "run_official('era159', json.loads(os.environ.get('ERA_RISK_OVER','{}')))" % (REPO, REPO))
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=REPO)
    m = re.search(r"era159: (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+)", p.stdout)
    if not m:
        return (chunk_i, None, f"chunk {chunk_i:02d} [{tag}] PARSE FAIL {p.stdout[-200:]}{p.stderr[-200:]}")
    tr, net, wr, dd = m.groups()
    return (chunk_i, dict(trades=int(tr), net=float(net), wr=float(wr), dd=float(dd)), None)

def stage_load():
    return json.load(open(STAGE)) if os.path.exists(STAGE) else {}

def run_config(tag, risk_over):
    done = stage_load().get(tag)
    if done and done.get("chunks_done") == done.get("chunks_total") and not done.get("errors"):
        print(f"[{tag}] SKIP (already done: {done['chunks_done']}/{done['chunks_total']} "
              f"{done['trades']}t net {done['net']:+.2f})", flush=True)
        return done
    t0 = time.time()
    res, errs = {}, []
    with ThreadPoolExecutor(max_workers=PAR) as ex:
        futs = [ex.submit(run_one, i, risk_over, tag) for i in range(len(chunks))]
        for f in futs:
            ci, r, e = f.result()
            if r:
                res[ci] = r
            elif e:
                errs.append(e)
    tot_t = sum(v["trades"] for v in res.values())
    tot_n = sum(v["net"] for v in res.values())
    tot_w = sum(round(v["trades"] * v["wr"] / 100) for v in res.values())
    out = dict(tag=tag, risk_over=risk_over, chunks_done=len(res), chunks_total=len(chunks),
               trades=tot_t, net=round(tot_n, 2), wr=round(100 * tot_w / max(tot_t, 1), 1),
               dd_worst=min(v["dd"] for v in res.values()),
               per_chunk={str(k): v for k, v in sorted(res.items())},
               errors=errs[:3], seconds=round(time.time() - t0, 1))
    stage = stage_load()
    stage[tag] = out
    json.dump(stage, open(STAGE, "w"), indent=1)
    print(f"[{tag}] {len(res)}/{len(chunks)} chunks {tot_t}t net {tot_n:+.2f} "
          f"({out['seconds']}s){' ERRORS:' + str(len(errs)) if errs else ''}", flush=True)
    return out

if __name__ == "__main__":
    run_config("BASELINE", {})
    for bake in BAKES:
        run_config(f"minus_{bake}", {bake: 1.0})
    print("ERA159 DONE", flush=True)
