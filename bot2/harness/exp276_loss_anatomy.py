"""exp276 — NEW-BASELINE LOSS ANATOMY (loop iteration: user order 'loop till all pass').

BAKE #46 ke baad ka world (bsp1 default, 70t +6,187.57 / 10y +22,620.02) — ab is
naye baseline ke saare losers ka cause-ka-cause. Universe: /tmp/exp274bsp1/bs0_*.json
(= bsp1 th=+1 120-chunk trade logs, 2,927t EXACT == base10_b46).
Ex-ante features: side, pdchg (prev-day SPY chg%), tod, entry-type (m15/fvt/ms/plain),
bars-held, prev-day VIX level (fred_vixcls, causal), VIX prev-chg, dow, month, era.
Method: loss-ledger -> cluster splits (loser-avg vs full-avg base rates) -> coherent
cluster = separator candidate. Ye ANALYSIS pass hai — koi OV key nahi, baseline untouched.
"""
import json, glob, csv, sys, os
from collections import defaultdict
from datetime import datetime, timedelta

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIX_CSV = os.path.join(REPO, "harness", "data", "fred_vixcls.csv")
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/exp276_loss_anatomy.json"


def load_vix():
    m = {}
    with open(VIX_CSV) as f:
        for row in csv.DictReader(f):
            try:
                m[row["observation_date"]] = float(row["VIXCLS"])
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


def vix_chg(vmap, day):
    d = datetime.fromisoformat(day).date()
    v0 = v1 = None
    for k in range(1, 20):
        v = vmap.get((d - timedelta(days=k)).isoformat())
        if v is not None:
            if v1 is None:
                v1 = v
            elif v0 is None:
                v0 = v
                break
    if v0 and v1:
        return 100.0 * (v1 - v0) / v0
    return None


trades = []
for fp in sorted(glob.glob("/tmp/exp274bsp1/bs0_*.json")):
    for t in json.load(open(fp)):
        trades.append(t)
assert len(trades) == 2927, f"universe mismatch {len(trades)}"

vmap = load_vix()
for t in trades:
    dy = t["ts"]
    t["vix"] = prev_vix(vmap, dy)
    t["vixchg"] = vix_chg(vmap, dy)
    d = datetime.fromisoformat(dy)
    t["dow"] = d.weekday()
    t["era"] = "pre" if dy < "2022" else "post"
    et = "plain"
    if t.get("m15"):
        et = "m15"
    elif t.get("fvt"):
        et = "fvt"
    elif t.get("ms"):
        et = "ms"
    t["etype"] = et

losers = [t for t in trades if t["pnl"] < 0]
winners = [t for t in trades if t["pnl"] > 0]
tot = sum(t["pnl"] for t in trades)
loss_sum = sum(t["pnl"] for t in losers)
win_sum = sum(t["pnl"] for t in winners)

out = dict(exp=276, universe="bsp1-th1 (base10_b46) 120-chunk logs",
           n=len(trades), net=round(tot, 2),
           losers=dict(n=len(losers), sum=round(loss_sum, 2), avg=round(loss_sum / len(losers), 2)),
           winners=dict(n=len(winners), sum=round(win_sum, 2), avg=round(win_sum / len(winners), 2)))

print(f"universe n={len(trades)} net {tot:+.2f} | losers n={len(losers)} {loss_sum:+.2f} "
      f"(avg {loss_sum/len(losers):+.2f}) | winners n={len(winners)} {win_sum:+.2f}")

top = sorted(losers, key=lambda t: t["pnl"])[:15]
print("TOP-15 losers:")
for t in top:
    print(f"   {t['ts']} {t['side']:4s} {t['pnl']:+9.2f} tod {t['tod']} {t['etype']:5s} "
          f"pdchg {t['pdchg'] if t['pdchg'] is not None else float('nan'):+.2f} "
          f"vix {t['vix']} vixchg {t['vixchg'] and round(t['vixchg'],1)} bars {t['bars']}")
