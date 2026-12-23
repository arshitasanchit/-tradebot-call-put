#!/usr/bin/env python3
"""exp292: POCKET BREADTH-PORT (LOLIPOP batch-3 item A) — exp283 ka 5th deferred
detector: breadth_pos_frac dead-area audit, chunk-faithful.

Engine-faithful port (verify84b.fracs_for + exp189_batch P12 gate):
  bp = fracs_for(bar.timestamp): per sector bisect_right(sorted keys, target),
       i>=4 required, ret = m[st[i-1]]/m[st[i-4]]-1 (15-min), pos if >0.0003,
       neg if < -0.0003, bp = pos/tot. BREADTH keys = naive(fromisoformat(t))
       (ET-offset stripped) — exactly what verify84b loads from HARNESS_BREADTH_JSON.
  P12 gate: closed = bars[:-1]; l3 = (closed[-1].close/closed[-4].close-1)*1e4 bps;
       vr = closed[-1].volume / mean(closed[-13:-1].volume); vd = 0.8 <= vr < 1.0;
       p2 gate = vd and 0.5 <= bp < 0.65; full block = p2 gate and l3 < -15.
  10y runner: HARNESS_BREADTH_JSON = /tmp/era163_bj_<chunk>.json (per chunk).

CAVEAT discovered while porting: breadth JSONs carry ET offsets (-04/-05:00);
naive() strips them, so engine-faithful bp at a UTC bar ts actually bisects
breadth instants up to ~5h AHEAD (hindsight skew). exp286 seekh: hindsight-
contamination check mandatory. So every arm runs twice: _eng (engine-faithful,
skewed) and _cau (causal: keys converted to true UTC instants).

Arms (pre-registered, 5 families x {eng,cau}):
  p2_gate   vd & 0.5 <= bp < 0.65                (P12/p2 dead-zone day)
  p12_full  p2_gate & l3 < -15                   (full pocket block day)
  lowbp     causal bp <= 0.30                    (broad-weakness extreme)
  highbp    causal bp >= 0.85                    (broad-strength extreme)

Fuel = forward SPY close-to-close returns (1d/3d/5d) from signal-day close
(causal: option bought at close). SIGMA-GATE: |z| >= 2.8, era split (2022),
per-year coverage, premium est 8x theta 1.2%/1d.
"""
import bisect, csv, glob, json, math, os, statistics
from datetime import datetime, timedelta, timezone

CHUNKS = sorted(glob.glob("/tmp/era163_*.csv"))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "exp292_pocket_breadth.json")


def naive(dt):
    return dt if dt.tzinfo is None else dt.replace(tzinfo=None)


def dst_offset_utc(d):
    def nth_sun(year, month, n):
        d0 = datetime(year, month, 1)
        return d0 + timedelta(days=(6 - d0.weekday()) % 7 + 7 * (n - 1))
    return -4 if nth_sun(d.year, 3, 2) + timedelta(hours=2) <= d < nth_sun(d.year, 11, 1) + timedelta(hours=6) else -5


def load_chunk_breadth(path):
    """(eng_map, cau_map) per ticker: engine-faithful naive(ISO) keys and
    causal true-UTC keys."""
    with open(path) as f:
        raw = json.load(f)
    eng, cau = {}, {}
    for s, closes in raw.items():
        em, cm = {}, {}
        for t, v in closes.items():
            dt = datetime.fromisoformat(t)
            em[naive(dt)] = v
            cm[dt.astimezone(timezone.utc).replace(tzinfo=None)] = v
        eng[s] = em
        cau[s] = cm
    return eng, cau


def fracs(maps, sorted_keys, target):
    pos = neg = tot = 0
    for s in maps:
        st = sorted_keys[s]
        m = maps[s]
        i = bisect.bisect_right(st, target)
        if i < 4:
            continue
        ret = m[st[i - 1]] / m[st[i - 4]] - 1.0
        tot += 1
        if ret > 0.0003:
            pos += 1
        elif ret < -0.0003:
            neg += 1
    return (pos / tot) if tot else None


