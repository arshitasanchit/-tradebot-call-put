"""exp345a: validate the real-mark lens (sigma_eff BS marks) against REAL intraday
quotes — optionsDX free sample (2020-03-06, 5-min snapshots 09:30-12:00, full chain
with bid/ask/IV, 38 expiries). COVID panic day = stress test.

Findings (see exp318_verdicts.json exp345):
  - model ATM premium +32% overpriced vs real mid (median ratio 1.319)
  - real ATM spread median $0.08 (mean $0.09, max $0.29) -> exp344 slip $0.05 was optimistic
Run: python3 harness/exp345_odx_validate.py
"""
import csv, json, math, statistics, gzip, os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SAMPLE = os.path.join(REPO, "harness", "data", "odx_sample_20200306.csv.gz")

curve = json.load(open(os.path.join(REPO, "harness", "data", "spy_prem_curve.json")))
G = curve["g"]
FEATS = json.load(gzip.open(os.path.join(REPO, "harness", "data", "spy_opt_feats.json.gz")))

DAY = "2020-03-06"
PREV = "2020-03-05"
strad_prev = FEATS[PREV]["strad"] / 100.0


def bs_atm(S, T, sig, is_call=True):
    if T <= 0 or sig <= 0:
        return 0.0
    N = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
    d1 = 0.5 * sig * math.sqrt(T)
    d2 = d1 - sig * math.sqrt(T)
    return S * N(d1) - S * N(d2) if is_call else S * N(-d2) - S * N(-d1)


def fnum(x):
    x = (x or "").strip()
    return float(x) if x else None


def main():
    snaps = {}
    with gzip.open(SAMPLE, "rt") as f:
        for row in csv.DictReader(f):
            if row["EXPIRE_DATE"] != DAY:
                continue
            snaps.setdefault(row["QUOTE_READTIME"], []).append(row)

    rows = []
    for t in sorted(snaps):
        hh, mm = map(int, t.split()[1].split(":"))
        m_left = 16 * 60 - (hh * 60 + mm)
        snap = snaps[t]
        S = float(snap[0]["UNDERLYING_LAST"])
        best = min(snap, key=lambda r: abs(float(r["STRIKE"]) - S))
        K = float(best["STRIKE"])
        c_bid, c_ask, p_bid, p_ask = (fnum(best["C_BID"]), fnum(best["C_ASK"]),
                                      fnum(best["P_BID"]), fnum(best["P_ASK"]))
        c_mid = (c_bid + c_ask) / 2 if (c_bid is not None and c_ask) else None
        p_mid = (p_bid + p_ask) / 2 if (p_bid is not None and p_ask) else None
        mi = max(1, min(390, m_left))
        gm = float(G.get(str(mi), 0.0604))
        model_prem = gm * strad_prev * S
        T = m_left / 98280.0
        sig_eff = gm * strad_prev / (0.3989 * math.sqrt(T)) if T > 0 else 0.0
        bs_mark = bs_atm(S, T, sig_eff, True)
        iv = fnum(best["P_IV"]) if K < S else fnum(best["C_IV"])
        c_sp = (c_ask - c_bid) if (c_bid is not None and c_ask) else None
        p_sp = (p_ask - p_bid) if (p_bid is not None and p_ask) else None
        rows.append(dict(time=t.split()[1], m_left=m_left, S=S, K=K,
                         model_prem=round(model_prem, 4),
                         real_call_mid=c_mid, real_put_mid=p_mid,
                         sig_eff=round(sig_eff, 4), bs_mark=round(bs_mark, 4),
                         real_otm_iv=iv, call_spread=c_sp, put_spread=p_sp))

    rats = [r["model_prem"] / r["real_call_mid"] for r in rows
            if r["real_call_mid"] and r["real_call_mid"] > 0.05]
    spreads = [r[c] for r in rows for c in ("call_spread", "put_spread") if r[c] is not None]
    summary = dict(
        day=DAY, snapshots=len(rows),
        model_over_real_median=round(statistics.median(rats), 3),
        model_over_real_n=len(rats),
        atm_spread_median=round(statistics.median(spreads), 3),
        atm_spread_mean=round(statistics.mean(spreads), 3),
        atm_spread_max=round(max(spreads), 3),
        verdict="model ATM premium OVERPRICED vs real mid; real ATM spread >> $0.05 slip used in exp344",
    )
    json.dump(dict(summary=summary, rows=rows),
              open(os.path.join(REPO, "harness", "data", "exp345a_odx_validation.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))
    print("sample rows:")
    for r in rows[:5]:
        print(r)
    print("...")


if __name__ == "__main__":
    main()
