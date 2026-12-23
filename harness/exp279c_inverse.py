#!/usr/bin/env python3
"""exp279c: INVERSE TimeMachine test (user: 'he says win -> it loses -> hum ulta le, put daba de').

Pre-registered 5 arms (multiplicity noted, threshold |z|>=2.8):
  long_inv_pt   long ORB-mid-1R only where sim p_target < p_stop  (inverse gate, same side)
  long_inv_R    long only where sim avg_R < 0
  short_all     SHORT every ORB trigger (mirrored 1R structure, no gate)
  short_pt      SHORT where sim p_target > p_stop   (user's literal flip: sim says long-win -> we go short)
  short_R       SHORT where sim avg_R > 0

Short structure mirror: entry = trigger close, stop = entry + risk, target = entry - risk
(risk = long's risk), stop-first conservative, flat 15:55. pnl = (entry - exit)/entry.
"""
import json, math, os, statistics, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp279b_full import load, or_info, tm_gate_sim

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "exp279c_inverse_tm.json")

def short_resolve(bars, k, entry, stop, target, flat_m):
    for b in bars[k + 1:]:
        if b["m"] > flat_m:
            break
        if b["o"] >= stop:
            return b["o"], "stop_gap"
        if b["h"] >= stop:
            return stop, "stop"
        if b["o"] <= target:
            return b["o"], "target_gap"
        if b["l"] <= target:
            return target, "target"
    tail = [b for b in bars[k + 1:] if b["m"] <= flat_m]
    return (tail[-1]["c"], "flat") if tail else (entry, "no_bars")

def summarize(trades):
    n = len(trades)
    if not n:
        return {"n": 0}
    tot = sum(t["pnl_pct"] for t in trades)
    sd = statistics.pstdev([t["pnl_pct"] for t in trades]) if n > 1 else 0.0
    return {"n": n, "total_pct": round(tot, 2), "avg_pct": round(tot / n, 4),
            "z": round(tot / (sd * math.sqrt(n)), 2) if sd > 0 else None,
            "win_pct": round(100.0 * sum(1 for t in trades if t["pnl_pct"] > 0) / n, 1),
            "pre": round(sum(t["pnl_pct"] for t in trades if t["date"] < "2022-01-01"), 2),
            "post": round(sum(t["pnl_pct"] for t in trades if t["date"] >= "2022-01-01"), 2)}

def main():
    bars_by_day = load()
    days = sorted(bars_by_day)
    longs, sims = [], {}
    for day in days:
        bars = bars_by_day[day]
        if len(bars) < 10:
            continue
        early = bars[-1]["m"] <= 13 * 60
        entry_cutoff = 12 * 60 + 30 if early else 15 * 60 + 30
        flat_m = 12 * 60 + 55 if early else 15 * 60 + 55
        oi = or_info(bars)
        if not oi:
            continue
        or_hi, or_lo, _ = oi
        stop = int(((or_hi + or_lo) / 2.0) * 100) / 100.0
        for k, b in enumerate(bars):
            if b["m"] <= 580 or b["m"] > entry_cutoff:
                continue
            if b["c"] > or_hi:
                entry = b["c"]
                risk = entry - stop
                if risk <= 0 or risk / entry < 0.0005:
                    break
                t = {}
                sim = tm_gate_sim(bars_by_day, day, bars, k, entry, stop, 1.0)
                if sim:
                    t = sim
                px, reason, risk_pct = None, None, risk / entry * 100.0
                target = round((entry + risk) * 100) / 100.0
                for bb in bars[k + 1:]:
                    if bb["m"] > flat_m:
                        break
                    if bb["o"] <= stop:
                        px, reason = bb["o"], "stop_gap"; break
                    if bb["l"] <= stop:
                        px, reason = stop, "stop"; break
                    if bb["o"] >= target:
                        px, reason = bb["o"], "target_gap"; break
                    if bb["h"] >= target:
                        px, reason = target, "target"; break
                if px is None:
                    tail = [bb for bb in bars[k + 1:] if bb["m"] <= flat_m]
                    px, reason = (tail[-1]["c"], "flat") if tail else (entry, "no_bars")
                rec = {"date": day, "pnl_pct": (px - entry) / entry * 100.0,
                       "risk_pct": risk_pct, "reason": reason}
                longs.append(rec)
                if sim:
                    sims[day] = sim
                break
    longs.sort(key=lambda t: t["date"])
    keyed = [(t["date"], t) for t in longs]

    arms = {}
    arms["long_all"] = longs
    arms["long_inv_pt"] = [t for d, t in keyed if d in sims and sims[d]["p_target"] < sims[d]["p_stop"]]
    arms["long_inv_R"] = [t for d, t in keyed if d in sims and sims[d]["avg_R"] < 0]

    shorts_all, shorts_pt, shorts_R = [], [], []
    for day in days:
        bars = bars_by_day[day]
        if len(bars) < 10:
            continue
        early = bars[-1]["m"] <= 13 * 60
        entry_cutoff = 12 * 60 + 30 if early else 15 * 60 + 30
        flat_m = 12 * 60 + 55 if early else 15 * 60 + 55
        oi = or_info(bars)
        if not oi:
            continue
        or_hi, or_lo, _ = oi
        stop_l = int(((or_hi + or_lo) / 2.0) * 100) / 100.0
        for k, b in enumerate(bars):
            if b["m"] <= 580 or b["m"] > entry_cutoff:
                continue
            if b["c"] > or_hi:
                entry = b["c"]
                risk = entry - stop_l
                if risk <= 0 or risk / entry < 0.0005:
                    break
                stop_s = round((entry + risk) * 100) / 100.0
                target_s = round((entry - risk) * 100) / 100.0
                px, reason = short_resolve(bars, k, entry, stop_s, target_s, flat_m)
                rec = {"date": day, "pnl_pct": (entry - px) / entry * 100.0, "reason": reason}
                shorts_all.append(rec)
                sim = sims.get(day)
                if sim:
                    if sim["p_target"] > sim["p_stop"]:
                        shorts_pt.append(rec)
                    if sim["avg_R"] > 0:
                        shorts_R.append(rec)
                break
    arms["short_all"] = shorts_all
    arms["short_pt"] = shorts_pt
    arms["short_R"] = shorts_R

    out = {"exp": "exp279c", "n_arms": 5, "multiplicity": "5 arms; threshold |z|>=2.8",
           "sims_cached": len(sims), "arms": {}}
    for name, tr in arms.items():
        tr.sort(key=lambda t: t["date"])
        s = summarize(tr)
        per_year = {}
        for t in tr:
            per_year.setdefault(t["date"][:4], []).append(t)
        s["per_year_total"] = {y: round(sum(x["pnl_pct"] for x in v), 2) for y, v in sorted(per_year.items())}
        out["arms"][name] = s
        print(name, s)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("staged ->", OUT)

if __name__ == "__main__":
    main()
