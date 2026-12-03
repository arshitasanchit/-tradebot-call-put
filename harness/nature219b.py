"""exp219b: brkdn threshold-sensitivity probe (selection-bias bar).
w6b_brkdn edge at thresholds 1.001 / 1.0025 (in-sample) / 1.005, window 20d vs 60d.
Rule: edge persist dono-era at other thresholds -> robust; only at 1.0025 -> knife-edge.
"""
import json, math, os, statistics

CSV = "/tmp/spy_10y_full_5m.csv"
OUT = os.path.join(os.path.dirname(__file__), "data", "exp219b_sensitivity.json")
ERA = "2022-01-01"
MIN_N = 30

rows = []
with open(CSV) as f:
    f.readline()
    for line in f:
        p = line.strip().split(",")
        if len(p) >= 5:
            rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4])))

print("bars", len(rows))

day_keys = []
day_bars = {}
for r in rows:
    d = r[0][:10]
    if d not in day_bars:
        day_keys.append(d)
        day_bars[d] = []
    day_bars[d].append(r)

d_close = {}
for d in day_keys:
    d_close[d] = day_bars[d][-1][4]

low20, low60 = {}, {}
for k, d in enumerate(day_keys):
    if k >= 20:
        low20[d] = min(d_close[day_keys[m]] for m in range(k - 20, k))
    if k >= 60:
        low60[d] = min(d_close[day_keys[m]] for m in range(k - 60, k))

# EMA9 per day on 5m close
ema = {}
prev = {}
for r in rows:
    d, px = r[0][:10], r[4]
    e = prev.get(d)
    e = px if e is None else (2 / 10) * px + (1 - 2 / 10) * e
    prev[d] = e
    ema[r[0]] = e

# entry condition: j>=20, prev_px < prev_ema AND px > ema9
by_ts = {r[0]: r for r in rows}
keys = list(by_ts)
entry_idx = []
prev_px = None
prev_ema = None
for i, ts in enumerate(keys):
    r = by_ts[ts]
    px = r[4]
    e = ema[ts]
    if prev_px is not None and prev_ema is not None and prev_px < prev_ema and px > e and i >= 20:
        if i + 12 < len(keys):
            fwd = (by_ts[keys[i + 12]][4] - px) / px * 10000
            entry_idx.append((ts, px, fwd))
    prev_px, prev_ema = px, e

print("entries", len(entry_idx))

def bucket(name, thr, lows):
    pre, post, base_pre, base_post = [], [], [], []
    for ts, px, fwd in entry_idx:
        d = ts[:10]
        lo = lows.get(d)
        if lo is None:
            continue
        bar = by_ts[ts]
        h = bar[2]
        hit = h <= lo * thr
        era = "pre" if d < ERA else "post"
        if hit:
            (pre if era == "pre" else post).append(fwd)
        else:
            (base_pre if era == "pre" else base_post).append(fwd)
    def st(a):
        return (round(statistics.mean(a), 2), len(a)) if len(a) >= MIN_N else (None, len(a))
    return name, st(pre), st(post), st(base_pre), st(base_post)

res = {}
for thr in (1.001, 1.0025, 1.005):
    res[f"w6b_t{thr}"] = bucket(f"t{thr}", thr, low20)
res["w6b_60d_t0025"] = bucket("w60", 1.0025, low60)

for k, v in res.items():
    print(k, v)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(res, f, indent=1)
print("saved", OUT)
