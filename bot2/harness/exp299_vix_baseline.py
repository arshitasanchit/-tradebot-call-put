"""exp299b — K5-J7 (Kaufman b10, Connors VIX RSI2 p859) causal daily-context
baseline for the exp189 worker (H8-baseline pattern).

Per SPY session date d, stores the flag inputs available BEFORE that session:
  rsi2  = Wilder RSI(2) of VIX closes up to the LAST VIX session strictly
          before d (prev-day close; no same-day leakage)
  ma_ok = SPY daily close (last close strictly before d) > 200d SMA of prior
          closes (Connors Screen-1 trend filter)
Output: harness/data/vix_rsi2_baseline.json.gz  {date: {"rsi2": x, "ma_ok": b}}
"""
import bisect
import csv
import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "data", "vix_rsi2_baseline.json.gz")


def load_daily():
    days = {}
    with open(os.path.join(DATA, "spy_10y_5m.csv")) as f:
        for r in csv.DictReader(f):
            d = r["timestamp"][:10]
            days[d] = float(r["close"])
    return sorted(days.items())


def load_vix():
    out = []
    with open(os.path.join(DATA, "fred_vixcls.csv")) as f:
        for r in csv.DictReader(f):
            try:
                out.append((r["observation_date"], float(r["VIXCLS"])))
            except (ValueError, KeyError):
                pass
    out.sort()
    return out


def rsi2_series(vals):
    """Wilder RSI(2) for each index (None until warmup)."""
    n = 2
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


def main():
    spy = load_daily()
    vix = load_vix()
    vdates = [d for d, _ in vix]
    vcloses = [c for _, c in vix]
    vrsi = rsi2_series(vcloses)
    spy_closes = [c for _, c in spy]
    ma_ok = [False] * len(spy)
    for i in range(200, len(spy)):
        ma = sum(spy_closes[i - 200:i]) / 200.0
        ma_ok[i] = spy_closes[i - 1] > ma
    out = {}
    for i, (d, _) in enumerate(spy):
        j = bisect.bisect_left(vdates, d) - 1
        r = vrsi[j] if j >= 0 else None
        if r is not None:
            out[d] = {"rsi2": round(r, 2), "ma_ok": bool(ma_ok[i])}
    with gzip.open(OUT, "wt") as f:
        json.dump(out, f)
    hi = sum(1 for v in out.values() if v["rsi2"] > 90.0 and v["ma_ok"])
    print("wrote", OUT, len(out), "days; vixrsi2>90&ma_ok:", hi)


if __name__ == "__main__":
    main()
