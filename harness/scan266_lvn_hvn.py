"""exp266 — LVN-PULLBACK → HVN-TARGET composite setup audit (dariusfxtrading reel 4/5).

Claim: price pulls back into a thin zone (LVN), buyers/sellers step in with big
trades (delta surge), enter with stop just beyond the zone, target the NEXT HVN.

Method (causal, house conventions):
- Prior day's COMPLETED 5m volume profile ($0.5 bins, 3-bin smooth) defines
  HVN/LVN structure — no intraday repaint (closed bars only, exp259 convention).
- HVN = local volume maxima (>= 1.2x profile mean); LVN zone = min-volume bin
  between two adjacent HVNs (zone = that bin +- 1 bin, min width $1.0).
- LONG arm: day trades >= zone_hi + away*ATR14 (moved away), then a closed bar
  pulls back INTO zone (low <= zone_hi) with bull reaction (close>open,
  bar-delta>0, volume >= surge x day-so-far avg) -> entry next bar open.
  SL = zone_lo - buf*ATR; TP = nearest HVN center ABOVE zone (skip if none).
- SHORT mirror. Delta proxy = house d-bar CLV-volume (smart_exit delta_fade).
- Exit walk: SL-first (exp264 convention), EOD flat otherwise. One trade per
  zone/side/day, cap 3/day. R = (exit-entry)/(entry-SL) signed by side.
- Monster-check: top-4 R share. Kill-breakdown: SL/TP/EOD. Coverage: months.
- Family sweep: surge x buf x away grid — monotone/dead check (IMAANDARI:
  qualitative reel => parameter family, not single point).
"""
import csv, json, sys, os, itertools
from collections import defaultdict
from datetime import datetime

BIN = 0.5
MAX_PER_DAY = 3
SKIP_BARS = 2


def load_bars(path):
    bars = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            bars.append(dict(
                ts=datetime.fromisoformat(row["timestamp"]),
                o=float(row["open"]), h=float(row["high"]),
                l=float(row["low"]), c=float(row["close"]),
                v=float(row["volume"])))
    return bars


def day_of(b):
    return b["ts"].date().isoformat()


def profile(bars):
    prof = defaultdict(float)
    for b in bars:
        prof[round(b["c"] / BIN) * BIN] += b["v"]
    if not prof:
        return [], [], {}
    levels = sorted(prof)
    sm = {}
    for p in levels:
        nb = [prof.get(p + d * BIN, 0.0) for d in (-1, 0, 1)]
        sm[p] = sum(nb) / 3.0
    mean_v = sum(sm.values()) / len(sm)
    hvn, lvn = [], []
    for i, p in enumerate(levels):
        lo = sm[levels[max(0, i - 1)]]
        hi = sm[levels[min(len(levels) - 1, i + 1)]]
        if sm[p] >= lo and sm[p] >= hi and sm[p] >= 1.2 * mean_v:
            hvn.append(p)
        if sm[p] <= lo and sm[p] <= hi:
            lvn.append(p)
    return hvn, lvn, sm


def atr14_arr(bars):
    out = [None] * len(bars)
    trs = []
    for i in range(1, len(bars)):
        a, b = bars[i - 1], bars[i]
        trs.append(max(b["h"] - b["l"], abs(b["h"] - a["c"]), abs(b["l"] - a["c"])))
        if len(trs) > 14:
            trs.pop(0)
        out[i] = sum(trs) / len(trs) if len(trs) >= 14 else None
    return out


def zones_from(hvn, lvn, sm):
    zones = []
    for i in range(len(hvn) - 1):
        lo_p, hi_p = hvn[i], hvn[i + 1]
        between = [p for p in lvn if lo_p < p < hi_p]
        if not between:
            continue
        best = min(between, key=lambda p: sm.get(p, 0.0))
        z_lo, z_hi = best - BIN, best + BIN
        if z_hi - z_lo >= 1.0 - 1e-9:
            zones.append((z_lo, z_hi, best))
    return zones


