"""exp300 — J7 SETU BRIDGE C: standalone swing book (Connors VIX-RSI2 rule,
Kaufman p859) — the vehicle the engine-verify said the edge actually lives in.

Rule (all causal, close-to-close):
  entry day t: VIX RSI2(t) > 90  AND  SPY close(t) > SMA200(t)  -> buy SPY close(t)
  exit day u:  first u > t with VIX RSI2(u) < 65                 -> sell close(u)
  max hold H days (forced exit).
Costs: 1 bp/side (SPY shares) -> 2 bps round trip, subtracted from every trade.
Sensitivity grid: entry 90/80, exit 65/50, maxhold 5/10.

Honest verdict bar (SETU bridge for a NEW vehicle, bake-bar analog):
  n>=10 | net>0 after costs | both-era positive | OOS(last 30%) positive |
  no monster trade >40% of net | exposure-adjusted edge vs SPY drift.
Output: harness/data/exp300_swing_book_results.json
"""
import bisect
import csv
import gzip
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "data", "exp300_swing_book_results.json")
COST_BPS = 2.0


def load_spy():
    days = {}
    with open(os.path.join(DATA, "spy_10y_5m.csv")) as f:
        for r in csv.DictReader(f):
            days[r["timestamp"][:10]] = float(r["close"])
    return sorted(days.items())


def load_vix():
    out = []
    with open(os.path.join(DATA, "fred_vixcls.csv")) as f:
        for r in csv.DictReader(f):
            try:
                out.append((r["observation_date"], float(r["VIXCLS"])))
            except (ValueError, KeyError):
                pass
    return sorted(out)


def rsi_series(vals, n):
    out = [None] * len(vals)
    if len(vals) < n + 1:
        return out
    ag = al = 0.0
    for i in range(1, n + 1):
        ch = vals[i] - vals[i - 1]
        ag += max(ch, 0.0)
        al += max(-ch, 0.0)
    ag /= n
    al /= n
    for i in range(n, len(vals)):
        if i > n:
            ch = vals[i] - vals[i - 1]
            ag = (ag * (n - 1) + max(ch, 0.0)) / n
            al = (al * (n - 1) + max(-ch, 0.0)) / n
        rs = ag / al if al > 1e-12 else 100.0
        out[i] = 100.0 - 100.0 / (1.0 + rs)
    return out


def run_rule(spy_dates, spy_c, vrsi, ma200, vdates, entry_th, exit_th, maxhold):
    n = len(spy_dates)
    trades = []
    i = 210
    while i < n:
        j = bisect.bisect_left(vdates, spy_dates[i])
        r = vrsi[j - 1] if j >= 1 else None
        ma = ma200[i]
        if r is not None and r > entry_th and ma is not None and spy_c[i] > ma:
            u = i + 1
            while u < n and u - i < maxhold:
                k = bisect.bisect_left(vdates, spy_dates[u])
                r2 = vrsi[k - 1] if k >= 1 else None
                if r2 is not None and r2 < exit_th:
                    break
                u += 1
            u = min(u, n - 1)
            pnl = (spy_c[u] / spy_c[i] - 1.0) * 10000.0 - COST_BPS
            trades.append({"entry": spy_dates[i], "exit": spy_dates[u],
                           "hold": u - i, "bps": round(pnl, 1)})
            i = u + 1
        else:
            i += 1
    return trades


