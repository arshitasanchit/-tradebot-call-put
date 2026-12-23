"""exp213 — BRIDGE PROBE #2 (GAP #1): pre-books era weak signals ka composite.

Pre-books fails (exp172 curl, exp184 button-map) root-cause me "raw-signal != stack-edge"
family me gaye the — akelke test hue the, kabhi composite probe NAHI hua (P3-audit combos
ka dar). exp211 methodology ab proven (bake #38 +49.8%), wahi yahan:

POS(+1): curl_DDDD (exp172: 4 consecutive down closes = exhaustion, positive),
         curl_DUUD (exp172 positive), push_dn (exp184: body>=60% of range + vol>=1.2x
         20-bar mean, c<open = taker push down, next P(up) 60%)
NEG(-1): curl_DDUD, curl_UDDD, curl_UUDD (exp172 negative curls),
         wall_up (exp184: up_wick>=50% of range = wall jeeta, P(up) 47.6%)

Pre-registered rule (same as exp211): bridge EXISTS iff score>=+2 bucket dono-era mean
>= +1.0bps dono-era positive (ya mirror <= -1.0 negative), n>=30. Warna NO BRIDGE.
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp213_nature.json")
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

BUCKETS = ["score_ge2", "score_mid", "score_le2"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
ind_stats = {k: [0, {"old": [], "new": []}] for k in ("curl_DDDD", "curl_DUUD", "push_dn",
                                                       "curl_DDUD", "curl_UDDD", "curl_UUDD", "wall_up")}
n_entries = 0
score_hist = {}

vol_sums, run_sum = [], 0.0

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20:
        continue
    ema9 = rows[idxs[0]][1]
    for j, i in enumerate(idxs):
        px = rows[i][4]
        vol = rows[i][5]
        ema_prev = ema9
        ema9 = ema9 + (2.0 / 9.0) * (px - ema9)
        mean20_prev = run_sum / len(vol_sums) if vol_sums else None
        vol_sums.append(vol); run_sum += vol
        if len(vol_sums) > 20:
            run_sum -= vol_sums.pop(0)
        if j < 20 or not mean20_prev or mean20_prev <= 0:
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

        curl = "".join("U" if rows[x][4] > rows[x - 1][4] else "D" for x in range(i - 3, i + 1))

        rng = h - l
        body = abs(c - o)
        up_wick = h - max(c, o)
        dn_wick = min(c, o) - l
        vr = vol / mean20_prev
        push_dn = bool(rng > 0 and body / rng >= 0.6 and vr >= 1.2 and c < o)
        wall_up = bool(rng > 0 and up_wick / rng >= 0.5 and up_wick > dn_wick)

        score = 0
        for name, active, sgn in (
            ("curl_DDDD", curl == "DDDD", +1),
            ("curl_DUUD", curl == "DUUD", +1),
            ("push_dn", push_dn, +1),
            ("curl_DDUD", curl == "DDUD", -1),
            ("curl_UDDD", curl == "UDDD", -1),
            ("curl_UUDD", curl == "UUDD", -1),
            ("wall_up", wall_up, -1),
        ):
            if active:
                score += sgn
                ind_stats[name][0] += 1
                ind_stats[name][1][era].append(fwd)

        sb = "score_ge2" if score >= 2 else ("score_le2" if score <= -2 else "score_mid")
        res[era][sb].append(fwd); both[sb].append(fwd)
        score_hist[score] = score_hist.get(score, 0) + 1

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"exp": 213, "probe": "BRIDGE PROBE #2 — pre-books weak signals (curl/button) composite",
       "decision_rule": "bridge EXISTS iff ge2 bucket both-era >= +1.0 dono-era positive (ya le2 <= -1.0 negative), n>=30",
       "entries": n_entries,
       "root_cause": "entry-moment curls 100% U-ending (cross-up condition) -> D-ending exp172 curls structurally impossible at entry = exp172 curl-block fail ka CORE cause (timing mismatch, not weak edge)",
       "buckets": {}, "indicators": {}, "score_hist": {str(x): v for x, v in sorted(score_hist.items())}}
for ck in BUCKETS:
    out["buckets"][ck] = {"old": pack(res["old"][ck]), "new": pack(res["new"][ck]), "both": pack(both[ck])}
for name, (cnt, era_fwds) in ind_stats.items():
    out["indicators"][name] = {"n": cnt, "old": pack(era_fwds["old"]),
                               "new": pack(era_fwds["new"]),
                               "both": pack(era_fwds["old"] + era_fwds["new"])}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({"buckets": out["buckets"], "indicators": out["indicators"]}, indent=1))
print(f"entries {n_entries} total {time.time()-t0:.0f}s -> {OUT}", flush=True)
