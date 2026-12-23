"""exp211 — BRIDGE FEASIBILITY PROBE: PDF-apply fails (exp201-210) ka cause-ka-cause test.

ROOT CAUSE CHAIN (fails ka):
  L1 symptom: sab book-signals era-flip ya sub-threshold (<1bps)
  L2 cause:  signal fwd-return ko predict nahi karta, sirf past-bar describe karta
  L3 cause-of-cause: entry-moment (EMA9 pullback-cross) pe stack already vol/tod/gap structure
     capture karta hai; book-signal uske upar incremental info nahi deta
  L4 CORE (aaj ka test): kya 12 same-sign sub-threshold signals EK COMMON FACTOR hain?
     A: haan -> composite amplify -> >=1bps both-era -> BRIDGE EXISTS (screen next)
     B: nahi (independent noise) -> composite <1bps -> combo lever PERMANENTLY CLOSED with proof
     (P3-audit me 55 dd-explosions ne combos ko last-resort banaya tha — ye probe us lever ko
      evidence-based pass/fail dega, guess pe nahi.)

Pre-registered decision rule: bridge EXISTS iff score>=+2 bucket dono-era mean >= +1.0bps AND
old>0 AND new>0 AND n>=30 (ya mirror negative bucket <= -1.0 dono-era). Warna NO BRIDGE.

12 indicators, sab causal, exact replication from exp201/202/207/208/209:
 POS(+1): false_brk, jan, dow_mon, q2, box_brk
 NEG(-1): rsi_lo, rsi_hi, q4, dow_tue, cam_near_H3, pb_mid, pct_near_lo
"""
import csv, json, os, statistics, time, datetime

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp211_nature.json")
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
day_h = {d: max(rows[i][2] for i in idxs) for d, idxs in DAYS.items()}
day_l = {d: min(rows[i][3] for i in idxs) for d, idxs in DAYS.items()}
day_c = {d: rows[idxs[-1]][4] for d, idxs in DAYS.items()}

BUCKETS = ["score_ge2", "score_mid", "score_le2"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
ind_stats = {k: [0, []] for k in ("false_brk", "jan", "dow_mon", "q2", "box_brk",
                                  "rsi_lo", "rsi_hi", "q4", "dow_tue", "cam_H3", "pb_mid", "pct_lo")}
n_entries = 0
score_hist = {}

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20 or k < 21:
        continue
    dt = datetime.date(int(d[0:4]), int(d[5:7]), int(d[8:10]))
    month = int(d[5:7]); wd = dt.weekday()
    pd_ = day_keys[k - 1]
    prev_idxs = DAYS[pd_]
    box_hi = max(rows[x][2] for x in prev_idxs[-24:])
    box_lo = min(rows[x][3] for x in prev_idxs[-24:])
    pdC, pdH, pdL = day_c[pd_], day_h[pd_], day_l[pd_]
    R = pdH - pdL
    H3 = pdC + R * 1.1 / 4.0

    hi20 = [day_h[day_keys[m]] for m in range(k - 20, k)]
    hi_ref = max(hi20)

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

        win_hi = max(rows[x][2] for x in range(max(0, i - 12), i))
        win_lo = min(rows[x][3] for x in range(max(0, i - 12), i))
        false_brk = (h > win_hi and c < win_hi) or (l < win_lo and c > win_lo)

        gains, losses = [], []
        for x in range(max(0, i - 13), i):
            ch = rows[x][4] - rows[x - 1][4] if x > 0 else 0.0
            (gains if ch > 0 else losses).append(abs(ch))
        ag = statistics.mean(gains) if gains else 0.0
        al = statistics.mean(losses) if losses else 0.0
        rsi = 100.0 - 100.0 / (1.0 + ag / al) if al > 0 else 100.0

        seen_hi = max(rows[x][2] for x in idxs[:j + 1])
        seen_lo = min(rows[x][3] for x in idxs[:j + 1])
        pct = (px - seen_lo) / (seen_hi - seen_lo) if seen_hi > seen_lo else 0.5

        dd_pct = (hi_ref - px) / hi_ref * 100.0

        score = 0
        for name, active, sgn in (
            ("false_brk", false_brk, +1),
            ("jan", month == 1, +1),
            ("dow_mon", wd == 0, +1),
            ("q2", month in (4, 5, 6), +1),
            ("box_brk", h > box_hi or l < box_lo, +1),
            ("rsi_lo", rsi <= 30, -1),
            ("rsi_hi", rsi >= 70, -1),
            ("q4", month in (10, 11, 12), -1),
            ("dow_tue", wd == 1, -1),
            ("cam_H3", R > 0 and abs(px - H3) / px <= 0.001, -1),
            ("pb_mid", 3.0 < dd_pct <= 7.0, -1),
            ("pct_lo", pct <= 0.3, -1),
        ):
            if active:
                score += sgn
                ind_stats[name][0] += 1
                ind_stats[name][1].append(fwd)

        sb = "score_ge2" if score >= 2 else ("score_le2" if score <= -2 else "score_mid")
        res[era][sb].append(fwd); both[sb].append(fwd)
        score_hist[score] = score_hist.get(score, 0) + 1

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"exp": 211, "probe": "BRIDGE FEASIBILITY — composite of 12 same-sign sub-threshold signals",
       "decision_rule": "bridge EXISTS iff ge2 bucket both-era >= +1.0 dono-era positive (ya le2 <= -1.0 dono-era negative), n>=30",
       "entries": n_entries, "buckets": {}, "indicators": {}, "score_hist": {str(k): v for k, v in sorted(score_hist.items())}}
for ck in BUCKETS:
    out["buckets"][ck] = {"old": pack(res["old"][ck]), "new": pack(res["new"][ck]), "both": pack(both[ck])}
for name, (cnt, fwds) in ind_stats.items():
    out["indicators"][name] = {"n": cnt, "both": pack(fwds)}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({"buckets": out["buckets"], "indicators": out["indicators"]}, indent=1))
print(f"entries {n_entries} total {time.time()-t0:.0f}s -> {OUT}", flush=True)