def summarize(trades, label):
    if not trades:
        return {"label": label, "n": 0}
    bps = [t["bps"] for t in trades]
    tot = sum(bps)
    eq, peak, mdd = 0.0, 0.0, 0.0
    for b in bps:
        eq += b
        peak = max(peak, eq)
        mdd = min(mdd, eq - peak)
    pre = [t for t in trades if t["entry"] < "2022-01-01"]
    post = [t for t in trades if t["entry"] >= "2022-01-01"]
    oos = [t for t in trades if t["entry"] >= "2024-08-01"]
    years = {}
    for t in trades:
        years.setdefault(t["entry"][:4], []).append(t["bps"])
    worst = min(bps)
    monster_share = round(100.0 * max(0.0, max(bps)) / tot, 1) if tot > 0 else None
    return {
        "label": label, "n": len(trades),
        "net_bps": round(tot, 1), "avg_bps": round(tot / len(bps), 1),
        "win_pct": round(100.0 * sum(1 for b in bps if b > 0) / len(bps), 1),
        "max_dd_bps": round(mdd, 1), "worst_trade_bps": round(worst, 1),
        "avg_hold_d": round(sum(t["hold"] for t in trades) / len(trades), 1),
        "pre2022": {"n": len(pre), "net_bps": round(sum(t["bps"] for t in pre), 1)},
        "post2022": {"n": len(post), "net_bps": round(sum(t["bps"] for t in post), 1)},
        "oos_last30pct_from_2024-08": {"n": len(oos), "net_bps": round(sum(t["bps"] for t in oos), 1)},
        "year_buckets": {y: {"n": len(v), "net_bps": round(sum(v), 1)} for y, v in sorted(years.items())},
        "monster_trade_share_pct": monster_share,
        "trades": trades,
    }


def main():
    spy = load_spy()
    vix = load_vix()
    sd = [d for d, _ in spy]
    sc = [c for _, c in spy]
    vd = [d for d, _ in vix]
    vc = [c for _, c in vix]
    ma200 = [None] * len(spy)
    for i in range(200, len(spy)):
        ma200[i] = sum(sc[i - 200:i]) / 200.0
    vrsi = rsi_series(vc, 2)

    variants = {}
    for eth in (90.0, 80.0):
        for xth in (65.0, 50.0):
            for mh in (5, 10):
                key = "e%02d_x%02d_h%d" % (eth, xth, mh)
                variants[key] = summarize(run_rule(sd, sc, vrsi, ma200, vd, eth, xth, mh), key)

    base = variants["e90_x65_h10"]
    n = len(sd)
    idx0 = sd.index(base["trades"][0]["entry"]) if base.get("trades") else 0
    exposure_days = sum(t["hold"] for t in base.get("trades", []))
    bh_bps = (sc[n - 1] / sc[idx0] - 1.0) * 10000.0
    beta_check = {
        "spy_buyhold_bps_full_window": round(bh_bps, 1),
        "swing_net_bps": base.get("net_bps"),
        "exposure_days": exposure_days,
        "exposure_pct_of_window": round(100.0 * exposure_days / (n - idx0), 1),
        "spy_drift_on_exposure_days_bps": round(bh_bps * exposure_days / (n - idx0), 1),
    }
    beta_check["edge_vs_drift_bps"] = (round(base["net_bps"] - beta_check["spy_drift_on_exposure_days_bps"], 1)
                                       if base.get("net_bps") is not None else None)

    out = {"meta": {"rule": "Connors VIX RSI2 (Kaufman p859): entry VIXRSI2>th & SPY>SMA200 at close; "
                            "exit VIXRSI2<xth at close; max hold H; costs 2bps RT",
                    "data": "SPY daily (spy_10y_5m agg) %s..%s (%d days) + VIXCLS" % (sd[0], sd[-1], n),
                    "causal": "RSI2/MA use closes up to decision day; entry at that close"},
           "variants": variants, "beta_check_e90_x65_h10": beta_check}
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", OUT)
    for k, v in variants.items():
        if v.get("n"):
            print("%-12s n=%-3d net %8.1f avg %6.1f WR %5.1f dd %8.1f pre %8.1f post %8.1f oos %7.1f monster%% %s"
                  % (k, v["n"], v["net_bps"], v["avg_bps"], v["win_pct"], v["max_dd_bps"],
                     v["pre2022"]["net_bps"], v["post2022"]["net_bps"],
                     v["oos_last30pct_from_2024-08"]["net_bps"], v["monster_trade_share_pct"]))
        else:
            print(k, "n=0")
    print("beta_check:", json.dumps(beta_check))


if __name__ == "__main__":
    main()
