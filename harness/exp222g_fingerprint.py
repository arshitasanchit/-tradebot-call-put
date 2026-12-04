"""exp222 FINGERPRINT SUITE: dealer-gamma full transparency (available fields se SAB leak).

Operators anonymous, fingerprints public. Ye suite available yfinance fields
(price, IV, volume) se jo bhi 'remote-button' info leak ho sakti hai, nikalta hai:
  1. GEX profile (VOL-proxy) per expiry + net regime
  2. Put/Call volume ratio (flow direction — kon kis taraf jor laga raha hai)
  3. IV skew (put-IV vs call-IV symmetric strikes = fear premium kahan hai)
  4. Max-pain proxy (volume-weighted — jahan sabse zyada option expire hone pe
     bekaar ho jaate = pain zone, dealers ka magnet)
  5. Walls per expiry (top-3 gamma strikes)
  6. Zero-gamma flip per expiry
LIMITATIONS (honest): OI=0 in sandbox (retry scheduled) -> positioning nahi,
sirf aaj ka FLOW. Max-pain volume-weighted proxy hai. Backtest Kaggle-key pending.
"""
import json, math, os, sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGED = os.path.join(REPO, "harness/data/exp222_fingerprint_report.json")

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
    exps = list(t.options)[:6]
    now = datetime.now(timezone.utc)
    report = dict(fetched_utc=now.isoformat(), spot=spot, expiries=exps, per_expiry=[], totals={})

    tot_call_v = tot_put_v = 0
    all_gex = 0.0
    pain_rows = []
    for e in exps:
        ch = t.option_chain(e)
        T = max((datetime.fromisoformat(e + "T16:00:00") - datetime.now()).total_seconds() / (365.0 * 24 * 3600), 1 / (365 * 24))
        strikes = {}
        cv = pv = 0
        by_strike = {}
        for side, df in (("call", ch.calls), ("put", ch.puts)):
            for _, r in df.iterrows():
                iv = float(r.get("impliedVolatility") or 0)
                vol = float(r.get("volume") or 0)
                oi = float(r.get("openInterest") or 0)
                K = float(r["strike"])
                if not (vol > 0) or not (0.7 <= K / spot <= 1.3) or not (iv >= 0.02):
                    continue
                g = bs_gamma(spot, K, T, iv)
                if not math.isfinite(g):
                    continue
                gex = (1 if side == "call" else -1) * g * vol * 100 * spot * spot * 0.01
                d = by_strike.setdefault(round(K, 0), dict(call_gex=0.0, put_gex=0.0, call_v=0.0, put_v=0.0, call_iv={}, put_iv={}))
                d[side + "_gex"] += gex
                d[side + "_v"] += vol
                d[side + "_iv"][K] = iv
                if side == "call":
                    cv += vol
                else:
                    pv += vol
                strikes[K] = True
        if cv + pv == 0:
            continue
        prof = []
        for K, d in sorted(by_strike.items()):
            prof.append(dict(strike=K, net=round(d["call_gex"] + d["put_gex"], 0),
                             call_v=d["call_v"], put_v=d["put_v"],
                             call_iv=round(min(d["call_iv"].values()), 4) if d["call_iv"] else None,
                             put_iv=round(min(d["put_iv"].values()), 4) if d["put_iv"] else None))
        net = round(sum(p["net"] for p in prof), 0)
        walls = sorted(prof, key=lambda p: -abs(p["net"]))[:3]
        flip = None
        cum = 0.0
        for p in sorted([p for p in prof if p["strike"] < spot], key=lambda p: -p["strike"]):
            cum += p["net"]
            if cum < 0:
                flip = p["strike"]
                break
        put_ivs = [p["put_iv"] for p in prof if p["put_iv"] and p["strike"] < spot * 0.99]
        call_ivs = [p["call_iv"] for p in prof if p["call_iv"] and p["strike"] > spot * 1.01]
        skew = round(min(put_ivs) - min(call_ivs), 4) if put_ivs and call_ivs else None
        report["per_expiry"].append(dict(expiry=e, call_vol=cv, put_vol=pv,
                                         pc_ratio=round(pv / max(cv, 1), 2), net_gex=net,
                                         regime="SHORT" if net < 0 else "LONG",
                                         zero_gamma=flip,
                                         walls=[dict(strike=w["strike"], net=w["net"]) for w in walls],
                                         iv_skew_put_minus_call=skew))
        all_gex += net
        tot_call_v += cv
        tot_put_v += pv
        for K in strikes:
            payout = 0.0
            for p in prof:
                w_call = p["call_v"] * max(K - p["strike"], 0)
                w_put = p["put_v"] * max(p["strike"] - K, 0)
                payout += w_call + w_put
            pain_rows.append((K, round(payout, 1)))

    max_pain = min(pain_rows, key=lambda x: x[1])[0] if pain_rows else None
    report["totals"] = dict(net_gex=round(all_gex, 0),
                            regime="SHORT-GAMMA (amplify)" if all_gex < 0 else "LONG-GAMMA (dampen)",
                            call_vol=tot_call_v, put_vol=tot_put_v,
                            pc_ratio=round(tot_put_v / max(tot_call_v, 1), 2),
                            max_pain_strike=max_pain,
                            spot_vs_max_pain=round(spot - max_pain, 2) if max_pain else None,
                            oi_available=False,
                            note="VOL-proxy flow-map (OI=0 sandbox, retry scheduled); max-pain volume-weighted proxy")
    json.dump(report, open(STAGED, "w"), indent=1)
    T = report["totals"]
    print(f"SPOT {spot} | NET GEX {T['net_gex']:+.0f} -> {T['regime']}")
    print(f"PC ratio {T['pc_ratio']} (put-vol {T['put_vol']:.0f} vs call-vol {T['call_vol']:.0f})")
    print(f"MAX PAIN: {T['max_pain_strike']} (spot {T['spot_vs_max_pain']:+.2f} away)")
    for pe in report["per_expiry"]:
        w = ", ".join(f"{x['strike']:.0f}:{x['net']:+.0f}" for x in pe["walls"])
        print(f"  {pe['expiry']}: PC {pe['pc_ratio']} netGEX {pe['net_gex']:+.0f} {pe['regime']} flip {pe['zero_gamma']} skew {pe['iv_skew_put_minus_call']} | walls {w}")
    print("staged:", STAGED, flush=True)


if __name__ == "__main__":
    main()
