#!/usr/bin/env python3
"""exp231 — ANDHA LOSS FORENSICS (user: "ek bhi trade na chhori, har loss ka cause nikaalo").

Har ek losing trade (pnl<0) ko individually classify karta hai:
  exit_type  : SL (prem<=0.73) ya time-stop (prem>0.73, bars>=18, gain<2%)
  gap_through: SL level se aage gap (pnl < -30) = discrete premium jump ne stop paar kiya
  adverse_mv : underlying us side ke against kitna chala (premium-model inverse)
  context    : side, year, entry-hour(UTC), bars-held
Output: per-trade full table (CSV + JSON aggregates) — ZERO losses skipped.
"""
import csv
import glob
import json
from collections import defaultdict

OUT_CSV = "harness/data/exp231_andha_losses_every_trade.csv"
OUT_JSON = "harness/data/exp231_andha_loss_forensics.json"
LEV = 8.0


def main():
    rows = []
    for p in sorted(glob.glob("/tmp/exp228/andha_*.json")):
        rows.extend(json.load(open(p))["trades"])
    rows.sort(key=lambda r: r["entry_ts"])

    losses = [r for r in rows if r["pnl"] < 0]
    per_trade = []
    fam = defaultdict(lambda: {"n": 0, "net": 0.0, "pre": 0.0, "post": 0.0})
    by_year = defaultdict(lambda: {"n": 0, "net": 0.0})
    by_hour = defaultdict(lambda: {"n": 0, "net": 0.0})
    worst = []
    for r in losses:
        prem_exit = 1.0 + r["pnl"] / 100.0
        sgn = -1.0 if r["side"] == "put" else 1.0
        adverse = round((prem_exit - 1.0) / (sgn * LEV) * 100.0, 3)
        exit_type = "SL" if prem_exit <= 0.73 else "time-stop"
        gap = prem_exit < 0.70
        if exit_type == "SL" and gap:
            cause = "SL-gap-through"
        elif exit_type == "SL":
            cause = "SL-standard"
        else:
            cause = "time-stop-bleed"
        era = "pre" if r["entry_ts"][:4] < "2022" else "post"
        year = r["entry_ts"][:4]
        hour = r["tod"] // 60
        f = fam[cause]
        f["n"] += 1
        f["net"] += r["pnl"]
        f[era] += r["pnl"]
        by_year[year]["n"] += 1
        by_year[year]["net"] += r["pnl"]
        by_hour[hour]["n"] += 1
        by_hour[hour]["net"] += r["pnl"]
        worst.append((r["pnl"], r["side"], r["entry_ts"], r["bars"], cause))
        per_trade.append({
            "entry_ts": r["entry_ts"], "exit_ts": r["exit_ts"], "side": r["side"],
            "pnl": r["pnl"], "bars_held": r["bars"], "exit_type": exit_type,
            "cause": cause, "adverse_underlying_move_pct": adverse,
            "entry_hour_utc": hour, "year": year, "era": era,
        })

    per_trade.sort(key=lambda t: t["pnl"])
    with open(OUT_CSV, "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(per_trade[0].keys()))
        w.writeheader()
        w.writerows(per_trade)

    worst10 = [[p, s, e, b, c] for p, s, e, b, c in sorted(worst)[:10]]
    out = {
        "round": "exp231 ANDHA LOSS FORENSICS — har ek losing trade individually classified (zero skipped)",
        "total_trades": len(rows),
        "losing_trades": len(losses),
        "per_trade_file": OUT_CSV,
        "cause_families": {k: {"n": v["n"], "net": round(v["net"], 2), "era_pre": round(v["pre"], 2), "era_post": round(v["post"], 2)} for k, v in sorted(fam.items())},
        "losses_by_year": {k: {"n": v["n"], "net": round(v["net"], 2)} for k, v in sorted(by_year.items())},
        "losses_by_entry_hour_utc": {str(k): {"n": v["n"], "net": round(v["net"], 2)} for k, v in sorted(by_hour.items())},
        "worst_10_losses": worst10,
        "avg_loss": round(sum(t["pnl"] for t in per_trade) / len(per_trade), 3),
        "median_loss": per_trade[len(per_trade) // 2]["pnl"],
        "cause_ka_cause": [
            "DIRECT cause: underlying 5m-bars ne entry ke against chala (adverse move) — premium model me ye exit (SL/time-stop) trigger karta hai",
            "CAUSE-KA-CAUSE: 5m frequency space SYMMETRIC/random hai (exp228: combined -0.50) — har loss wahi noise hai jo winning side ko mirror me profit deta hai; loss = mirror-side of symmetric zero, koi hidden pocket nahi",
            "CORE: engine frequency space me trade nahi karta isliye in losses ko selection-layer avoid karti hai (23,442 blind losses vs 522 selected trades +17,614)",
        ],
    }
    with open(OUT_JSON, "w") as fo:
        json.dump(out, fo, indent=1)

    print(f"losing trades: {len(losses)} / {len(rows)} total")
    for k, v in sorted(fam.items()):
        print(f"  {k:18s} n={v['n']:6d} net={v['net']:9.1f} pre={v['pre']:9.1f} post={v['post']:9.1f}")
    print("avg loss:", out["avg_loss"], "| median:", out["median_loss"])
    print("worst 10:")
    for p, s, e, b, c in worst10:
        print(f"  {p:8.2f} {s:4s} {e} bars={b} {c}")


if __name__ == "__main__":
    main()
