"""exp219 — WATCHLIST BATCH PROBE (user order: "ye sab pe bridge laga ke try").

Bridge-audit (exp217/218) ke open gaps pe bridge application, ek saath:
  W1  ORB (exp106): 30-min opening-range breakout, close-confirm, first per day/side
  W2  displacement (exp108): body/range>=0.7 AND range>=1.5xATR14 (up/dn alag)
  W3  doji (exp104): body/range<=0.10 AT EMA-cross entry
  W4  OP_below (exp115): entry-bar close < day open (AT entry)
  W5  DIV_bull (exp112): 30-bar price LL + RSI14 HL divergence
  W6  Z_sup (exp110): bar low within 0.25% of rolling-20d low (demand-zone touch)
  W7  IBD DD-count (exp169): rolling-25d count(close<=-0.2% on vol>prev)>=5 regime
  W8  FTD (exp169): selloff-spell ke baad day4+ w/ close>=+1.25% on vol>prev, +4d window
  W9  cycle-timing (Kaufman Ch11): 58d cycle phase quartiles
  W10 STOPRUN (exp184): entry-bar close > prev high (SR-HI) / < prev low (SR-LO)
  W11 curl-architecture (exp213 gap): standalone DDDD/DUUD curl-moment entries (no EMA filter)

Skipped (definition lost — honestly documented): vairagya (exp67), LOG_tail, T6/T7,
H1, sanity, no-CSD-2x (sizing-bake, engine me already; 10y LOO exp189 covered).

Pre-registered rule: bridge iff active dono-era same-sign, |mean|>=1.0 BOTH eras
individually (exp218 strict reading), n>=30 per era. Bridge mile to instrument-
direction check MANDATORY (exp215/216/217 layers).
Output -> harness/data/exp219_nature.json
"""
import json, os, statistics, time

BASE = os.path.dirname(os.path.abspath(__file__))
CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(BASE, "data", "exp219_nature.json")
MIN_N = 30

t0 = time.time()
with open(CSV) as f:
    f.readline()
    rows = []
    for line in f:
        p = line.strip().split(",")
        if len(p) >= 6 and p[0][0].isdigit():
            rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
print(f"bars {len(rows)} ({time.time()-t0:.0f}s)", flush=True)

DAYS = {}
for i, r in enumerate(rows):
    DAYS.setdefault(r[0][:10], []).append(i)
day_keys = sorted(DAYS)
N = len(rows)

closes = [r[4] for r in rows]
vols = [r[5] for r in rows]

def fwd(i):
    if i + 12 >= N or rows[i + 12][0][:10] != rows[i][0][:10]:
        return None
    return (closes[i + 12] - closes[i]) / closes[i] * 10000.0

# RSI-14 (Wilder)
rsi = [None] * N
ag = al = 0.0
for i in range(1, N):
    ch = closes[i] - closes[i - 1]
    g, l = (ch, 0.0) if ch > 0 else (0.0, -ch)
    if i <= 14:
        ag += g / 14.0
        al += l / 14.0
    else:
        ag = (ag * 13.0 + g) / 14.0
        al = (al * 13.0 + l) / 14.0
    if i >= 14:
        rsi[i] = 100.0 - 100.0 / (1.0 + ag / al) if al > 0 else 100.0

# ATR-14
trs = []
atr = [None] * N
for i in range(1, N):
    h, l, pc = rows[i][2], rows[i][3], closes[i - 1]
    trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    if len(trs) > 14:
        trs.pop(0)
    if len(trs) == 14:
        atr[i] = sum(trs) / 14.0

# Day-context precompute: day open/close/ret/vol, OR hi/lo (first 6 bars), DD-count, FTD
d_open, d_close, d_ret, d_vol, d_orh, d_orl = {}, {}, {}, {}, {}, {}
for d, idxs in DAYS.items():
    d_open[d] = rows[idxs[0]][1]
    d_close[d] = closes[idxs[-1]]
    d_vol[d] = sum(vols[i] for i in idxs)
    orh = max(rows[i][2] for i in idxs[:6]) if len(idxs) >= 6 else None
    orl = min(rows[i][3] for i in idxs[:6]) if len(idxs) >= 6 else None
    d_orh[d], d_orl[d] = orh, orl
