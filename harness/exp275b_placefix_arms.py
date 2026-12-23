"""exp275b — PLACE-FIX APPLY-AGAIN (user order: 'fail -> cause -> apply -> try again').

exp275 fail-cause chain: GZ0618|T10 ka vol-conditional place-fix MILA (atr>=0.25
prem_x8 +2.10%/t floor-cross) par era-empty (~1 pre-2022 trade) + density 2-3 t/yr.
Cause-ka-cause: GZ0618 khud RARE hai (strict 0.588-0.648 golden-zone) — uske bhai
arms exp267 me denser + 10y-positive the: FVGANY|T10 n=161 +12.4R, OTE|T10 n=85 +8.0R.
APPLY-AGAIN: wahi place-fix (atr/vix buckets + era split + density) teeno arms pe,
trade-level dump ke saath. Plus era-x-ATR signal-frequency distribution (era-empty
ka root: pattern rare tha ya ATR regime?).
"""
import csv, json, sys, os
from collections import defaultdict
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan267_tl_choch_fvg import (load_bars, to_m15, pivots, fvg_in_leg,
                                  K, FILL_TO, HOLD, MAX_PER_DAY)
from exp275_gz_placefix import load_vix_map, prev_vix

ARMS = [("GZ0618", 0.588, 0.648), ("OTE", 0.618, 0.786), ("FVGANY", 0.0, 1.0)]


