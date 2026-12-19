"""EXP360 — live-paper forward validation: daily record extractor.

tradebot_live.log (ENTRY/EXIT/SKIPPED/errors) + Alpaca paper account API se
roz ka ledger: entries/exits/fills/slippage (fill vs premium), PnL, halts,
positions. Output: harness/data/live_paper/live_record_<date>.json (staged +
commit — 3-layer rule live data pe). Bot ko touch nahi karta, read-only.

Usage: source /tmp/alpaca.env (ya env me keys) phir:
    python3 harness/exp360_live_record.py [--date YYYY-MM-DD] [--log /tmp/tradebot_live.log]
"""
import argparse
import glob
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone

import requests

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(REPO, "harness", "data", "live_paper")

ENTRY_RE = re.compile(r"ENTRY BUY (\w+) contract=(\S+) qty=(\d+) premium=([\d.]+)")
EXIT_RE = re.compile(
    r"EXIT (\S+) (\w+) reason=(\S+) qty=(\d+) entry=([\d.]+) exit=([\d.]+) pnl=(-?[\d.]+) daily_pnl=(-?[\d.]+)")
SKIP_RE = re.compile(r"SKIPPED (entry halted=(\S+)|premium=([\d.]+) qty=(\d+))")
ERR_RE = re.compile(r"(ERROR|Traceback|runner error)")
CLOSED_RE = re.compile(r"market closed, idle")
STATE_RE = re.compile(r"(restored state from|persisted state)")

def parse_log(path, date):
    entries, exits, skips, errs = [], [], [], 0
    closed_polls = 0
    if not os.path.exists(path):
        return entries, exits, skips, errs, closed_polls, False
    for line in open(path, errors="replace"):
        if date and not line.startswith(date):
            continue
        if m := ENTRY_RE.search(line):
            entries.append({"contract": m.group(2), "qty": int(m.group(3)), "premium": float(m.group(4))})
        elif m := EXIT_RE.search(line):
            exits.append({"contract": m.group(1), "reason": m.group(3), "qty": int(m.group(4)),
                          "entry": float(m.group(5)), "exit": float(m.group(6)),
                          "pnl": float(m.group(7)), "daily_pnl": float(m.group(8))})
        elif SKIP_RE.search(line):
            skips.append(line.split("SKIPPED")[1].strip())
        elif ERR_RE.search(line):
            errs += 1
        elif CLOSED_RE.search(line):
            closed_polls += 1
    return entries, exits, skips, errs, closed_polls, True

def account_snapshot():
    base = "https://paper-api.alpaca.markets/v2"
    kid, sk = os.environ.get("ALPACA_KEY_ID", ""), os.environ.get("ALPACA_SECRET_KEY", "")
    if not kid or not sk:
        return {"error": "keys env me nahi (source /tmp/alpaca.env)"}
    h = {"APCA-API-KEY-ID": kid, "APCA-API-SECRET-KEY": sk}
    out = {}
    try:
        a = requests.get(f"{base}/account", headers=h, timeout=10).json()
        out["account"] = {k: a.get(k) for k in
                          ("status", "cash", "portfolio_value", "buying_power", "trading_blocked")}
        out["positions"] = requests.get(f"{base}/positions", headers=h, timeout=10).json()
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        orders = requests.get(f"{base}/orders", headers=h, timeout=10,
                              params={"status": "all", "after": f"{today}T00:00:00Z", "limit": 100}).json()
        out["orders_today"] = [{k: o.get(k) for k in
                                ("symbol", "qty", "side", "type", "status", "filled_avg_price",
                                 "filled_qty", "created_at")} for o in orders]
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    ap.add_argument("--log", default="/tmp/tradebot_live.log")
    args = ap.parse_args()

    entries, exits, skips, errs, closed, log_found = parse_log(args.log, args.date)
    rec = {
        "date": args.date,
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "log_found": log_found,
        "entries": entries,
        "exits": exits,
        "skipped": skips,
        "error_lines": errs,
        "market_closed_polls": closed,
        "account": account_snapshot(),
    }
    rec["pnl_from_exits"] = round(sum(e["pnl"] for e in exits), 2)
    rec["n_entries"] = len(entries)
    rec["n_exits"] = len(exits)

    os.makedirs(OUTDIR, exist_ok=True)
    out = os.path.join(OUTDIR, f"live_record_{args.date}.json")
    json.dump(rec, open(out, "w"), indent=1)
    print(f"record -> {out}")
    print(f"entries={rec['n_entries']} exits={rec['n_exits']} pnl={rec['pnl_from_exits']} "
          f"errors={errs} closed_polls={closed} account={rec['account'].get('error') or rec['account'].get('account', {}).get('status')}")
    if exits:
        print("=== EXITS ===")
        for e in exits:
            print(f"  {e['contract']} {e['reason']} qty={e['qty']} entry={e['entry']} exit={e['exit']} pnl={e['pnl']}")
    if entries and not exits:
        print("=== OPEN ENTRIES (no exit yet) ===")
        for e in entries:
            print(f"  {e['contract']} qty={e['qty']} premium={e['premium']}")

if __name__ == "__main__":
    main()