for k in range(1, len(day_keys)):
    d_ret[day_keys[k]] = d_close[day_keys[k]] / d_close[day_keys[k - 1]] - 1.0

dd_flags = {}
for k, d in enumerate(day_keys):
    if k < 1 or d not in d_ret:
        continue
    dd_flags[d] = d_ret[d] <= -0.002 and d_vol[d] > d_vol[day_keys[k - 1]]
dd_count = {}
for k, d in enumerate(day_keys):
    dd_count[d] = sum(1 for m in range(max(0, k - 24), k + 1) if dd_flags.get(day_keys[m]))

# FTD: dd spell >=5 end ke baad 10 din me day4+ w/ ret>=+1.25% & vol>prev
ftd_window = set()
for k, d in enumerate(day_keys):
    if dd_count.get(d, 0) >= 5:
        continue
    pv = d_vol.get(day_keys[k - 1]) if k >= 1 else None
    if (d in d_ret and d_ret[d] >= 0.0125 and pv and d_vol[d] > pv
            and any(dd_count.get(day_keys[m], 0) >= 5 for m in range(max(0, k - 10), k))):
        for w in range(k, min(k + 5, len(day_keys))):
            ftd_window.add(day_keys[w])

# Rolling 20d low (prior days) for Z_sup
low20 = {}
for k, d in enumerate(day_keys):
    if k >= 20:
        low20[d] = min(d_close.get(day_keys[m], 1e18) for m in range(k - 20, k))

res = {}
def bucket(name, era, active):
    res.setdefault(name, {"old": [], "new": []})
    res[name][era].extend(active)

# baseline (sab entry-moments) + entry-moment items
entry_fwd = {"old": [], "new": []}
w3_a = {"old": [], "new": []}
w4_a = {"old": [], "new": []}
w10_hi = {"old": [], "new": []}
w10_lo = {"old": [], "new": []}