out["top15_losers"] = [{k: t.get(k) for k in ("ts", "side", "pnl", "tod", "etype", "pdchg", "vix", "vixchg", "bars", "era")} for t in top]

LOSS_AVG = loss_sum / len(losers)


def split(name, key_fn, fmt=str):
    g = defaultdict(list)
    for t in trades:
        g[key_fn(t)].append(t)
    rows = {}
    for kk, v in sorted(g.items(), key=lambda x: str(x[0])):
        ls = [t["pnl"] for t in v if t["pnl"] < 0]
        ws = [t["pnl"] for t in v if t["pnl"] > 0]
        rows[str(kk)] = dict(
            n=len(v), sum=round(sum(t["pnl"] for t in v), 2),
            win=round(100 * len(ws) / len(v), 1),
            loss_n=len(ls), loss_sum=round(sum(ls), 2),
            loss_avg=round(sum(ls) / len(ls), 2) if ls else 0.0,
            loss_avg_z=round((sum(ls) / len(ls) - LOSS_AVG) / max(1.0, abs(LOSS_AVG)), 3) if ls else 0.0,
            pre_n=sum(1 for t in v if t["era"] == "pre"),
            pre_sum=round(sum(t["pnl"] for t in v if t["era"] == "pre"), 2),
            post_sum=round(sum(t["pnl"] for t in v if t["era"] == "post"), 2))
    out[name] = rows
    print(f"-- {name}")
    for kk, s in rows.items():
        flag = " <<<" if s["loss_avg_z"] <= -1.0 and s["loss_n"] >= 8 else ""
        print(f"   {kk:16s} n={s['n']:4d} sum {s['sum']:+9.2f} win {s['win']:5.1f}% "
              f"lossAvg {s['loss_avg']:+7.2f} (z {s['loss_avg_z']:+.2f}) "
              f"era {s['pre_sum']:+8.2f}/{s['post_sum']:+8.2f}{flag}")


def bkt(x, cuts, labels):
    for c, lab in zip(cuts, labels):
        if x is not None and x < c:
            return lab
    return labels[-1] if x is not None else "NA"


split("by_side", lambda t: t["side"])
split("by_etype", lambda t: t["etype"])
split("by_tod", lambda t: bkt(t["tod"], [600, 720, 840, 960], ["<10h", "10-12h", "12-14h", "14-16h", ">16h"]))
split("by_pdchg", lambda t: bkt(t["pdchg"], [-1.0, -0.3, 0.3, 1.0], ["<-1", "-1..-0.3", "-0.3..0.3", "0.3..1", ">=1"]))
split("by_vix", lambda t: bkt(t["vix"], [14, 18, 24, 32], ["<14", "14-18", "18-24", "24-32", ">=32"]))
split("by_vixchg", lambda t: bkt(t["vixchg"], [-5, -2, 2, 5], ["<-5", "-5..-2", "-2..2", "2..5", ">=5"]))
split("by_dow", lambda t: "dow" + str(t["dow"]))
split("by_era", lambda t: t["era"])
split("by_bars", lambda t: bkt(t["bars"], [1, 3, 8, 20], ["0-1", "2-3", "4-8", "9-20", ">20"]))

combos = defaultdict(list)
for t in trades:
    k = (t["side"], bkt(t["vixchg"], [-5, -2, 2, 5], ["<-5", "-5..-2", "-2..2", "2..5", ">=5"]))
    combos[k].append(t)
rows = {}
for kk, v in sorted(combos.items()):
    ls = [t["pnl"] for t in v if t["pnl"] < 0]
    rows["|".join(kk)] = dict(n=len(v), sum=round(sum(t["pnl"] for t in v), 2),
                              loss_n=len(ls), loss_sum=round(sum(ls), 2),
                              loss_avg=round(sum(ls) / len(ls), 2) if ls else 0.0,
                              win=round(100 * (len(v) - len(ls)) / len(v), 1),
                              pre_n=sum(1 for t in v if t["era"] == "pre"))
out["side_x_vixchg"] = rows

json.dump(out, open(OUT, "w"), indent=1)
print("staged", OUT)
