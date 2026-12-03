"""exp201 — PDF APPLY P1 (PDF pages 1-50 = aziz + candle_bible + charts_book/Gujral + darvas start).

Har book-ki-seekh ko engine ke entry-moment (EMA9 pullback-cross, +12-bar fwd bps) pe test:
  1. aziz ORB context: entry vs first-30min range (above-high / inside / below-low)
  2. candle_bible engulfing at entry (bull/bear body-engulf)
  3. candle_bible inside-bar at entry
  4. candle_bible false-breakout at entry (12-bar high/low taken, close back inside)
  5. Gujral MACD-hist tick (EMA12-EMA26 histogram rising/falling at entry)
  6. Gujral RSI bucket (<=30 / >=70 / mid)
  7. darvas intraday box breakout (2-hour session-high/low break at entry)
Closed (no test, documented): Gujral 2%-rule/20%-dd (already-optimal: exp109 sizing, exp169 breaker),
Gujral volume-confirm (vol_ratio baked), candle_bible 1-timeframe (engine design).
Metric: mean fwd bps per bucket, era-split 2022-01-01, MIN_N=30.
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp201_nature.json")
MIN_N = 30

t0 = time.time()
with open(CSV) as f:
    f.readline()
    rows = []
    for line in f:
        p = line.strip().split(",")
        if len(p) >= 6 and p[0][0].isdigit():
            rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
print(f"bars {len(rows)} {rows[0][0][:10]} -> {rows[-1][0][:10]} ({time.time()-t0:.0f}s)", flush=True)

DAYS = {}
for i, r in enumerate(rows):
    DAYS.setdefault(r[0][:10], []).append(i)
day_keys = sorted(DAYS)


def ema_series(idxs, span):
    k = 2.0 / (span + 1.0)
    out = [None] * len(rows)
    e = rows[idxs[0]][1]
    for i in idxs:
        px = rows[i][4]
        e = e + k * (px - e)
        out[i] = e
    return out


BUCKETS = ["orb_above", "orb_inside", "orb_below",
           "engulf_bull", "engulf_bear", "engulf_none",
           "inside_bar", "normal_bar",
           "false_brk", "no_false",
           "macd_rising", "macd_falling",
           "rsi_lo", "rsi_hi", "rsi_mid",
           "box_brk", "no_box_brk"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20:
        continue
    ema9 = ema_series(idxs, 8)
    ema12 = ema_series(idxs, 11)
    ema26 = ema_series(idxs, 25)
    orb_hi = max(rows[i][2] for i in idxs[:6])
    orb_lo = min(rows[i][3] for i in idxs[:6])
    era = "old" if d < ERA_SPLIT else "new"
    for j, i in enumerate(idxs):
        if j < 26 or ema9[i] is None or ema12[i] is None or ema26[i] is None:
            continue
        px = rows[i][4]
        prev_px = rows[i - 1][4]
        prev_ema9 = ema9[i - 1]
        if not (prev_px < prev_ema9 and px > ema9[i]):
            continue
        if i + 12 >= len(rows) or rows[i + 12][0][:10] != d:
            continue
        fwd = (rows[i + 12][4] - px) / px * 10000.0
        n_entries += 1
        o, h, l, c = rows[i][1], rows[i][2], rows[i][3], rows[i][4]
        po, pc = rows[i - 1][1], rows[i - 1][4]

        if px > orb_hi:
            res[era]["orb_above"].append(fwd); both["orb_above"].append(fwd)
        elif px < orb_lo:
            res[era]["orb_below"].append(fwd); both["orb_below"].append(fwd)
        else:
            res[era]["orb_inside"].append(fwd); both["orb_inside"].append(fwd)

        if c > o and pc < po and c > po and o < pc:
            res[era]["engulf_bull"].append(fwd); both["engulf_bull"].append(fwd)
        elif c < o and pc > po and c < po and o > pc:
            res[era]["engulf_bear"].append(fwd); both["engulf_bear"].append(fwd)
        else:
            res[era]["engulf_none"].append(fwd); both["engulf_none"].append(fwd)

        if h <= rows[i - 1][2] and l >= rows[i - 1][3]:
            res[era]["inside_bar"].append(fwd); both["inside_bar"].append(fwd)
        else:
            res[era]["normal_bar"].append(fwd); both["normal_bar"].append(fwd)

        win_hi = max(rows[x][2] for x in range(max(0, i - 12), i))
        win_lo = min(rows[x][3] for x in range(max(0, i - 12), i))
        fb = (h > win_hi and c < win_hi) or (l < win_lo and c > win_lo)
        (res[era]["false_brk"] if fb else res[era]["no_false"]).append(fwd)
        (both["false_brk"] if fb else both["no_false"]).append(fwd)

        hist = ema12[i] - ema26[i]
        phist = ema12[i - 1] - ema26[i - 1]
        (res[era]["macd_rising"] if hist > phist else res[era]["macd_falling"]).append(fwd)
        (both["macd_rising"] if hist > phist else both["macd_falling"]).append(fwd)

        gains, losses = [], []
        for x in range(max(0, i - 13), i):
            ch = rows[x][4] - rows[x - 1][4] if x > 0 else 0.0
            (gains if ch > 0 else losses).append(abs(ch))
        ag = statistics.mean(gains) if gains else 0.0
        al = statistics.mean(losses) if losses else 0.0
        rsi = 100.0 - 100.0 / (1.0 + ag / al) if al > 0 else 100.0
        key = "rsi_lo" if rsi <= 30 else "rsi_hi" if rsi >= 70 else "rsi_mid"
        res[era][key].append(fwd); both[key].append(fwd)

        if k >= 1:
            prev_idxs = DAYS[day_keys[k - 1]]
            box_hi = max(rows[x][2] for x in prev_idxs[-24:])
            box_lo = min(rows[x][3] for x in prev_idxs[-24:])
            bb = h > box_hi or l < box_lo
            (res[era]["box_brk"] if bb else res[era]["no_box_brk"]).append(fwd)
            (both["box_brk"] if bb else both["no_box_brk"]).append(fwd)


def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}


out = {"_comment": "exp201 PDF-P1 nature: aziz/candle_bible/Gujral/darvas learnings vs engine entry-moment fwd12 bps, era-split 2022",
       "entries_scored": n_entries}
for bk in BUCKETS:
    out[bk] = {"old": pack(res["old"][bk]), "new": pack(res["new"][bk]), "both": pack(both[bk])}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.startswith("_")}, indent=1))
print(f"done {time.time()-t0:.0f}s -> {OUT}", flush=True)
