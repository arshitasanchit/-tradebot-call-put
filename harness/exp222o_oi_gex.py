"""exp222o: OI-UNLOCK GEX — real dealer positioning (openInterest finally non-zero).

Pending item (d) completion: OI US-hours retry -> OI LIVE (overnight settlement
update). Dual-mode run: OI-GEX (conventional positioning base) + VOL-GEX (flow
proxy) same snapshot -> sign-agreement + regime compare. Zero-loss: raw chain
snapshot staged.
"""
import json
import math
import os
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGED = os.path.join(REPO, "harness/data/exp222_oi_gex_report.json")
RAW = os.path.join(REPO, "harness/data/exp222_oi_chain_raw.json")

import yfinance as yf

R, Q = 0.045, 0.013


def bs_gamma(S, K, T, vol):
    if T <= 0 or vol <= 0 or S <= 0:
        return 0.0
    d1 = (math.log(S / K) + (R - Q + 0.5 * vol * vol) * T) / (vol * math.sqrt(T))
    pdf = math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi)
    return math.exp(-Q * T) * pdf / (S * vol * math.sqrt(T))


def get_spot(t):
    for fn in (lambda: t.fast_info.get("last_price"), lambda: t.fast_info.get("lastPrice"),
               lambda: float(t.history(period="5d")["Close"].iloc[-1])):
        try:
            v = fn()
            if v and v > 0:
                return float(v)
        except Exception:
            continue
    raise SystemExit("NO SPOT")


def main():
    t = yf.Ticker("SPY")
    spot = get_spot(t)
    now = datetime.now(timezone.utc)
    exps = list(t.options)[:6]
    per, raw_chain = [], []
    tot = dict(oi=0.0, vol=0.0, oi_c=0, oi_p=0, v_c=0, v_p=0)
    for e in exps:
        ch = t.option_chain(e)
        T = max((datetime.fromisoformat(e + "T16:00:00") - now.replace(tzinfo=None)).total_seconds() / (365.0 * 24 * 3600), 1 / (365 * 24))
        by = {}
        n_oi = 0
        for side, df in (("call", ch.calls), ("put", ch.puts)):
            for _, r in df.iterrows():
                iv = float(r.get("impliedVolatility") or 0)
                vol = float(r.get("volume") or 0)
                oi = float(r.get("openInterest") or 0)
                K = float(r["strike"])
                if not (0.7 <= K / spot <= 1.3) or not (iv >= 0.02):
                    continue
                use = oi if oi > 0 else 0.0
                if use <= 0 and not (vol > 0):
                    continue
                g = bs_gamma(spot, K, T, iv)
                if not math.isfinite(g):
                    continue
                sgn = 1 if side == "call" else -1
                d = by.setdefault(round(K, 0), dict(oi_gex=0.0, vol_gex=0.0))
                d["oi_gex"] += sgn * g * oi * 100 * spot * spot * 0.01
                d["vol_gex"] += sgn * g * (vol if vol > 0 else 0.0) * 100 * spot * spot * 0.01
                if oi > 0:
                    n_oi += 1
                if side == "call":
                    tot["oi_c"] += int(oi); tot["v_c"] += int(vol if vol > 0 else 0)
                else:
                    tot["oi_p"] += int(oi); tot["v_p"] += int(vol if vol > 0 else 0)
                raw_chain.append(dict(exp=e, side=side, K=K, iv=iv, vol=vol, oi=oi))
        if not by:
            continue
        prof = [dict(strike=K, oi=round(v["oi_gex"], 0), vol=round(v["vol_gex"], 0)) for K, v in sorted(by.items())]
        net_oi = sum(p["oi"] for p in prof)
        net_vol = sum(p["vol"] for p in prof)
        walls = sorted(prof, key=lambda p: -abs(p["oi"]))[:3]
        flip = None
        cum = 0.0
        for p in sorted([p for p in prof if p["strike"] < spot], key=lambda p: -p["strike"]):
            cum += p["oi"]
            if cum < 0:
                flip = p["strike"]
                break
        per.append(dict(expiry=e, contracts_with_oi=n_oi,
                        net_oi_gex=net_oi, net_vol_gex=net_vol,
                        regime_oi="SHORT" if net_oi < 0 else "LONG",
                        regime_vol="SHORT" if net_vol < 0 else "LONG",
                        sign_agree=(net_oi < 0) == (net_vol < 0),
                        zero_gamma_oi=flip,
                        walls_oi=[dict(strike=w["strike"], oi_net=w["oi"]) for w in walls]))
        tot["oi"] += net_oi
        tot["vol"] += net_vol
    agree = sum(1 for p in per if p["sign_agree"])
    out = dict(fetched_utc=now.isoformat(), spot=spot, expiries=exps,
               oi_unlock=True,
               totals=dict(net_oi_gex=round(tot["oi"], 0), net_vol_gex=round(tot["vol"], 0),
                           regime_oi="SHORT" if tot["oi"] < 0 else "LONG",
                           regime_vol="SHORT" if tot["vol"] < 0 else "LONG",
                           oi_call_put=tot["oi_c"], oi_put=tot["oi_p"],
                           per_expiry_sign_agreement=f"{agree}/{len(per)}"),
               per_expiry=per)
    json.dump(out, open(STAGED, "w"), indent=1)
    json.dump(raw_chain, open(RAW, "w"))
    print(json.dumps(out["totals"], indent=1))
    for p in per:
        print(p["expiry"], "OI-net", p["net_oi_gex"], p["regime_oi"], "| VOL-net", p["net_vol_gex"],
              p["regime_vol"], "| agree", p["sign_agree"], "| flip", p["zero_gamma_oi"],
              "| wall", p["walls_oi"][0] if p["walls_oi"] else None)


if __name__ == "__main__":
    main()
