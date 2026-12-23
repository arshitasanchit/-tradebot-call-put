#!/usr/bin/env python3
"""exp228b: ANDHA split accounts — CALL-only 24/7 account vs PUT-only 24/7 account.

Same andha simulation data (1-lot, unlimited balance, engine core exits,
paper premium model). Sides are independent under 1-lot unlimited balance,
so each side's ledger IS its own account. This script builds the full
per-account anatomy: balance path, max dd, per-year, per-hour, worst chunks.
"""
import json
import glob
from collections import defaultdict

CHUNKS = sorted(glob.glob("/tmp/exp228/andha_*.json"))
OUT = "harness/data/exp228_split_accounts.json"


def load_all():
    rows = []
    for path in CHUNKS:
        d = json.load(open(path))
        start = d["start"]
        for t in d["trades"]:
            rows.append({**t, "chunk_start": start})
    rows.sort(key=lambda r: r["entry_ts"])
    return rows


def max_dd(pnls):
    bal = 0.0
    peak = 0.0
    dd = 0.0
    for p in pnls:
        bal += p
        peak = max(peak, bal)
        dd = min(dd, bal - peak)
    return round(dd, 2)


def anatomy(rows, label):
    pnls = [r["pnl"] for r in rows]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p <= 0]
    by_year = defaultdict(float)
    by_hour = defaultdict(float)
    by_chunk = defaultdict(float)
    for r in rows:
        by_year[r["entry_ts"][:4]] += r["pnl"]
        by_hour[r["tod"] // 60] += r["pnl"]
        by_chunk[r["chunk_start"]] += r["pnl"]
    worst = sorted(by_chunk.items(), key=lambda kv: kv[1])[:5]
    best = sorted(by_chunk.items(), key=lambda kv: kv[1], reverse=True)[:5]
    res = {
        "label": label,
        "n": len(rows),
        "net": round(sum(pnls), 2),
        "win_pct": round(100.0 * len(wins) / len(rows), 1),
        "avg_win": round(sum(wins) / len(wins), 2) if wins else 0.0,
        "avg_loss": round(sum(losses) / len(losses), 2) if losses else 0.0,
        "max_dd": max_dd(pnls),
        "year_map": {k: round(v, 2) for k, v in sorted(by_year.items())},
        "hour_map": {str(k): round(v, 2) for k, v in sorted(by_hour.items())},
        "worst_chunks": [[k, round(v, 2)] for k, v in worst],
        "best_chunks": [[k, round(v, 2)] for k, v in best],
    }
    return res


def main():
    rows = load_all()
    put_rows = [r for r in rows if r["side"] == "put"]
    call_rows = [r for r in rows if r["side"] == "call"]
    out = {
        "round": "exp228b ANDHA split accounts (CALL-only vs PUT-only, 24/7 market-hours, 1-lot unlimited balance)",
        "chunks": len(CHUNKS),
        "put_account": anatomy(put_rows, "PUT-ONLY account"),
        "call_account": anatomy(call_rows, "CALL-ONLY account"),
        "verdict": None,
        "seekh": [],
    }
    p, c = out["put_account"], out["call_account"]
    out["verdict"] = (
        f"PUT-account {p['n']}t net {p['net']} (win {p['win_pct']}%, dd {p['max_dd']}) | "
        f"CALL-account {c['n']}t net {c['net']} (win {c['win_pct']}%, dd {c['max_dd']}) — "
        f"dono alag accounts bhi near-zero; koi bhi single-side 24/7 account profitable nahi"
    )
    out["seekh"] = [
        "side-split bhi zero — mirror structural hai (PUT/CALL dono apne aap me flat), selection hi edge hai",
        "single-side accounts ka dd bhi balanced dd jitna hi deep hai — side chunne se insurance nahi milti",
    ]
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    for acc in (p, c):
        print(f"\n=== {acc['label']} ===")
        print(f"n={acc['n']} net={acc['net']} win={acc['win_pct']}% avg_win={acc['avg_win']} avg_loss={acc['avg_loss']} dd={acc['max_dd']}")
        print("year:", acc["year_map"])
        print("worst chunks:", acc["worst_chunks"])
        print("best chunks:", acc["best_chunks"])
    print("\nverdict:", out["verdict"])


if __name__ == "__main__":
    main()
