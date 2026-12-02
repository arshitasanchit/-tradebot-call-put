"""exp163 VARIANT TEST — '10 destroyers out, 3 keepers in' stack candidate.

10y leave-one-out (era163) ne dikhaya: 10 boost-bakes 10y me system girate
hain (secret +1107.37 sabse bada), 3 carry karte hain (round_near -179.49,
va_breakout -77.15, crook_up -4.45 neutral). Variant: 10 destroyers neutral
(1.0), 3 keepers unchanged. Teeno windows pe test:
  A) OFFICIAL 60d   (anchor: 26t net +5598.75 / 69.2% / dd -17.19)
  B) FULL 10y       (anchor: 869t net +803.04, pos 59/120; era163 chunks reuse)
  C) ERA 2022-26    (anchor: 424t net +2103.54, 15x84d; era159 breadth slices reuse)
Rule: bake change tabhi agar net badhe AUR dd same/better.
"""
import os, re, sys, csv, json, time, subprocess
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV10 = os.environ.get("ERA_CSV", "/tmp/spy_10y_5m.csv")
PER21, PER84, PAR = 21, 84, 8

RISK10 = {k: 1.0 for k in [
    "secret_mult", "doji_mult", "gap_dn_mult", "crowd_rush_mult",
    "tight_cross_mult", "operator_mult", "gamma_expiry_mult",
    "no_csd_mult", "delta_fade_mult", "bullseye_mult"]}

def run_one(csv_path, bj_path, risk_over, tag):
    env = dict(os.environ, HARNESS_SPY_CSV=csv_path, HARNESS_BREADTH_JSON=bj_path,
               ERA_RISK_OVER=json.dumps(risk_over))
    code = ("import sys,os,json;sys.path.insert(0,%r);sys.path.insert(0,os.path.join(%r,'harness'));"
            "from official_stack import run_official;"
            "run_official('var163', json.loads(os.environ.get('ERA_RISK_OVER','{}')))" % (REPO, REPO))
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=REPO)
    m = re.search(r"var163: (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+)", p.stdout)
    if not m:
        return None, f"[{tag}] PARSE FAIL {p.stdout[-150:]}{p.stderr[-150:]}"
    tr, net, wr, dd = m.groups()
    return dict(trades=int(tr), net=float(net), wr=float(wr), dd=float(dd)), None

def run_set(jobs, tag):
    res, errs = {}, []
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=PAR) as ex:
        futs = {ex.submit(run_one, c, b, RISK10, f"{tag}-{i}"): i for i, c, b in jobs}
        for f in futs:
            rr, e = f.result()
            i = futs[f]
            if rr:
                res[i] = rr
            elif e:
                errs.append(e)
    tot_t = sum(v["trades"] for v in res.values())
    tot_n = sum(v["net"] for v in res.values())
    pos = sum(1 for v in res.values() if v["net"] > 0)
    print(f"[{tag}] {len(res)}/{len(jobs)} jobs {tot_t}t net {tot_n:+.2f} pos {pos}/{len(res)} "
          f"({time.time()-t0:.1f}s){' ERR:' + str(len(errs)) if errs else ''}", flush=True)
    if errs:
        print("  err-sample:", errs[:2], flush=True)
    return tot_t, tot_n, pos, len(res)

# A) OFFICIAL 60d
p = subprocess.run([sys.executable, "-c",
    "import sys,os,json;sys.path.insert(0,%r);sys.path.insert(0,os.path.join(%r,'harness'));"
    "from official_stack import run_official;"
    "run_official('var163', json.loads(%r))" % (REPO, REPO, json.dumps(RISK10))],
    capture_output=True, text=True, cwd=REPO)
m = re.search(r"var163: (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+)", p.stdout)
print("[OFFICIAL-60d]", m.group(0) if m else f"PARSE FAIL {p.stdout[-200:]}{p.stderr[-200:]}", flush=True)

# B) FULL 10y — era163 chunks/slices reuse
hdr, days = None, {}
with open(CSV10) as f:
    r = csv.reader(f)
    hdr = next(r)
    for row in r:
        days.setdefault(datetime.fromisoformat(row[0]).date().isoformat(), []).append(row)
dl = sorted(days)
chunks21 = [dl[i * PER21:(i + 1) * PER21] for i in range((len(dl) + PER21 - 1) // PER21)]
chunks21 = [c for c in chunks21 if c]
jobs = []
for i, ch in enumerate(chunks21):
    cp, bp = f"/tmp/era163_{i:03d}.csv", f"/tmp/era163_bj_{i:03d}.json"
    if not os.path.exists(cp):
        with open(cp, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(hdr)
            for d in ch:
                w.writerows(days[d])
    jobs.append((i, cp, bp))
run_set(jobs, "10Y-var163")

# C) ERA 2022-26 — 15x84d, era159 breadth slices reuse
dl_era = [d for d in dl if d >= "2022-01-01"]
chunks84 = [dl_era[i * PER84:(i + 1) * PER84] for i in range((len(dl_era) + PER84 - 1) // PER84)]
chunks84 = [c for c in chunks84 if c]
jobs = []
for i, ch in enumerate(chunks84):
    cp = f"/tmp/var163e_{i:02d}.csv"
    if not os.path.exists(cp):
        with open(cp, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(hdr)
            for d in ch:
                w.writerows(days[d])
    jobs.append((i, cp, f"/tmp/era159_bj_{i:02d}.json"))
run_set(jobs, "ERA2022-var163")
print("VAR163 DONE", flush=True)
