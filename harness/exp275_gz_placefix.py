"""exp275 — GZ0618|T10 PLACE-FIX (user order: 'galat jagah/galat subset me lag raha hai
toh jagah theek karo').

exp267 GZ0618|T10: 10y spot-R positive (+17.2R, win 76.2%) par premium translation ZERO
(avg +0.002%/trade) — core cause = PREMIUM FIXED-COST FLOOR (SL/structure entry ke bahut
paas → per-trade spot-edge < 0.3% → 8x pe bhi spread+theta clear nahi).

Place-fix hypothesis: edge galat SUBSET me lag raha tha — sirf wahan GZ0618 lo jahan
structure DOOR hai (bada SL) → wahi avg_R se bada premium move. Ex-ante separators:
  - sl_pct = (entry-sl)/entry*100 (structure width, entry-se-pehle known — limit design)
  - atr_pct = m15 ATR14/close at signal bar (causal, bars <= i)
  - vix = prev-day VIX close (fred_vixcls.csv, causal)
Buckets: sl_pct / atr_pct / vix + combos. Translation model (house convention exp267/269):
  prem_pct/trade ≈ avg_r × avg_sl_pct × 8   (gross, costs alag report)
GATE: bucket prem_x8 >= +0.5%/trade gross hi aage engine-integration ka qualified ho sakta hai.
"""
import csv, json, sys, os
from collections import defaultdict
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan267_tl_choch_fvg import (load_bars, to_m15, pivots, fvg_in_leg,
                                  K, FILL_TO, HOLD, MAX_PER_DAY)

VIX_CSV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "harness", "data", "fred_vixcls.csv")


def load_vix_map():
    m = {}
    with open(VIX_CSV) as f:
        r = csv.DictReader(f)
        for row in r:
            d = row.get("date") or row.get("DATE") or row.get("observation_date")
            v = row.get("vix") or row.get("VIXCLS")
            if d and v:
                try:
                    m[datetime.fromisoformat(d).date().isoformat()] = float(v)
                except Exception:
                    pass
    return m


def prev_vix(vmap, day):
    d = datetime.fromisoformat(day).date()
    for k in range(1, 12):
        v = vmap.get((d - timedelta(days=k)).isoformat())
        if v is not None:
            return v
    return None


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
                            zone = [g for g in gaps
                                    if g[0] <= leg_hi - 0.588 * leg and g[1] >= leg_hi - 0.648 * leg]
                            if zone:
                                entry = min(g[1] for g in zone)
                                sl = leg_lo
                                if entry - sl > 0:
                                    tgt = leg_lo + 1.0 * leg
                                    k2 = choch_i + 1
                                    filled_at = None
                                    while k2 < min(choch_i + FILL_TO, n):
                                        if bars[k2]["l"] <= entry:
                                            filled_at = k2
                                            break
                                        k2 += 1
                                    if filled_at is not None:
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
                                        sl_pct = 100.0 * (entry - sl) / entry
                                        atr_pct = 100.0 * atr[choch_i] / b["c"]
                                        trades.append(dict(day=day, r=round(r, 3), kill=kill,
                                                           sl_pct=round(sl_pct, 3),
                                                           atr_pct=round(atr_pct, 3),
                                                           vix=prev_vix(vmap, day)))
                                        day_count[day] = day_count.get(day, 0) + 1
                    i = (choch_i or j) + 1
                    continue
        i += 1

    def bucket(key_fn, name):
        g = defaultdict(list)
        for t in trades:
            g[key_fn(t)].append(t)
        rows = {}
        for kk, v in sorted(g.items(), key=lambda x: str(x[0])):
            avg_r = sum(x["r"] for x in v) / len(v)
            avg_sl = sum(x["sl_pct"] for x in v) / len(v)
            prem = avg_r * avg_sl * 8.0
            yrs = len({x["day"][:4] for x in v})
            rows[str(kk)] = dict(n=len(v), win=round(100 * sum(1 for x in v if x["r"] > 0) / len(v), 1),
                                 avg_r=round(avg_r, 3), avg_sl_pct=round(avg_sl, 3),
                                 prem_x8_pct=round(prem, 3), years=yrs,
                                 trades_per_year=round(len(v) / max(1, yrs), 1),
                                 era_pre=round(sum(x["r"] for x in v if x["day"] < "2022"), 2),
                                 era_post=round(sum(x["r"] for x in v if x["day"] >= "2022"), 2))
        return name, rows

    out = dict(exp=275, label=label, n=len(trades),
               kills={k: sum(1 for t in trades if t["kill"] == k) for k in ("SL", "TP", "HOLD")})
    if trades:
        out["avg_sl_pct"] = round(sum(t["sl_pct"] for t in trades) / len(trades), 3)
        out["avg_r"] = round(sum(t["r"] for t in trades) / len(trades), 3)
        out["prem_x8_pct"] = round(out["avg_r"] * out["avg_sl_pct"] * 8.0, 3)
        for fn, nm in [
            (lambda t: "sl<0.15" if t["sl_pct"] < 0.15 else "sl<0.3" if t["sl_pct"] < 0.3
             else "sl<0.5" if t["sl_pct"] < 0.5 else "sl>=0.5", "by_sl_pct"),
            (lambda t: "atr<0.1" if t["atr_pct"] < 0.10 else "atr<0.15" if t["atr_pct"] < 0.15
             else "atr<0.25" if t["atr_pct"] < 0.25 else "atr>=0.25", "by_atr_pct"),
            (lambda t: "vix<16" if (t["vix"] or 99) < 16 else "vix<20" if (t["vix"] or 99) < 20
             else "vix<25" if (t["vix"] or 99) < 25 else "vix>=25", "by_vix"),
            (lambda t: (("sl<0.3" if t["sl_pct"] < 0.3 else "sl>=0.3") + "|" +
                        ("vix<20" if (t["vix"] or 99) < 20 else "vix>=20")), "sl_x_vix"),
            (lambda t: (("sl<0.3" if t["sl_pct"] < 0.3 else "sl>=0.3") + "|" +
                        ("atr<0.15" if t["atr_pct"] < 0.15 else "atr>=0.15")), "sl_x_atr"),
        ]:
            nm2, rows = bucket(fn, nm)
            out[nm2] = rows
    print(f"[{label}] n={out['n']} avgR {out.get('avg_r')} avgSL% {out.get('avg_sl_pct')} "
          f"prem_x8 {out.get('prem_x8_pct')}% kills {out.get('kills')}")
    for sec in ("by_sl_pct", "by_atr_pct", "by_vix", "sl_x_vix", "sl_x_atr"):
        if sec in out:
            for kk, s in out[sec].items():
                print(f"   {sec:9s} {kk:14s} n={s['n']:3d} win {s['win']:5.1f}% avgR {s['avg_r']:+.3f} "
                      f"avgSL {s['avg_sl_pct']:.3f}% prem_x8 {s['prem_x8_pct']:+.3f}%/t "
                      f"t/yr {s['trades_per_year']} era {s['era_pre']:+.1f}/{s['era_post']:+.1f}")
    return out


if __name__ == "__main__":
    REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    D = os.path.join(REPO, "harness", "data")
    vmap = load_vix_map()
    res = {}
    for path, lab in [(os.path.join(D, "spy_60d_5m.csv"), "60d"),
                      (os.path.join(D, "spy_4y_5m.csv"), "4y"),
                      (os.path.join(D, "spy_10y_5m.csv"), "10y")]:
        if os.path.exists(path):
            res[lab] = run(path, lab, vmap)
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/exp275_gz_placefix.json"
    json.dump(res, open(out, "w"), indent=1)
    print("staged", out)
