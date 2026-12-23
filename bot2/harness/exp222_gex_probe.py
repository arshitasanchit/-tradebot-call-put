"""exp222 GEX PROBE: dealer-gamma 'remote-button map' — data-unlock #4.

User question: 'remote chalane wale ko dhund sakte hain?' — dealer hedging
rule-based forced flow = sabse exposed operator. yfinance SPY chain (FREE,
no key) -> Black-Scholes gamma x OI -> naive GEX profile per strike +
net GEX + zero-gamma flip estimate + gamma walls.

SCOPE (honest): SNAPSHOT-ONLY (aaj ka dealer map) — backtest ke liye
HISTORICAL chain chahiye (Kaggle key pending). Ye probe pipeline-prove +
live-map hai, 10y study NAHI. Naive convention: dealers short customer
calls (GEX+), long/short puts per SqueezeMetrics-style (put gamma negative).
Delays/regime-flip documented (user point): hedging flow lag variable,
regime flip kar sakta hai — pre-registered backtest plan CHECKPOINT me.
"""
import json, math, os, sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGED_RAW = os.path.join(REPO, "harness/data/exp222_spy_chain_raw.json")
STAGED_GEX = os.path.join(REPO, "harness/data/exp222_gex_profile.json")

import yfinance as yf

R = 0.045
Q = 0.013


def bs_gamma(S, K, T, vol):
    if T <= 0 or vol <= 0 or S <= 0:
        return 0.0
    d1 = (math.log(S / K) + (R - Q + 0.5 * vol * vol) * T) / (vol * math.sqrt(T))
    pdf = math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi)
    return math.exp(-Q * T) * pdf / (S * vol * math.sqrt(T))


def get_spot(t):
    for fn in (lambda: t.fast_info.get("last_price"),
               lambda: t.fast_info.get("lastPrice"),
               lambda: float(t.history(period="5d")["Close"].iloc[-1])):
        try:
            v = fn()
            if v and v > 0:
                return float(v)
        except Exception:
            continue
    raise SystemExit("NO SPOT — yfinance flaky, retry")


def main():
    t = yf.Ticker("SPY")
    spot = get_spot(t)
    exps = list(t.options)[:4]
    rows, raw = [], {"fetched_utc": datetime.now(timezone.utc).isoformat(), "spot": spot, "expiries": {}}
    for e in exps:
        ch = t.option_chain(e)
        T = max((datetime.fromisoformat(e + "T16:00:00") - datetime.now()).total_seconds() / (365.0 * 24 * 3600), 1 / (365 * 24))
        for side, df in (("call", ch.calls), ("put", ch.puts)):
            for _, r in df.iterrows():
                iv = float(r.get("impliedVolatility") or 0)
                oi = float(r.get("openInterest") or 0)
                vol = float(r.get("volume") or 0)
                K = float(r["strike"])
                if not (vol > 0) or not (0.7 <= K / spot <= 1.3) or not (iv >= 0.02):
                    continue
                g = bs_gamma(spot, K, T, iv)
                if not math.isfinite(g):
                    continue
                base = oi if oi > 0 else vol
                gex = (1 if side == "call" else -1) * g * base * 100 * spot * spot * 0.01
                rows.append(dict(expiry=e, side=side, strike=K, iv=iv, oi=oi, volume=vol, gamma=g, gex=gex))
        raw["expiries"][e] = dict(calls=len(ch.calls), puts=len(ch.puts))
    if not rows:
        print("NO DATA — abort", flush=True)
        sys.exit(1)

    by_strike = {}
    for r in rows:
        d = by_strike.setdefault(round(r["strike"], 0), dict(call_gex=0.0, put_gex=0.0))
        d["call_gex" if r["side"] == "call" else "put_gex"] += r["gex"]
    prof = []
    for k, d in sorted(by_strike.items()):
        prof.append(dict(strike=k, call_gex=round(d["call_gex"], 0), put_gex=round(d["put_gex"], 0),
                         net=round(d["call_gex"] + d["put_gex"], 0)))
    net_total = round(sum(p["net"] for p in prof), 0)
    walls = sorted(prof, key=lambda p: abs(p["net"]), reverse=True)[:5]
    above = [p for p in prof if p["strike"] > spot]
    below = sorted([p for p in prof if p["strike"] < spot], key=lambda p: -p["strike"])
    flip = None
    cum = 0.0
    for p in below:
        cum += p["net"]
        if cum < 0:
            flip = p["strike"]
            break
    out = dict(fetched_utc=raw["fetched_utc"], spot=spot, expiries_used=exps,
               contracts=len(rows),
               gex_mode=("OI-GEX" if any(r["oi"] > 0 for r in rows) else
                         "VOL-GEX proxy (yfinance OI=0 in sandbox — OI retry scheduled; "
                         "volume = aaj ka flow, positioning NAHI)"),
               net_gex=net_total,
               net_gex_regime=("LONG-GAMMA (dealers dampen moves)" if net_total > 0
                               else "SHORT-GAMMA (dealers amplify moves)"),
               zero_gamma_below_spot=flip,
               gamma_walls=[dict(strike=w["strike"], net=w["net"]) for w in walls],
               top5_wall_share=round(100 * sum(abs(w["net"]) for w in walls) /
                                     max(sum(abs(p["net"]) for p in prof), 1), 1))
    json.dump(raw, open(STAGED_RAW, "w"))
    json.dump(dict(profile=prof, summary=out), open(STAGED_GEX, "w"))
    print("SPOT:", spot, "| contracts:", len(rows))
    print("NET GEX:", net_total, "->", out["net_gex_regime"])
    print("zero-gamma below spot:", flip)
    print("walls:", [(w["strike"], int(w["net"])) for w in out["gamma_walls"]])
    print("staged:", STAGED_GEX, flush=True)


if __name__ == "__main__":
    main()
