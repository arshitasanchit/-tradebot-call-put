"""exp163 — FULL 10-YEAR LEAVE-ONE-OUT of ALL baked experiments (boost-bakes).

Sawal (user): exp1 se ab tak jo experiments PASS hue (bakes) — kya wo 10y me
bhi pass hote? Kaun 10y me system ko GIRAATA hai?

Method: 13 boost-bakes (risk mult > 1.0) ek-ek karke neutral (1.0) + BASELINE,
sab FULL 10y pe (120 chunks x 21d, consecutive — exp157 chunking), PAR=8,
resume-safe staged results. delta = minus_bake - baseline:
  delta > 0  -> bake 10y me NUKSAAN (removal candidate)
  delta < 0  -> bake 10y me profit carry karta hai (KEEP)
Screen stage SKIP — user order: SAB configs full 10y pe (screen rank bekaar
jab sabko verify hi karna hai). FAIL-hue experiments system me nahi hain
(zero bakes), unka 10y test system ko affect nahi karta.

Anti-stuck: nohup + python3 -u + staged json + PAR=8 + per-chunk slices
(breadth 116MB -> ~4MB/chunk, 5d margin; fracs_for bisect-right safe).
"""
import os, re, sys, csv, json, time, subprocess
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV10 = os.environ.get("ERA_CSV", "/tmp/spy_10y_5m.csv")
BJ = os.environ.get("ERA_BJ", "/tmp/breadth_10y.json")
PER = 21
PAR = 8
STAGE = "/tmp/era163_full_results.json"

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
        days.setdefault(ts, []).append(row)
dl = sorted(days)
chunks = [dl[i * PER:(i + 1) * PER] for i in range((len(dl) + PER - 1) // PER)]
chunks = [c for c in chunks if c]
print(f"10y: {len(dl)} trading days -> {len(chunks)} chunks x ~{PER}d "
      f"({chunks[0][0]} .. {chunks[-1][-1]})", flush=True)

def naive(ts):
    if ts.tzinfo is None:
        return ts
    return ts.astimezone(timezone.utc).replace(tzinfo=None)

t0 = time.time()
full_bj = json.load(open(BJ))
MARGIN = timedelta(days=5)
slice_files = []
for i, ch in enumerate(chunks):
    sf = f"/tmp/era163_bj_{i:03d}.json"
    slice_files.append(sf)
    if not os.path.exists(sf):
        lo = naive(datetime.fromisoformat(ch[0] + "T00:00:00")) - MARGIN
        hi = naive(datetime.fromisoformat(ch[-1] + "T23:59:59"))
        sl = {s: {t: v for t, v in cl.items() if lo <= naive(datetime.fromisoformat(t)) <= hi}
              for s, cl in full_bj.items()}
        json.dump(sl, open(sf, "w"))
del full_bj
print(f"slices ready {len(slice_files)} ({time.time()-t0:.1f}s)", flush=True)

csv_paths = []
for i, ch in enumerate(chunks):
    path = f"/tmp/era163_{i:03d}.csv"
    csv_paths.append(path)
    if not os.path.exists(path):
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(hdr)
            for d in ch:
                w.writerows(days[d])
print("csv chunk files ready", flush=True)

def run_one(ci, risk_over, tag):
    env = dict(os.environ, HARNESS_SPY_CSV=csv_paths[ci],
               HARNESS_BREADTH_JSON=slice_files[ci],
               ERA_RISK_OVER=json.dumps(risk_over))
    code = ("import sys,os,json;sys.path.insert(0,%r);sys.path.insert(0,os.path.join(%r,'harness'));"
            "from official_stack import run_official;"
            "run_official('era163', json.loads(os.environ.get('ERA_RISK_OVER','{}')))" % (REPO, REPO))
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=REPO)
    m = re.search(r"era163: (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+)", p.stdout)
    if not m:
        return (ci, None, f"chunk {ci:03d} [{tag}] PARSE FAIL {p.stdout[-150:]}{p.stderr[-150:]}")
    tr, net, wr, dd = m.groups()
    return (ci, dict(trades=int(tr), net=float(net), wr=float(wr), dd=float(dd)), None)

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
            ci, rr, e = f.result()
            if rr:
                res[ci] = rr
            elif e:
                errs.append(e)
    tot_t = sum(v["trades"] for v in res.values())
    tot_n = sum(v["net"] for v in res.values())
    pos = sum(1 for v in res.values() if v["net"] > 0)
    worst_dd = min(v["dd"] for v in res.values())
    out = dict(tag=tag, risk_over=risk_over, chunks_done=len(res), chunks_total=len(chunks),
               trades=tot_t, net=round(tot_n, 2), pos_chunks=pos,
               worst_chunk_dd=worst_dd,
               per_chunk={str(k): v for k, v in sorted(res.items())},
               errors=errs[:2], seconds=round(time.time() - t0, 1))
    st = stage_load()
    st[tag] = out
    json.dump(st, open(STAGE, "w"), indent=1)
    print(f"[{tag}] {len(res)}/{len(chunks)} chunks {tot_t}t net {tot_n:+.2f} "
          f"pos {pos}/{len(res)} worstDD {worst_dd:.1f} ({out['seconds']}s)"
          f"{' ERR:' + str(len(errs)) if errs else ''}", flush=True)
    return out

if __name__ == "__main__":
    run_config("BASELINE", {})
    for bake in BAKES:
        run_config(f"minus_{bake}", {bake: 1.0})
    st = stage_load()
    b = st.get("BASELINE", {})
    print("\n=== 10Y RANKING (delta = minus - baseline; POSITIVE = bake nuksaan) ===", flush=True)
    rows = []
    for bake in BAKES:
        o = st.get(f"minus_{bake}")
        if o and b:
            rows.append((o["net"] - b["net"], bake, o["trades"], o["pos_chunks"]))
    for d, bake, tr, pc in sorted(rows, reverse=True):
        print(f"{d:+10.2f}  minus_{bake:20s} ({tr}t, pos {pc}/{b.get('chunks_total')})", flush=True)
    print(f"BASELINE: {b.get('trades')}t net {b.get('net'):+.2f} "
          f"pos {b.get('pos_chunks')}/{b.get('chunks_total')}", flush=True)
    print("ERA163 DONE", flush=True)
