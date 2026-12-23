"""exp205 — PDF APPLY P5 (PDF pages 201-250 = kaufman tail + logical_trader/Fisher ACD + market_wizards tail + Howard Marks market_cycle + Bookey-summary Q&A).

Testable learnings on engine entry-moment (EMA9 pullback-cross, +12-bar fwd bps, CAUSAL per exp204 bar-0):
  A. Fisher ACD first-hour extremes (60-min ORB, exp201 ne 30-min test kiya tha): entry vs first-12-bar
     range (above-high / inside / below-low)
  B. Fisher "never trades the opening": first-hour entries vs later entries (tod-gate cross-check)
Closed (documented, no test): kaufman portfolio-composition/genetic-algorithms/mean-variance
(portfolio-level, entry-rule NA), averaging-into-trade (sizing family exp109), Fisher A-up=2x-pivot-range
targets / pivot-range stops (exit geometry already-optimal exp172/173), Howard Marks pendulum/cycles
(psychology — sentiment data NA watchlist, emo-gates baked), market_wizards short-stats (NA),
Bookey-summary Q&A (psychology, no quantifiable trigger).
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp205_nature.json")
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

BUCKETS = ["orb60_above", "orb60_inside", "orb60_below",
           "first_hour", "later_hours"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20:
        continue
    orb_hi = max(rows[i][2] for i in idxs[:12])
    orb_lo = min(rows[i][3] for i in idxs[:12])
    fh_end = idxs[12] if len(idxs) > 12 else idxs[-1]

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
        if px > orb_hi:
            ak = "orb60_above"
        elif px < orb_lo:
            ak = "orb60_below"
        else:
            ak = "orb60_inside"
        res[era][ak].append(fwd); both[ak].append(fwd)
        tk = "first_hour" if i <= fh_end else "later_hours"
        res[era][tk].append(fwd); both[tk].append(fwd)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"_comment": "exp205 PDF-P5 nature: Fisher ACD first-hour extremes + opening avoidance vs engine entry-moment fwd12 bps (causal), era-split 2022",
       "entries_scored": n_entries}
for bk in BUCKETS:
    out[bk] = {"old": pack(res["old"][bk]), "new": pack(res["new"][bk]), "both": pack(both[bk])}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.startswith("_") and k != "entries_scored"}, indent=1))
print(f"entries {n_entries} | done {time.time()-t0:.0f}s -> {OUT}", flush=True)