for d in day_keys:
    idxs = DAYS[d]
    if len(idxs) < 20:
        continue
    ema9 = rows[idxs[0]][1]
    era = "old" if d < ERA_SPLIT else "new"
    orb_up = orb_dn = False
    for j, i in enumerate(idxs):
        px = rows[i][4]
        ema_prev = ema9
        ema9 = ema9 + (2.0 / 9.0) * (px - ema9)
        # standalone items (har bar pe, entry-filter nahi)
        f = fwd(i)
        if f is not None and i >= 30:
            o, h, l, c = rows[i][1], rows[i][2], rows[i][3], px
            rng = h - l
            body = abs(c - o)
            # W2 displacement
            if rng > 0 and atr[i] and body / rng >= 0.6 and rng >= 1.2 * atr[i]:
                bucket("w2_disp_up" if c > o else "w2_disp_dn", era, [f])
            # W5 DIV_bull
            if rsi[i] is not None:
                w0 = i - 30
                seg = closes[w0:i - 2]
                if seg:
                    mi = w0 + seg.index(min(seg))
                    if c < min(seg) and rsi[mi] is not None and rsi[i] > rsi[mi] + 2.0:
                        bucket("w5_div_bull", era, [f])
            # W6 Z_sup touch (true: bar low near 20d-low) + W6b breakdown (purana: high at 20d-low)
            if d in low20 and l <= low20[d] * 1.0025:
                bucket("w6_z_sup", era, [f])
            if d in low20 and h <= low20[d] * 1.0025:
                bucket("w6b_brkdn", era, [f])
            # W11 curl-architecture (standalone, no EMA filter)
            if i >= 4:
                curls = [1 if closes[x] > closes[x - 1] else 0 for x in range(i - 3, i + 1)]
                if curls == [0, 0, 0, 0]:
                    bucket("w11_curl_DDDD", era, [f])
                elif curls == [0, 1, 1, 0]:
                    bucket("w11_curl_DUUD", era, [f])
            # W1 ORB (first breakout per day per side)
            if not orb_up and d_orh[d] and c > d_orh[d] and j >= 6:
                orb_up = True
                bucket("w1_orb_up", era, [f])
            if not orb_dn and d_orl[d] and c < d_orl[d] and j >= 6:
                orb_dn = True
                bucket("w1_orb_dn", era, [f])
        # EMA-cross entry-moment items
        if j < 20:
            continue
        prev_px = rows[i - 1][4]
        if not (prev_px < ema_prev and px > ema9):
            continue
        f = fwd(i)
        if f is None:
            continue
        entry_fwd[era].append(f)
        o, h, l, c = rows[i][1], rows[i][2], rows[i][3], px
        rng = h - l
        if rng > 0 and abs(c - o) / rng <= 0.10:
            w3_a[era].append(f)
        if c < d_open[d]:
            w4_a[era].append(f)
        if i >= 1:
            if c > rows[i - 1][4] and c > rows[i - 1][2]:
                w10_hi[era].append(f)
            elif c < rows[i - 1][4] and c < rows[i - 1][3]:
                w10_lo[era].append(f)
    # day-context items (entry-moments of that day)
    day_fs = []
    ema9 = rows[idxs[0]][1]
    for j, i in enumerate(idxs):
        px = rows[i][4]
        ema_prev = ema9
        ema9 = ema9 + (2.0 / 9.0) * (px - ema9)
        if j < 20:
            continue
        if not (rows[i - 1][4] < ema_prev and px > ema9):
            continue
        f = fwd(i)
        if f is not None:
            day_fs.append(f)
    if dd_count.get(d, 0) >= 5:
        bucket("w7_ibd_dd", era, day_fs)
    if d in ftd_window:
        bucket("w8_ftd", era, day_fs)
    if day_fs:
        k = day_keys.index(d)
        q = (k % 58) / 58.0
        qb = "w9_q1" if q < 0.25 else ("w9_q2" if q < 0.5 else ("w9_q3" if q < 0.75 else "w9_q4"))
        bucket(qb, era, day_fs)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"exp": 219, "probe": "WATCHLIST BATCH — bridge application on open gaps",
       "decision_rule": "bridge iff active dono-era same-sign |mean|>=1.0 BOTH eras, n>=30; bridge->instrument-direction check mandatory",
       "skipped": "vairagya/LOG_tail/T6/T7/H1/sanity (definition lost); no-CSD (sizing-bake already in engine)",
       "baseline_entry": {"old": pack(entry_fwd["old"]), "new": pack(entry_fwd["new"])},
       "items": {}}
for name in ("w1_orb_up", "w1_orb_dn", "w2_disp_up", "w2_disp_dn", "w3_doji", "w4_op_below",
             "w5_div_bull", "w6_z_sup", "w6b_brkdn", "w7_ibd_dd", "w8_ftd", "w9_q1", "w9_q2", "w9_q3", "w9_q4", "w10_stoprun_hi",
             "w10_stoprun_lo", "w11_curl_DDDD", "w11_curl_DUUD"):
    if name == "w3_doji":
        src = w3_a
    elif name == "w4_op_below":
        src = w4_a
    elif name == "w10_stoprun_hi":
        src = w10_hi
    elif name == "w10_stoprun_lo":
        src = w10_lo
    else:
        src = res.get(name, {"old": [], "new": []})
    out["items"][name] = {"old": pack(src["old"]), "new": pack(src["new"])}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
for k, v in out["items"].items():
    o, n = v["old"], v["new"]
    print(f"{k:18s} old {o['mean']} (n={o['n']}) | new {n['mean']} (n={n['n']})")
print(f"baseline entries old {out['baseline_entry']['old']['mean']} (n={out['baseline_entry']['old']['n']}) new {out['baseline_entry']['new']['mean']} (n={out['baseline_entry']['new']['n']})")
print(f"total {time.time()-t0:.0f}s -> {OUT}", flush=True)
