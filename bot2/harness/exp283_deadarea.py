#!/usr/bin/env python3
"""exp283: DEAD-AREA PUT INSURANCE audit (user idea: 'jahan engine ko pata hai loss hoga hi hoga
- crisis/crash/trap/collapse zones - wahan trade chhod ke PUT laga do, loss-zone ko income banao').

LOLIPOP POINT se resume. Chunk-faithful port of engine's own dead-area detectors (causal, day-level):
  bs_dead   min intraday bookscore <= -2 (BAKE #38 block threshold; worker bookscore() ported
            bar-level: jan/dow_mon/q2/q4/dow_tue/false_brk/rsi_ext/box_brk/cam_H3/pb_mid/pct_lo,
            chunk-local window/maps exactly like worker lines 126-148/458-517)
  dd_day    chg <= -0.2% & vol > prev_vol (worker lines 152-161)
  latch     dd_count (rolling-25) >= 5 (selloff regime)
  vix_spike prev-day VIXCLS jump >= +3pt (exp214 bridge detector, FRED)
Pocket deferred (needs exact breadth_pos_frac port).

Put fuel = forward SPY close-to-close returns (1d/3d/5d) from signal-day close (causal:
put bought at close). SIGMA-GATE: |z| >= 2.8 for negative forward drift, era split, per-year.
"""
import csv, glob, json, math, os, statistics, sys
from datetime import datetime, timedelta, timezone

CHUNKS = sorted(glob.glob("/tmp/era163_*.csv"))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "exp283_deadarea_audit.json")

def dst_offset_utc(d):
    def nth_sun(year, month, n):
        d0 = datetime(year, month, 1, tzinfo=timezone.utc)
        return d0 + timedelta(days=(6 - d0.weekday()) % 7 + 7 * (n - 1))
    return -4 if nth_sun(d.year, 3, 2) + timedelta(hours=2) <= d < nth_sun(d.year, 11, 1) + timedelta(hours=6) else -5

def load_days():
    """Per chunk: ordered day stats mirroring worker lines 126-161."""
    chunks = []
    for path in CHUNKS:
        days_seq, day_stats, day_hilo, day_box, bars = [], {}, {}, {}, []
        for row in csv.DictReader(open(path)):
            d = datetime.fromisoformat(row["timestamp"])
            local = d + timedelta(hours=dst_offset_utc(d))
            dy = local.strftime("%Y-%m-%d")
            bar = dict(ts=local, o=float(row["open"]), h=float(row["high"]),
                       l=float(row["low"]), c=float(row["close"]), v=float(row["volume"]))
            bars.append(bar)
            if dy not in day_stats:
                day_stats[dy] = dict(close=bar["c"], open=bar["o"], vol=0.0)
                days_seq.append(dy)
                day_hilo[dy] = [bar["h"], bar["l"]]
                day_box[dy] = []
            day_stats[dy]["close"] = bar["c"]
            day_stats[dy]["vol"] += bar["v"]
            dh = day_hilo[dy]
            dh[0] = max(dh[0], bar["h"]); dh[1] = min(dh[1], bar["l"])
            dbx = day_box[dy]
            dbx.append((bar["h"], bar["l"]))
            if len(dbx) > 24:
                dbx.pop(0)
        prev_close = prev_vol = None
        dd_hist = []
        for dy in days_seq:
            st = day_stats[dy]
            if prev_close:
                chg = (st["close"] / prev_close - 1.0) * 100.0
                hi_vol = prev_vol is not None and st["vol"] > prev_vol
                st["chg"] = chg
                dd_hist.append(1 if (chg <= -0.2 and hi_vol) else 0)
                st["dd_count"] = sum(dd_hist[-25:])
                st["hi_vol"] = hi_vol
            prev_close, prev_vol = st["close"], st["vol"]
        chunks.append(dict(path=path, days_seq=days_seq, day_stats=day_stats,
                           day_hilo=day_hilo, day_box=day_box, bars=bars))
    return chunks

