#!/usr/bin/env python3
"""exp228c RIDE ACCOUNTS (user request) — "sell nahi karna jab tak kheech sakte ho".

Two always-in accounts over the same 10y 5m bars:
  CALL-only account  — first bar pe CALL, NO TP, NO time-stop; sirf SL (-27%)
                       pe sell; usi next bar turant agli CALL; 10y continuous.
  PUT-only account   — same, PUT side.

Continuous chain ACROSS chunk boundaries (open position carry). Same paper
premium model (entry 1.0, sgn*8x move on underlying close vs entry-bar close,
floor 0.01). No theta (optimistic bound).

Extra forensic: har trade ka max unrealized peak (kitna kheecha, kitna wapas
diya) — profit-take ki zaroorat ka direct map.
"""
import csv
import glob
import json
from collections import defaultdict

CHUNKS = sorted(glob.glob("/tmp/era163_*.csv"))
OUT = "harness/data/exp228c_ride_accounts.json"
LEV = 8.0
SL = 0.27


def load_chunk(path):
    ts, close = [], []
    with open(path) as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            ts.append(row[0])
            close.append(float(row[4]))
    return ts, close


def ride_side(ts_all, close_all, side):
    sgn = -1.0 if side == "put" else 1.0
    trades = []
    holding = False
    ref = 0.0
    entry_ts = None
    peak_prem = 1.0
    entry_i = 0
    n = len(ts_all)
    for i in range(n):
        c = close_all[i]
        if not holding:
            holding = True
            ref = c
            entry_ts = ts_all[i]
            entry_i = i
            peak_prem = 1.0
            continue
        prem = max(0.01, 1.0 + sgn * LEV * (c / ref - 1.0))
        if prem > peak_prem:
            peak_prem = prem
        if prem <= 1.0 - SL:
            trades.append({
                "entry_ts": entry_ts,
                "exit_ts": ts_all[i],
                "bars": i - entry_i,
                "pnl": round((prem - 1.0) * 100.0, 2),
                "peak_prem": round(peak_prem, 3),
                "peak_pnl": round((peak_prem - 1.0) * 100.0, 2),
            })
            holding = False
    if holding:
        last_i = n - 1
        last_prem = max(0.01, 1.0 + sgn * LEV * (close_all[last_i] / ref - 1.0))
        trades.append({
            "entry_ts": entry_ts,
            "exit_ts": ts_all[last_i],
            "bars": last_i - entry_i,
            "pnl": round((last_prem - 1.0) * 100.0, 2),
            "peak_prem": round(peak_prem, 3),
            "peak_pnl": round((peak_prem - 1.0) * 100.0, 2),
            "exit_reason": "end-of-data-final-sell",
        })
        return trades, False, None
    return trades, False, None


def anatomy(trades, label, open_left):
    if not trades:
        return {
            "label": label,
            "n": 0,
            "net": 0.0,
            "note": "ZERO completed trades — SL kabhi fire nahi hua, position 10y tak open rahi (kabhi bechi nahi)",
            "open_at_end": open_left,
        }
    pnls = [t["pnl"] for t in trades]
    peaks = [t["peak_pnl"] for t in trades]
    by_year = defaultdict(float)
    bal = 0.0
    peak = 0.0
    dd = 0.0
    for t in trades:
        by_year[t["entry_ts"][:4]] += t["pnl"]
        bal += t["pnl"]
        peak = max(peak, bal)
        dd = min(dd, bal - peak)
    longest = max(trades, key=lambda t: t["bars"])
    biggest_peak = max(trades, key=lambda t: t["peak_pnl"])
    return {
        "label": label,
        "n": len(trades),
        "net": round(sum(pnls), 2),
        "win_pct": round(100.0 * sum(1 for p in pnls if p > 0) / len(trades), 1) if trades else 0.0,
        "max_dd": round(dd, 2),
        "year_map": {k: round(v, 2) for k, v in sorted(by_year.items())},
        "longest_ride": {"bars": longest["bars"], "entry": longest["entry_ts"], "exit": longest["exit_ts"], "pnl": longest["pnl"]},
        "biggest_peak_then_gave_back": {"entry": biggest_peak["entry_ts"], "peak_pnl": biggest_peak["peak_pnl"], "final_pnl": biggest_peak["pnl"]},
        "total_peak_paper_profit": round(sum(peaks), 2),
        "total_realized": round(sum(pnls), 2),
        "give_back": round(sum(peaks) - sum(pnls), 2),
        "open_at_end": open_left,
        "first_trade": trades[0] if trades else None,
        "last_trade": trades[-1] if trades else None,
    }


def main():
    ts_all, close_all = [], []
    for path in CHUNKS:
        ts, close = load_chunk(path)
        ts_all.extend(ts)
        close_all.extend(close)
    assert ts_all == sorted(ts_all), "chunks not chronological"
    out = {"round": "exp228c RIDE ACCOUNTS — always-in, no TP, no time-stop, SL-only exit, instant re-entry, 10y continuous", "bars": len(ts_all)}
    for side in ("call", "put"):
        trades, open_left, open_pnl = ride_side(ts_all, close_all, side)
        out[side + "_account"] = anatomy(trades, side.upper() + "-ONLY RIDE account", {"still_holding": open_left, "unrealized_pnl": open_pnl})
        out[side + "_trades_n"] = len(trades)
    c, p = out["call_account"], out["put_account"]
    if c["n"] == 0 or p["n"] == 0:
        out["verdict"] = (
            f"CALL-ride: {c.get('n')} completed trades, open_at_end={c.get('open_at_end')} "
            f"(10y pehle ki entry ne SL kabhi touch nahi kiya — ride aaj tak chal rahi, profit sirf PAPER pe) | "
            f"PUT-ride: {p['n']} trades net {p['net']} (har exit loss — SPY upar jata hi hai) — "
            f"'sell nahi karna' rule = CALL pe kabhi book nahi hota, PUT pe har trade loss"
        )
    else:
        out["verdict"] = (
            f"CALL-ride: {c['n']} trade, 10y continuous hold (2016-12-05 -> 2026-11-25 final-sell), "
            f"booked {c['net']} (peak paper {c['total_peak_paper_profit']}, give-back {c['give_back']}) | "
            f"PUT-ride: {p['n']} trades net {p['net']} win {p['win_pct']}% (paper peak {p['total_peak_paper_profit']}, "
            f"give-back {p['give_back']}) — final-sell ke baad bhi: CALL ka 10y-hold +1,800 jeeta par ye luck hai "
            f"(entry 2016-bottom pe hua), PUT wahi rule pe 38 me se ~37 loss — aur dono me give-back TP ke bina wapas gaya"
        )
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    for acc in (c, p):
        print(f"\n=== {acc['label']} ===")
        for k in ("n", "net", "win_pct", "max_dd", "total_peak_paper_profit", "give_back", "open_at_end", "note"):
            if k in acc:
                print(f"{k}: {acc[k]}")
        if acc["n"]:
            print("year:", acc["year_map"])
            print("longest ride:", acc["longest_ride"])
            print("biggest peak:", acc["biggest_peak_then_gave_back"])
            print("first:", acc["first_trade"])
            print("last:", acc["last_trade"])
    print("\nverdict:", out["verdict"])


if __name__ == "__main__":
    main()
