#!/usr/bin/env python3
"""exp381: HYBRID - bot signal-days pe bot trade, baki din vanilla IC.

Legs (existing, honest rigs):
  Bot leg: exp366 trade-event dump (STRAD1_COMBO = BAKE #56, 397 trades, net 17,057.39)
  IC leg:  exp379 daily_pnl (real 1m premiums, IC 1% OTM $5 wings, 10:00+15:00 entries)

Variants (DSR note: 2 hybrid variants):
  H1 bot_day: bot-day pe sirf bot, baki din IC
  H2 stacked:  har din IC + bot-day pe bot bhi (max capacity)
Baselines recomputed on same date-union window.
Output: harness/data/exp381_hybrid.json
"""
import json
import glob
import os
import statistics as st

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
OUT = os.path.join(REPO, "harness/data/exp381_hybrid.json")

def load_bot():
    pnl = {}
    files = sorted(glob.glob("/tmp/A10Y_OV/x366_STRAD1_COMBO__*.json"))
    for f in files:
        d = json.load(open(f))
        for ts, _, p in d.get("events", []):
            day = ts[:10]
            pnl[day] = pnl.get(day, 0.0) + p
    return pnl

def load_ic():
    d = json.load(open(os.path.join(REPO, "harness/data/exp379_0dte_ic_real.json")))
    return {k: v for k, v in d["daily_pnl"].items()}, d

def stats(series):
    vals = list(series.values())
    eq = 0.0
    peak = 0.0
    dd = 0.0
    for v in vals:
        eq += v
        peak = max(peak, eq)
        dd = min(dd, eq - peak)
    sd = st.pstdev(vals) if len(vals) > 1 else 0
    sh = (st.mean(vals) / sd) * (252 ** 0.5) if sd else 0
    pos_days = sum(1 for v in vals if v > 0)
    return {"net": round(eq, 2), "days": len(vals), "dd": round(dd, 2),
            "sharpe_daily": round(sh, 2), "win_days_pct": round(pos_days / len(vals) * 100, 1)}

def era_table(series):
    eras = {}
    for d, v in series.items():
        eras.setdefault(d[:4], 0.0)
        eras[d[:4]] += v
    return {k: round(v, 2) for k, v in sorted(eras.items())}

def main():
    bot = load_bot()
    ic, ic_meta = load_ic()
    union = sorted(set(bot) | set(ic))
    print(f"bot days={len(bot)} net={sum(bot.values()):.2f} | ic days={len(ic)} net={sum(ic.values()):.2f}", flush=True)

    h1, h2 = {}, {}
    for d in union:
        b = bot.get(d, 0.0)
        i = ic.get(d, 0.0)
        h1[d] = b if d in bot else i
        h2[d] = b + i

    bot_u = {d: v for d, v in bot.items() if d in set(union)}
    ic_u = {d: v for d, v in ic.items() if d in set(union)}

    out = {
        "exp": "exp381 hybrid: bot signal-days bot + baki din vanilla IC",
        "legs": {"bot": {"source": "exp366 STRAD1_COMBO dump", "days": len(bot_u), "net": round(sum(bot_u.values()), 2)},
                 "ic": {"source": "exp379 daily_pnl", "days": len(ic_u), "net": round(sum(ic_u.values()), 2)}},
        "bot_only_same_window": stats(bot_u),
        "ic_only_same_window": stats(ic_u),
        "H1_bot_day_else_ic": stats(h1),
        "H2_stacked_bot_plus_ic": stats(h2),
        "H1_era": era_table(h1),
        "H2_era": era_table(h2),
        "dsr_note": "2 hybrid variants; legs already DSR-caveated in exp366/exp379",
    }
    json.dump(out, open(OUT, "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("bot_only_same_window", "ic_only_same_window",
                                          "H1_bot_day_else_ic", "H2_stacked_bot_plus_ic")}, indent=1), flush=True)
    print("WROTE", OUT, flush=True)

if __name__ == "__main__":
    main()