def run(path, label, vmap):
    bars = to_m15(load_bars(path))
    n = len(bars)
    atr = [0.0] * n
    for i in range(1, n):
        tr = max(bars[i]["h"] - bars[i]["l"],
                 abs(bars[i]["h"] - bars[i - 1]["c"]),
                 abs(bars[i]["l"] - bars[i - 1]["c"]))
        atr[i] = (atr[i - 1] * 13 + tr) / 14 if i >= 14 else tr
    ph, pl = pivots(bars)
    trades = []
    sig_era_atr = defaultdict(int)
    pi_h = pi_l = 0
    i = K + 2
    day_count = {}
    while i < n - 1:
        b = bars[i]
        while pi_h < len(ph) and ph[pi_h][0] < i - K:
            pi_h += 1
        while pi_l < len(pl) and pl[pi_l][0] < i - K:
            pi_l += 1
        recent_h = ph[max(0, pi_h - 2):pi_h]
        if len(recent_h) >= 2:
            (i1, h1), (i2, h2) = recent_h[-2], recent_h[-1]
            if h2 < h1:
                slope = (h2 - h1) / max(1, i2 - i1)
                line_at = h2 + slope * (i - i2)
                if b["h"] >= line_at and b["c"] < line_at:
                    sweep_i, sweep_lo = i, b["l"]
                    choch_ref = recent_h[-1][1]
                    j = i + 1
                    choch_i = None
                    while j < min(i + 60, n):
                        if bars[j]["c"] > choch_ref:
                            choch_i = j
                            break
                        if bars[j]["l"] < sweep_lo:
                            break
                        j += 1
                    if choch_i:
                        leg_lo, leg_hi = sweep_lo, bars[choch_i]["c"]
                        gaps = [g for g in fvg_in_leg(bars, sweep_i, choch_i)
                                if g[0] < bars[choch_i]["c"]]
                        day = bars[choch_i]["ts"].date().isoformat()
                        if day_count.get(day, 0) < MAX_PER_DAY and gaps:
                            leg = leg_hi - leg_lo
                            a_pct = 100.0 * atr[choch_i] / b["c"]
                            era = "pre" if day < "2022" else "post"
                            sig_era_atr[(era, "atr>=0.25" if a_pct >= 0.25 else "atr<0.25")] += 1
                            for arm, lo_f, hi_f in ARMS:
                                zone = [g for g in gaps
                                        if g[0] <= leg_hi - lo_f * leg and g[1] >= leg_hi - hi_f * leg]
                                if not zone:
                                    continue
                                entry = min(g[1] for g in zone)
                                sl = leg_lo
                                if entry - sl <= 0:
                                    continue
                                tgt = leg_lo + 1.0 * leg
                                k2 = choch_i + 1
                                filled_at = None
                                while k2 < min(choch_i + FILL_TO, n):
                                    if bars[k2]["l"] <= entry:
                                        filled_at = k2
                                        break
                                    k2 += 1
                                if filled_at is None:
                                    continue
                                r, kill = None, "HOLD"
                                for w in bars[filled_at:min(filled_at + HOLD, n)]:
                                    if w["l"] <= sl:
                                        r, kill = -1.0, "SL"
                                        break
                                    if w["h"] >= tgt:
                                        r, kill = (tgt - entry) / (entry - sl), "TP"
                                        break
                                if r is None:
                                    r = (bars[min(filled_at + HOLD, n - 1)]["c"] - entry) / (entry - sl)
                                trades.append(dict(day=day, arm=arm, r=round(r, 3), kill=kill,
                                                   sl_pct=round(100.0 * (entry - sl) / entry, 3),
                                                   atr_pct=round(a_pct, 3),
                                                   vix=prev_vix(vmap, day)))
                            day_count[day] = day_count.get(day, 0) + 1
                    i = (choch_i or j) + 1
                    continue
        i += 1

    out = dict(exp="275b", label=label, n=len(trades),
               sig_era_atr={f"{e}|{a}": c for (e, a), c in sorted(sig_era_atr.items())})
    for arm in ("GZ0618", "OTE", "FVGANY"):
        at = [t for t in trades if t["arm"] == arm]
        if not at:
            continue
        def bucket(key_fn):
            g = defaultdict(list)
            for t in at:
                g[key_fn(t)].append(t)
            rows = {}
            for kk, v in sorted(g.items(), key=lambda x: str(x[0])):
                avg_r = sum(x["r"] for x in v) / len(v)
                avg_sl = sum(x["sl_pct"] for x in v) / len(v)
                yrs = len({x["day"][:4] for x in v})
                rows[str(kk)] = dict(n=len(v),
                                     win=round(100 * sum(1 for x in v if x["r"] > 0) / len(v), 1),
                                     avg_r=round(avg_r, 3), avg_sl_pct=round(avg_sl, 3),
                                     prem_x8_pct=round(avg_r * avg_sl * 8.0, 3),
                                     years=yrs, trades_per_year=round(len(v) / max(1, yrs), 1),
                                     era_pre=round(sum(x["r"] for x in v if x["day"] < "2022"), 2),
                                     era_post=round(sum(x["r"] for x in v if x["day"] >= "2022"), 2),
                                     pre_n=sum(1 for x in v if x["day"] < "2022"))
            return rows
        sec = {}
        for fn, nm in [
            (lambda t: "atr<0.1" if t["atr_pct"] < 0.10 else "atr<0.15" if t["atr_pct"] < 0.15
             else "atr<0.25" if t["atr_pct"] < 0.25 else "atr>=0.25", "by_atr"),
            (lambda t: "vix<16" if (t["vix"] or 99) < 16 else "vix<20" if (t["vix"] or 99) < 20
             else "vix<25" if (t["vix"] or 99) < 25 else "vix>=25", "by_vix"),
        ]:
            sec[nm] = bucket(fn)
        out[arm] = dict(n=len(at),
                        avg_r=round(sum(t["r"] for t in at) / len(at), 3),
                        buckets=sec)
        print(f"[{label}] {arm}: n={len(at)} avgR {out[arm]['avg_r']}")
        for nm, rows in sec.items():
            for kk, s in rows.items():
                print(f"   {nm} {kk:10s} n={s['n']:3d} pre_n={s['pre_n']:2d} win {s['win']:5.1f}% "
                      f"avgR {s['avg_r']:+.3f} avgSL {s['avg_sl_pct']:.3f}% prem_x8 {s['prem_x8_pct']:+.3f}%/t "
                      f"t/yr {s['trades_per_year']} era {s['era_pre']:+.1f}/{s['era_post']:+.1f}")
    return out


if __name__ == "__main__":
    REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    D = os.path.join(REPO, "harness", "data")
    vmap = load_vix_map()
    res = {}
    for path, lab in [(os.path.join(D, "spy_10y_5m.csv"), "10y"),
                      (os.path.join(D, "spy_4y_5m.csv"), "4y")]:
        if os.path.exists(path):
            res[lab] = run(path, lab, vmap)
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/exp275b_arms.json"
    json.dump(res, open(out, "w"), indent=1)
    print("staged", out)
