import csv, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
CSV10, BJ10 = "/tmp/spy_10y_5m.csv", "/tmp/breadth_10y.json"
LEV = os.path.join(REPO, "harness", "data", "strad1_lev_scale.json")
STAGE = "/tmp/A10Y_358B"
RXRE = re.compile(r"([\w]+): (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+) boosted (\d+)")
os.makedirs(STAGE, exist_ok=True)
header, days = None, {}
with open(CSV10) as f:
    r = csv.reader(f); header = next(r)
    for row in r: days.setdefault(row[0][:10], []).append(row)
dl = sorted(days); per = (len(dl)+59)//60
chunks = []
for i in range(60):
    cd = dl[i*per:(i+1)*per]
    if not cd: continue
    path = f"{STAGE}/chunk_{i:03d}.csv"
    if not os.path.exists(path):
        with open(path, "w", newline="") as f:
            w = csv.writer(f); w.writerow(header)
            for d in cd: w.writerows(days[d])
    chunks.append((i, path))
def run_one(job):
    i, cf = job
    out = f"{STAGE}/BASELINE__{i:03d}.json"
    if os.path.exists(out): return json.load(open(out))
    env = dict(os.environ, HARNESS_SPY_CSV=cf, HARNESS_BREADTH_JSON=BJ10,
               HARNESS_LEV_SCALE_JSON=LEV, VLABEL="BASELINE")
    p = subprocess.run([sys.executable, os.path.join(REPO, "harness", "variant_run.py")],
                       capture_output=True, text=True, env=env, cwd=REPO, timeout=900)
    m = RXRE.search(p.stdout)
    if not m: return {"error": p.stdout[-150:]}
    tr, net, wr, dd, boost = m.groups()[-5:]
    r = {"trades": int(tr), "net": float(net), "wr": float(wr), "dd": float(dd)}
    json.dump(r, open(out, "w")); return r
with ThreadPoolExecutor(max_workers=6) as ex:
    rows = [r for r in ex.map(run_one, chunks) if "error" not in r]
print(f"chunks ok: {len(rows)}/60")
print(f"COMBINED honest 10y: {sum(r['trades'] for r in rows)}t net {sum(r['net'] for r in rows):+.2f} worstDD {min(r['dd'] for r in rows):.2f}")
print("(old baseline pre-358: 730t +13308.84 / -3304.36)")
