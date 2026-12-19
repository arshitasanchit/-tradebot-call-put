"""exp206 — PDF APPLY P6 (PDF pages 251-300 = Bookey-summary tail + minervini_champion + oneil CANSLIM + pivot_boss start).

Testable learnings on engine entry-moment (EMA9 pullback-cross, +12-bar fwd bps, causal):
  A. Pivot Boss wick-reversal rule: entry-bar close position in range — top-35% (bullish wick close)
     vs bottom-35% vs middle
  B. Pivot Boss outside reversal: entry bar engulfs previous bar's full range (outside bar) vs not
Closed (documented, no test): Minervini VCP/stage-2/25-100%-prior-move (single-stock daily — exp202
NA-on-index family), 1.25-2.5% risk/10% max stop/position limits (sizing exp109 + dd exp169),
breakeven/trailing rule (exit geometry exp172/173 already-optimal), CANSLIM fundamentals/fund-ownership
(NA intraday index), follow-through-day (dot-map multi-day trend reject), value-area/POC/VAH entries
(VWAP already in engine entries + band-position z-score dead exp203), double-distribution day types
(session-end classification = lookahead-prone, tod/session baked).
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp206_nature.json")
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

BUCKETS = ["close_top35", "close_mid", "close_bot35",
           "outside_bar", "normal_bar"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20:
        continue
    ema9 = rows[idxs[0]][1]
    for j, i in enumerate(idxs):
        px = rows[i][4]
        ema_prev = ema9
        ema9 = ema9 + (2.0 / 9.0) * (px - ema9)
        if j < 20:
            continue
        prev_px = rows[i - 1][4]
        if not (prev_px < ema_prev and px > ema9):
            continue
        if i + 12 >= len(rows) or rows[i + 12][0][:10] != d:
            continue
        fwd = (rows[i + 12][4] - px) / px * 10000.0
        n_entries += 1
        era = "old" if d < ERA_SPLIT else "new"
        o, h, l, c = rows[i][1], rows[i][2], rows[i][3], rows[i][4]
        rng = h - l
        pos = (c - l) / rng if rng > 0 else 0.5
        wk = "close_top35" if pos >= 0.65 else "close_bot35" if pos <= 0.35 else "close_mid"
        res[era][wk].append(fwd); both[wk].append(fwd)
        po, pc = rows[i - 1][1], rows[i - 1][4]
        ph = max(rows[i - 1][2], rows[i - 1][1])
        pl = min(rows[i - 1][3], rows[i - 1][1])
        ob = h > ph and l < pl
        bk2 = "outside_bar" if ob else "normal_bar"
        res[era][bk2].append(fwd); both[bk2].append(fwd)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"_comment": "exp206 PDF-P6 nature: Pivot Boss wick-close-position + outside-bar vs engine entry-moment fwd12 bps (causal), era-split 2022",
       "entries_scored": n_entries}
for bk in BUCKETS:
    out[bk] = {"old": pack(res["old"][bk]), "new": pack(res["new"][bk]), "both": pack(both[bk])}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.startswith("_") and k != "entries_scored"}, indent=1))
print(f"entries {n_entries} | done {time.time()-t0:.0f}s -> {OUT}", flush=True)
