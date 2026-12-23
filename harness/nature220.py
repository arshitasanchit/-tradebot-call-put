"""exp220: CNN Fear&Greed probe — last data-NA gap (exp187 sentiment button).
Data: harness/data/cnn_fng_daily.json (2021-01-04 -> 2026-12-03, 1487 vals).
Pre-registered rule (exp211/214/218): bridge iff active dono-era same-sign, |mean| >= 1.0bps BOTH eras, n >= 30 per era.
Causal: prev-day FNG (bar-0). Terciles (trailing-252d) + extremes (fear<25, greed>75) + spike (|delta| >= 10).
"""
import json, os, statistics

CSV = "/tmp/spy_10y_full_5m.csv"
FNG = os.path.join(os.path.dirname(__file__), "data", "cnn_fng_daily.json")
OUT = os.path.join(os.path.dirname(__file__), "data", "exp220_nature.json")
ERA = "2022-01-01"
MIN_N = 30

fng = json.load(open(FNG))
days = sorted(fng)
print("fng days", len(days), days[0], "->", days[-1])

f_by_day = {d: fng[d] for d in days}

# trailing-252d tercile thresholds
pct = {}
for i, d in enumerate(days):
    if i >= 252:
        win = [fng[days[m]] for m in range(i - 252, i)]
        win.sort()
        pct[d] = (win[len(win) // 3], win[2 * len(win) // 3])

# 5m bars
rows = []
with open(CSV) as f:
    f.readline()
    for line in f:
        p = line.strip().split(",")
        if len(p) >= 5:
            rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4])))

day_keys, day_bars = [], {}
for r in rows:
    d = r[0][:10]
    if d not in day_bars:
        day_keys.append(d)
        day_bars[d] = []
    day_bars[d].append(r)

ema = {}
prev = {}
for r in rows:
    d, px = r[0][:10], r[4]
    e = prev.get(d)
    e = px if e is None else (2 / 10) * px + (1 - 2 / 10) * e
    prev[d] = e
    ema[r[0]] = e

by_ts = {r[0]: r for r in rows}
keys = list(by_ts)
entries = []
prev_px = prev_e = None
for i, ts in enumerate(keys):
    r = by_ts[ts]
    px = r[4]
    e = ema[ts]
    if prev_px is not None and prev_e is not None and prev_px < prev_e and px > e and i >= 20:
        if i + 12 < len(keys):
            entries.append((ts, (by_ts[keys[i + 12]][4] - px) / px * 10000))
    prev_px, prev_e = px, e
print("entries", len(entries))

res = {}
day_idx = {d: i for i, d in enumerate(days)}
NAMES = ["fng_lo", "fng_mid", "fng_hi", "fng_fear", "fng_greed", "fng_spike"]
acc = {n: {"pre": [], "post": []} for n in NAMES}
for ts, fwd in entries:
    d = ts[:10]
    i = day_idx.get(d)
    if i is None or i == 0:
        continue
    v = fng[days[i - 1]]
    era = "pre" if d < ERA else "post"
    pv = pct.get(d)
    if pv is not None:
        lo, hi = pv
        if v <= lo:
            acc["fng_lo"][era].append(fwd)
        elif v >= hi:
            acc["fng_hi"][era].append(fwd)
        else:
            acc["fng_mid"][era].append(fwd)
    if v < 25:
        acc["fng_fear"][era].append(fwd)
    if v > 75:
        acc["fng_greed"][era].append(fwd)
    dv = v - fng[days[i - 2]] if i >= 2 else None
    if dv is not None and abs(dv) >= 10:
        acc["fng_spike"][era].append(fwd)

for k in NAMES:
    for era in ("pre", "post"):
        a = acc[k][era]
        res[k] = res.get(k, []) + [[era, round(statistics.mean(a), 2) if len(a) >= MIN_N else None, len(a)]]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, "w"), indent=1)
print("saved", OUT)