def chunk_bookscore_min(ch):
    """Worker bookscore() at every bar (causal), track per-day min score."""
    day_pos = {dy: i for i, dy in enumerate(ch["days_seq"])}
    hi20_at, boxprev_at, pdhlc_at = {}, {}, {}
    for i, dy in enumerate(ch["days_seq"]):
        if i >= 20:
            hi20_at[dy] = max(ch["day_hilo"][ch["days_seq"][m]][0] for m in range(i - 20, i))
        if i >= 1:
            pdy = ch["days_seq"][i - 1]
            pdhlc_at[dy] = (ch["day_hilo"][pdy][0], ch["day_hilo"][pdy][1], ch["day_stats"][pdy]["close"])
            dbx = ch["day_box"][pdy]
            if len(dbx) >= 12:
                boxprev_at[dy] = (max(x[0] for x in dbx), min(x[1] for x in dbx))
    window = []
    min_bs = {}
    for bar in ch["bars"]:
        ts = bar["ts"]
        dy = ts.strftime("%Y-%m-%d")
        m, wd = ts.month, ts.weekday()
        px, h, l, c = bar["o"], bar["h"], bar["l"], bar["c"]
        score = 0
        if m == 1: score += 1
        if wd == 0: score += 1
        if 4 <= m <= 6: score += 1
        if m >= 10: score -= 1
        if wd == 1: score -= 1
        if len(window) >= 13:
            wb = window[-13:-1]
            whi = max(b["h"] for b in wb); wlo = min(b["l"] for b in wb)
            if (h > whi and c < whi) or (l < wlo and c > wlo):
                score += 1
        if len(window) >= 15:
            cls = [b["c"] for b in window[-15:-1]]
            gs = [abs(cls[x] - cls[x - 1]) for x in range(1, len(cls)) if cls[x] > cls[x - 1]]
            ls = [abs(cls[x] - cls[x - 1]) for x in range(1, len(cls)) if cls[x] <= cls[x - 1]]
            ag = sum(gs) / len(gs) if gs else 0.0
            al = sum(ls) / len(ls) if ls else 0.0
            rsi = 100.0 - 100.0 / (1.0 + ag / al) if al > 0 else 100.0
            if rsi <= 30 or rsi >= 70:
                score -= 1
        bp = boxprev_at.get(dy)
        if bp and (h > bp[0] or l < bp[1]):
            score += 1
        pd = pdhlc_at.get(dy)
        if pd:
            R = pd[0] - pd[1]
            if R > 0 and abs(px - (pd[2] + R * 1.1 / 4.0)) / px <= 0.001:
                score -= 1
        k = day_pos.get(dy, -1)
        if k >= 20:
            ddp = (hi20_at[dy] - px) / hi20_at[dy] * 100.0
            if 3.0 < ddp <= 7.0:
                score -= 1
        dh = ch["day_hilo"].get(dy)
        if dh and dh[0] > dh[1]:
            if (px - dh[1]) / (dh[0] - dh[1]) <= 0.3:
                score -= 1
        if dy not in min_bs or score < min_bs[dy]:
            min_bs[dy] = score
        window.append(bar)
    return min_bs

def load_vix():
    path = os.path.join(HERE, "data", "fred_vixcls.csv")
    vals = {}
    with open(path) as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            dcol = row.get("DATE") or row.get("observation_date") or list(row.values())[0]
            vcol = row.get("VIXCLS") or list(row.values())[-1]
            try:
                vals[dcol[:10]] = float(vcol)
            except (ValueError, TypeError):
                pass
    return vals

def main():
    chunks = load_days()
    daily_close = {}
    for ch in chunks:
        for dy in ch["days_seq"]:
            daily_close[dy] = ch["day_stats"][dy]["close"]
    days_all = sorted(daily_close)
    fwd = {}
    for i, dy in enumerate(days_all):
        fwd[dy] = {}
        for n in (1, 3, 5):
            if i + n < len(days_all):
                fwd[dy][f"r{n}"] = (daily_close[days_all[i + n]] / daily_close[dy] - 1.0) * 100.0
    vix = load_vix()
    vdates = sorted(vix)
    vix_spike_days = set()
    for i in range(1, len(vdates)):
        if vix[vdates[i]] - vix[vdates[i - 1]] >= 3.0:
            j = vdates[i + 1] if i + 1 < len(vdates) else None
            if j:
                vix_spike_days.add(j)
    sig_days = {k: set() for k in ("bs_dead", "dd_day", "latch", "vix_spike")}
    for ch in chunks:
        min_bs = chunk_bookscore_min(ch)
        for dy, bs in min_bs.items():
            if bs <= -2:
                sig_days["bs_dead"].add(dy)
        for dy in ch["days_seq"]:
            st = ch["day_stats"][dy]
            if st.get("chg") is not None and st["chg"] <= -0.2 and st.get("hi_vol"):
                sig_days["dd_day"].add(dy)
            if st.get("dd_count") is not None and st["dd_count"] >= 5:
                sig_days["latch"].add(dy)
    sig_days["vix_spike"] = {d for d in vix_spike_days if d in daily_close}
    all_days = set(days_all)
    out = {"exp": "exp283", "idea": "dead-area put insurance (user)",
           "n_days_total": len(days_all), "signals": {}}
    base_r1 = [fwd[d]["r1"] for d in days_all if "r1" in fwd[d]]
    out["baseline_all_days"] = {"n": len(base_r1), "avg_r1": round(statistics.mean(base_r1), 4)}
    print("baseline all-days avg r1:", out["baseline_all_days"]["avg_r1"])
    for name, dset in sig_days.items():
        rows = []
        for dy in sorted(dset & all_days):
            if "r1" in fwd[dy]:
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
        s = {"n": len(rows), "avg_r1": round(mu, 4), "z_r1": round((sum(r1s)) / (sd * math.sqrt(len(r1s))), 2),
             "neg_pct": round(100.0 * sum(1 for x in r1s if x < 0) / len(r1s), 1),
             "avg_r3": round(statistics.mean(r3s), 4) if r3s else None,
             "avg_r5": round(statistics.mean(r5s), 4) if r5s else None,
             "pre_n": len(pre), "pre_avg_r1": round(statistics.mean([r[1] for r in pre]), 4) if pre else None,
             "post_n": len(post), "post_avg_r1": round(statistics.mean([r[1] for r in post]), 4) if post else None,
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