def main():
    daily_close = {}
    arm_days = {k: set() for k in
                ("p2_gate_eng", "p2_gate_cau", "p12_full_eng", "p12_full_cau",
                 "lowbp", "highbp")}
    gate_bar_hits = {k: 0 for k in arm_days}
    for path in CHUNKS:
        bj = glob.glob("/tmp/era163_bj_%s.json" % os.path.basename(path).split("_")[-1].split(".")[0])
        if not bj:
            continue
        eng, cau = load_chunk_breadth(bj[0])
        eng_keys = {s: sorted(eng[s]) for s in eng}
        cau_keys = {s: sorted(cau[s]) for s in cau}
        bars = []
        for row in csv.DictReader(open(path)):
            ts = datetime.fromisoformat(row["timestamp"])
            if ts.tzinfo is not None:
                ts = naive(ts)
            bars.append(dict(ts=ts, o=float(row["open"]), h=float(row["high"]),
                             l=float(row["low"]), c=float(row["close"]),
                             v=float(row["volume"])))
        day_last = {}
        for b in bars:
            local = b["ts"] + timedelta(hours=dst_offset_utc(b["ts"]))
            dy = local.strftime("%Y-%m-%d")
            day_last[dy] = b["c"]
            daily_close[dy] = b["c"]
        closed = []
        for b in bars:
            if len(closed) >= 13:
                l3 = (closed[-1]["c"] / closed[-4]["c"] - 1.0) * 10000.0
                vols = [x["v"] for x in closed[-13:-1]]
                sm = sum(vols)
                vr = closed[-1]["v"] / (sm / len(vols)) if vols and sm else 0.0
                vd = 0.8 <= vr < 1.0
                if vd:
                    bpe = fracs(eng, eng_keys, b["ts"])
                    bpc = fracs(cau, cau_keys, b["ts"])
                    local = b["ts"] + timedelta(hours=dst_offset_utc(b["ts"]))
                    dy = local.strftime("%Y-%m-%d")
                    p2e = bpe is not None and 0.5 <= bpe < 0.65
                    p2c = bpc is not None and 0.5 <= bpc < 0.65
                    if p2e:
                        arm_days["p2_gate_eng"].add(dy)
                        gate_bar_hits["p2_gate_eng"] += 1
                    if p2e and l3 < -15:
                        arm_days["p12_full_eng"].add(dy)
                        gate_bar_hits["p12_full_eng"] += 1
                    if p2c:
                        arm_days["p2_gate_cau"].add(dy)
                        gate_bar_hits["p2_gate_cau"] += 1
                    if p2c and l3 < -15:
                        arm_days["p12_full_cau"].add(dy)
                        gate_bar_hits["p12_full_cau"] += 1
                    if bpc is not None and bpc <= 0.30:
                        arm_days["lowbp"].add(dy)
                        gate_bar_hits["lowbp"] += 1
                    if bpc is not None and bpc >= 0.85:
                        arm_days["highbp"].add(dy)
                        gate_bar_hits["highbp"] += 1
            closed.append(b)
    days_all = sorted(daily_close)
    fwd = {}
    for i, dy in enumerate(days_all):
        fwd[dy] = {}
        for n in (1, 3, 5):
            if i + n < len(days_all):
                fwd[dy][f"r{n}"] = (daily_close[days_all[i + n]] / daily_close[dy] - 1.0) * 100.0
    base_r1 = [fwd[d]["r1"] for d in days_all if "r1" in fwd[d]]
    out = {"exp": "exp292", "idea": "pocket breadth-port (exp283 5th deferred detector)",
           "n_days_total": len(days_all),
           "baseline_all_days": {"n": len(base_r1),
                                 "avg_r1": round(statistics.mean(base_r1), 4)},
           "gate_bar_hits": gate_bar_hits, "signals": {}}
    print("baseline all-days avg r1:", out["baseline_all_days"]["avg_r1"])
    for name, dset in arm_days.items():
        rows = []
        for dy in sorted(dset):
            if "r1" in fwd.get(dy, {}):
                rows.append((dy, fwd[dy].get("r1"), fwd[dy].get("r3"), fwd[dy].get("r5")))
        if not rows:
            out["signals"][name] = {"n": 0}
            continue
        r1s = [r[1] for r in rows]
        r3s = [r[2] for r in rows if r[2] is not None]
        r5s = [r[3] for r in rows if r[3] is not None]
        mu, sd = statistics.mean(r1s), statistics.pstdev(r1s)
        pre = [r for r in rows if r[0] < "2022-01-01"]
        post = [r for r in rows if r[0] >= "2022-01-01"]
        s = {"n": len(rows), "avg_r1": round(mu, 4),
             "z_r1": round(sum(r1s) / (sd * math.sqrt(len(r1s))), 2) if sd else None,
             "neg_pct": round(100.0 * sum(1 for x in r1s if x < 0) / len(r1s), 1),
             "avg_r3": round(statistics.mean(r3s), 4) if r3s else None,
             "avg_r5": round(statistics.mean(r5s), 4) if r5s else None,
             "pre_n": len(pre),
             "pre_avg_r1": round(statistics.mean([r[1] for r in pre]), 4) if pre else None,
             "post_n": len(post),
             "post_avg_r1": round(statistics.mean([r[1] for r in post]), 4) if post else None,
             "worst_r1": round(min(r1s), 2)}
        per_year = {}
        for dy, r1, r3, r5 in rows:
            per_year.setdefault(dy[:4], []).append(r1)
        s["per_year_avg_r1"] = {y: round(statistics.mean(v), 3) for y, v in sorted(per_year.items())}
        s["per_year_n"] = {y: len(v) for y, v in sorted(per_year.items())}
        s["put_premium_est_8x_theta1p2"] = round(sum(8.0 * (-r1) - 1.2 for r1 in r1s), 1)
        out["signals"][name] = s
        print(name, s)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("staged ->", OUT)


if __name__ == "__main__":
    main()