def run(bars, label, surge=1.5, buf=0.25, away=0.25):
    days = defaultdict(list)
    for b in bars:
        days[day_of(b)].append(b)
    dl = sorted(days)
    trades = []
    for di in range(1, len(dl)):
        prev, cur = days[dl[di - 1]], days[dl[di]]
        hvn, lvn, sm = profile(prev)
        if len(hvn) < 2:
            continue
        zones = zones_from(hvn, lvn, sm)
        atrs = atr14_arr(cur)
        vols = []
        n_today = 0
        done = set()
        for i in range(SKIP_BARS, len(cur) - 1):
            b = cur[i]
            if b["ts"].hour * 60 + b["ts"].minute > 15 * 60 + 30:
                break
            vols.append(b["v"])
            avg_v = sum(vols) / len(vols)
            a = atrs[i]
            if a is None:
                continue
            if n_today >= MAX_PER_DAY:
                break
            bd = b["v"] * (2 * (b["c"] - b["l"]) / (b["h"] - b["l"]) - 1) if b["h"] > b["l"] else 0.0
            dh = max(x["h"] for x in cur[: i + 1])
            dll = min(x["l"] for x in cur[: i + 1])
            nxt = cur[i + 1]
            for (z_lo, z_hi, zc) in zones:
                if n_today >= MAX_PER_DAY:
                    break
                if (round(z_lo, 2), di, "L") not in done:
                    ups = [p for p in hvn if p > z_hi]
                    if (b["l"] <= z_hi and dh >= z_hi + away * a and b["c"] > b["o"]
                            and bd > 0 and b["v"] >= surge * avg_v):
                        entry = nxt["o"]
                        sl = z_lo - buf * a
                        if ups and nxt["o"] > z_lo:
                            tgt = min(ups)
                            if tgt > entry and entry > sl:
                                risk = entry - sl
                                r, kill = None, "EOD"
                                for w in cur[i + 1:]:
                                    if w["l"] <= sl:
                                        r, kill = -1.0, "SL"
                                        break
                                    if w["h"] >= tgt:
                                        r, kill = (tgt - entry) / risk, "TP"
                                        break
                                if r is None:
                                    r = (cur[-1]["c"] - entry) / risk
                                trades.append(dict(day=dl[di], side="L", entry=round(entry, 2),
                                                   sl=round(sl, 2), tp=round(tgt, 2), r=round(r, 3),
                                                   zone=round(zc, 2), kill=kill))
                                done.add((round(z_lo, 2), di, "L"))
                                n_today += 1
                if n_today >= MAX_PER_DAY:
                    break
                if (round(z_hi, 2), di, "S") not in done:
                    dns = [p for p in hvn if p < z_lo]
                    if (b["h"] >= z_lo and dll <= z_lo - away * a and b["c"] < b["o"]
                            and bd < 0 and b["v"] >= surge * avg_v):
                        entry = nxt["o"]
                        sl = z_hi + buf * a
                        if dns and nxt["o"] < z_hi:
                            tgt = max(dns)
                            if tgt < entry and entry < sl:
                                risk = sl - entry
                                r, kill = None, "EOD"
                                for w in cur[i + 1:]:
                                    if w["h"] >= sl:
                                        r, kill = -1.0, "SL"
                                        break
                                    if w["l"] <= tgt:
                                        r, kill = (entry - tgt) / risk, "TP"
                                        break
                                if r is None:
                                    r = (entry - cur[-1]["c"]) / risk
                                trades.append(dict(day=dl[di], side="S", entry=round(entry, 2),
                                                   sl=round(sl, 2), tp=round(tgt, 2), r=round(r, 3),
                                                   zone=round(zc, 2), kill=kill))
                                done.add((round(z_hi, 2), di, "S"))
                                n_today += 1
    n = len(trades)
    if n == 0:
        return dict(label=label, n=0)
    rs = [t["r"] for t in trades]
    wins = [r for r in rs if r > 0]
    sr = sum(rs)
    kills = defaultdict(int)
    for t in trades:
        kills[t["kill"]] += 1
    return dict(
        label=label, n=n, win=round(100.0 * len(wins) / n, 1),
        sum_r=round(sr, 1), avg_r=round(sr / n, 3),
        L=dict(n=len([t for t in trades if t["side"] == "L"]),
               sum_r=round(sum(t["r"] for t in trades if t["side"] == "L"), 1)),
        S=dict(n=len([t for t in trades if t["side"] == "S"]),
               sum_r=round(sum(t["r"] for t in trades if t["side"] == "S"), 1)),
        kills=dict(kills),
        top4_share=round(100.0 * sum(sorted(rs, reverse=True)[:4]) / sr, 1) if sr > 0 else None,
        worst5=sorted(rs)[:5], best5=sorted(rs, reverse=True)[:5],
        months=len({t["day"][:7] for t in trades}),
        trades=trades,
    )


def show(tag, r):
    if r["n"] == 0:
        print(f"{tag}: 0 trades")
        return
    print(f"{tag}: n={r['n']} win {r['win']}% sumR {r['sum_r']:+.1f} avgR {r['avg_r']:+.3f} "
          f"L {r['L']['n']}t {r['L']['sum_r']:+.1f} S {r['S']['n']}t {r['S']['sum_r']:+.1f} "
          f"kills {r['kills']} months {r['months']} top4 {r['top4_share']}")


if __name__ == "__main__":
    REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    D = os.path.join(REPO, "harness", "data")
    mode = sys.argv[1] if len(sys.argv) > 1 else "base"
    if mode == "base":
        res = {}
        for path, lab in [(os.path.join(D, "spy_60d_5m.csv"), "60d"),
                          (os.path.join(D, "spy_4y_5m.csv"), "4y"),
                          (os.path.join(D, "spy_10y_5m.csv"), "10y")]:
            if os.path.exists(path):
                res[lab] = run(load_bars(path), lab)
                show(lab, res[lab])
        json.dump(res, open("/tmp/exp266_scan.json", "w"), indent=1)
        print("staged /tmp/exp266_scan.json")
    else:
        bars4 = load_bars(os.path.join(D, "spy_4y_5m.csv"))
        bars10 = load_bars(os.path.join(D, "spy_10y_5m.csv"))
        res = {}
        for surge, buf, away in itertools.product([1.2, 1.5, 2.0], [0.1, 0.25], [0.0, 0.25]):
            key = f"s{surge}_b{buf}_a{away}"
            r4 = run(bars4, f"4y:{key}", surge, buf, away)
            r10 = run(bars10, f"10y:{key}", surge, buf, away)
            res[key] = {"4y": {k: v for k, v in r4.items() if k != "trades"},
                        "10y": {k: v for k, v in r10.items() if k != "trades"}}
            show(f"4y:{key}", r4)
            show(f"10y:{key}", r10)
        json.dump(res, open("/tmp/exp266_sweep.json", "w"), indent=1)
        print("staged /tmp/exp266_sweep.json")
