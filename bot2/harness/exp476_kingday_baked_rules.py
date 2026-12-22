#!/usr/bin/env python3
"""exp476: King-Day-only replication of the exp454 baked rule set.

Universe: BANKNIFTY 2023 committed 1-minute options and spot data. King days use
 exp442_variants.king_day (Thursday through 2023-09-05, Wednesday afterward).
Rules: BREAKOUT KING with max-3, SW-0.5 swing, and the existing 7k/15k sizing
 tiers. Buy-only, full costs, sequential bar-close exits, no look-ahead.
"""
import argparse
import glob
import json
import os
import re
import sys
from collections import defaultdict

import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(BASE))
sys.path.insert(0, BASE)
import exp442_variants as V

OPT_DIR = os.path.join(BASE, "data", "india_options_2023")
SPOT_FILE = os.path.join(REPO, "harness", "data", "india_1min", "BANKNIFTY_1min_2023.csv")
OUTD = os.path.join(BASE, "data")
PREFIX = "exp476_kingday_baked_rules"
TICK_RE = re.compile(r"BANKNIFTY(\d+)(CE|PE)$")


def king_dates():
    return [
        d.strftime("%Y-%m-%d")
        for d in pd.date_range("2023-01-01", "2023-12-31")
        if V.king_day("BANKNIFTY", d.strftime("%Y-%m-%d"))
    ]


def load_spot():
    df = pd.read_csv(SPOT_FILE, usecols=["Timestamp", "Close"])
    df["date"] = df["Timestamp"].astype(str).str[:10]
    df["hm"] = df["Timestamp"].astype(str).str[11:16]
    return {
        date: dict(zip(group["hm"], group["Close"].astype(float)))
        for date, group in df.groupby("date")
    }


def load_chain(day):
    extracted = day["Ticker"].str.extract(TICK_RE)
    day = day.copy()
    day["strike"] = pd.to_numeric(extracted[0], errors="coerce")
    day["cp"] = extracted[1]
    day["hm"] = day["Time"].astype(str).str.slice(0, 5)
    day = day.dropna(subset=["strike", "cp", "hm"])
    day = day[(day["hm"] >= "09:15") & (day["hm"] <= "15:30")]
    chain = {"CE": {}, "PE": {}}
    for row in day.itertuples(index=False):
        if row.cp not in chain:
            continue
        chain[row.cp].setdefault(row.hm, {})[float(row.strike)] = float(row.Close)
    return chain


def premium(chain, side, strike, hm):
    return chain[side].get(hm, {}).get(strike)


def minutes(hm):
    return int(hm[:2]) * 60 + int(hm[3:5])


def shift(hm, delta):
    value = minutes(hm) + delta
    return f"{value // 60:02d}:{value % 60:02d}"


def before(hms, target):
    return next((hm for hm in reversed(hms) if hm <= target), None)


def after(hms, target):
    return next((hm for hm in hms if hm > target), None)


def sequential_exit(chain, side, strike, entry_time, entry_premium, hms):
    for hm in hms:
        if hm <= entry_time or hm > "15:25":
            continue
        value = premium(chain, side, strike, hm)
        if value is None:
            continue
        if value >= entry_premium * 2:
            return hm, value, "target_2x"
        if value <= entry_premium:
            return hm, value, "cost_to_cost"
    candidates = [
        hm for hm in hms
        if entry_time < hm <= "15:25" and premium(chain, side, strike, hm) is not None
    ]
    if not candidates:
        return None
    hm = candidates[-1]
    return hm, premium(chain, side, strike, hm), "eod_15:25"


def make_trade(date, system, side, strike, entry_time, entry_premium,
               exit_time, exit_premium, exit_reason, contract_lot):
    entry_premium = round(float(entry_premium), 4)
    exit_premium = round(float(exit_premium), 4)
    quantity = int(contract_lot)
    gross = round((exit_premium - entry_premium) * quantity, 2)
    cost = round(float(V.cost(entry_premium, exit_premium, quantity)), 2)
    return {
        "date": date,
        "instrument": "BANKNIFTY",
        "system": system,
        "side": side,
        "strike": float(strike),
        "entry_time": entry_time,
        "entry_premium": entry_premium,
        "exit_time": exit_time,
        "exit_premium": exit_premium,
        "exit_reason": exit_reason,
        "contract_lot": int(contract_lot),
        "lots": 1,
        "quantity": quantity,
        "gross": gross,
        "cost": cost,
        "net": round(gross - cost, 2),
        "source": "committed_banknifty_2023_1min",
    }


def breakout_day(spot, chain, contract_lot, date):
    hms = sorted(spot)
    ce_strikes = sorted(chain["CE"].get("09:20", {}))
    if len(hms) < 100 or not ce_strikes:
        return []
    trades = []
    cursor = "09:50"
    first_box = True
    while len(trades) < 3:
        if first_box:
            box_start, box_end = "09:15", "09:45"
            start = "09:50"
        else:
            box_end = cursor if cursor in spot else before(hms, cursor)
            if box_end is None:
                break
            box_start = before(hms, shift(box_end, -30)) or box_end
            start = after(hms, cursor)
        first_box = False
        if start is None or start > "14:30" or box_end < box_start:
            break
        segment = [spot[hm] for hm in hms if box_start <= hm <= box_end]
        if not segment:
            break
        box_high, box_low = max(segment), min(segment)
        five = [hm for hm in hms if start <= hm <= "14:30"]
        signal = None
        for i in range(4, len(five)):
            window = five[i - 4:i + 1]
            closes = [spot.get(hm) for hm in window]
            if any(value is None for value in closes):
                continue
            if closes[-1] > box_high and closes[-2] <= box_high:
                signal = ("CE", window[-1], closes[-1])
                break
            if closes[-1] < box_low and closes[-2] >= box_low:
                signal = ("PE", window[-1], closes[-1])
                break
        if signal is None:
            break
        side, entry_time, signal_spot = signal
        strike = min(ce_strikes, key=lambda value: abs(value - signal_spot))
        entry = premium(chain, side, strike, entry_time)
        if entry is None or entry <= 0:
            cursor = entry_time
            continue
        exit_result = sequential_exit(chain, side, strike, entry_time, entry, hms)
        if exit_result is None:
            cursor = entry_time
            continue
        exit_time, exit_premium, exit_reason = exit_result
        trades.append(make_trade(
            date, "BREAKOUT", side, strike, entry_time, entry,
            exit_time, exit_premium, exit_reason, contract_lot,
        ))
        cursor = exit_time
    return trades


def swing_day(spot, chain, contract_lot, date):
    hms = sorted(spot)
    ce_strikes = sorted(chain["CE"].get("09:20", {}))
    if len(hms) < 100 or not ce_strikes:
        return []
    trades = []
    cursor = "09:50"
    while len(trades) < 15 and cursor <= "15:15":
        reference_end = before(hms, cursor)
        if reference_end is None:
            break
        window = [hm for hm in hms if "09:15" <= hm <= reference_end]
        if len(window) < 6:
            break
        last30 = [hm for hm in window if minutes(reference_end) - minutes(hm) <= 30]
        if not last30:
            break
        rolling_high = max(spot[hm] for hm in last30)
        rolling_low = min(spot[hm] for hm in last30)
        signal = None
        for hm in [hm for hm in hms if cursor <= hm <= "15:15"]:
            value = spot[hm]
            if value <= rolling_high * 0.995:
                signal = ("CE", hm, value)
                break
            if value >= rolling_low * 1.005:
                signal = ("PE", hm, value)
                break
        if signal is None:
            break
        side, entry_time, signal_spot = signal
        strike = min(ce_strikes, key=lambda value: abs(value - signal_spot))
        entry = premium(chain, side, strike, entry_time)
        if entry is None or entry <= 0:
            cursor = shift(entry_time, 5)
            continue
        exit_result = sequential_exit(chain, side, strike, entry_time, entry, hms)
        if exit_result is None:
            cursor = shift(entry_time, 5)
            continue
        exit_time, exit_premium, exit_reason = exit_result
        trades.append(make_trade(
            date, "SW-0.5", side, strike, entry_time, entry,
            exit_time, exit_premium, exit_reason, contract_lot,
        ))
        cursor = after(hms, exit_time)
        if cursor is None:
            break
    return trades


def process_day(date, day, spot_day):
    chain = load_chain(day)
    if len(spot_day) < 100 or not chain["CE"].get("09:20") or not chain["PE"].get("09:20"):
        return "nodata", []
    contract_lot = V.lot_size("BANKNIFTY", date)
    trades = breakout_day(spot_day, chain, contract_lot, date)
    trades += swing_day(spot_day, chain, contract_lot, date)
    return "ok", trades


def read_entries(path):
    entries = {}
    if not os.path.exists(path):
        return entries
    with open(path) as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                entries[entry["key"]] = entry
            except Exception:
                continue
    return entries


def append_entry(path, entry):
    with open(path, "a") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


def metric_frame(rows):
    frame = pd.DataFrame(rows)
    if frame.empty:
        return pd.DataFrame(columns=["date", "net"])
    if "net" not in frame.columns:
        frame["net"] = frame["rs"]
    return frame


def metrics(rows, processed_days):
    frame = metric_frame(rows)
    if frame.empty:
        return {
            "trades": 0,
            "total_net": 0.0,
            "win_rate_pct": 0.0,
            "active_days": 0,
            "per_active_day": 0.0,
            "per_processed_king_day": 0.0,
            "win_days_pct_active": 0.0,
            "win_days_pct_processed": 0.0,
            "worst_day": 0.0,
            "max_drawdown": 0.0,
        }
    daily = frame.groupby("date")["net"].sum().sort_index()
    equity = pd.concat(
        [pd.Series([0.0]), daily.reset_index(drop=True)], ignore_index=True
    ).cumsum()
    total = float(frame["net"].sum())
    return {
        "trades": int(len(frame)),
        "total_net": round(total, 2),
        "win_rate_pct": round(float((frame["net"] > 0).mean() * 100), 2),
        "active_days": int(len(daily)),
        "per_active_day": round(total / len(daily), 2),
        "per_processed_king_day": round(total / processed_days, 2) if processed_days else 0.0,
        "win_days_pct_active": round(float((daily > 0).mean() * 100), 2),
        "win_days_pct_processed": round(float((daily > 0).sum() / processed_days * 100), 2) if processed_days else 0.0,
        "worst_day": round(float(daily.min()), 2),
        "max_drawdown": round(float((equity.cummax() - equity).max()), 2),
    }


def scale_rows(rows, lots):
    scaled = []
    for row in rows:
        item = dict(row)
        quantity = int(row["contract_lot"]) * int(lots)
        entry = float(row["entry_premium"])
        exit_ = float(row["exit_premium"])
        gross = round((exit_ - entry) * quantity, 2)
        cost = round(float(V.cost(entry, exit_, quantity)), 2)
        item.update({
            "lots": int(lots),
            "quantity": quantity,
            "gross": gross,
            "cost": cost,
            "net": round(gross - cost, 2),
        })
        scaled.append(item)
    return scaled


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path) as handle:
        return [json.loads(line) for line in handle if line.strip()]


def legacy_breakout_max3(rows, valid_dates):
    by_day = defaultdict(list)
    for row in rows:
        if row.get("inst") == "BANKNIFTY" and row.get("date") in valid_dates:
            by_day[row["key"]].append(row)
    selected = []
    for trades in by_day.values():
        selected.extend(sorted(trades, key=lambda row: row["et"])[:3])
    return selected


def comparison_rows(combo_rows, valid_dates):
    if not valid_dates:
        return {}
    denominator = len(valid_dates)
    valid_list = sorted(valid_dates)
    exact = {
        label: metrics([row for row in rows if row["date"] in valid_dates], denominator)
        for label, rows in combo_rows.items()
    }
    old_path = os.path.join(OUTD, "exp475_kingday_banknifty_2023_trades.jsonl")
    old_rows = [row for row in read_jsonl(old_path) if row.get("date") in valid_dates]
    breakout_path = os.path.join(OUTD, "exp450_trades.jsonl")
    legacy_breakout = legacy_breakout_max3(read_jsonl(breakout_path), valid_dates)
    swing_path = os.path.join(OUTD, "exp453_trades.jsonl")
    legacy_swing = [
        row for row in read_jsonl(swing_path)
        if row.get("exp") == "SW-0.5" and row.get("inst") == "BANKNIFTY"
        and row.get("date") in valid_dates
    ]
    return {
        "valid_days": denominator,
        "dates": valid_list,
        "exact_baked_7k_combo": exact["capital_7000"],
        "exact_baked_15k_combo": exact["capital_15000"],
        "exp475_variant_same_days": metrics(old_rows, denominator),
        "legacy_breakout_max3_same_days": metrics(legacy_breakout, denominator),
        "legacy_swing_SW05_same_days": metrics(legacy_swing, denominator),
    }


def write_outputs(outdir, entries, scheduled_dates, final):
    os.makedirs(outdir, exist_ok=True)
    ordered = sorted(entries.values(), key=lambda entry: entry["date"])
    rows = [trade for entry in ordered for trade in entry.get("trades", [])]
    trades_path = os.path.join(outdir, PREFIX + "_trades.jsonl")
    with open(trades_path, "w") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    processed_days = len(scheduled_dates) if final else len(ordered)
    valid_dates = {entry["date"] for entry in ordered if entry.get("status") == "ok"}
    errors = [entry for entry in ordered if str(entry.get("status", "")).startswith("error")]
    breakout = [row for row in rows if row["system"] == "BREAKOUT"]
    swing = [row for row in rows if row["system"] == "SW-0.5"]
    configurations = {}
    combo_rows = {}
    for label, breakout_lots in (("capital_7000", 1), ("capital_15000", 3)):
        breakout_scaled = scale_rows(breakout, breakout_lots)
        swing_scaled = scale_rows(swing, 1)
        combo = breakout_scaled + swing_scaled
        combo_rows[label] = combo
        configurations[label] = {
            "BREAKOUT": metrics(breakout_scaled, processed_days),
            "SW-0.5": metrics(swing_scaled, processed_days),
            "COMBO": metrics(combo, processed_days),
        }
    result = {
        "status": "SCAN_ONLY_NOT_BAKE_ELIGIBLE",
        "instrument": "BANKNIFTY",
        "year": 2023,
        "rule_source": "exp454-BAKE; BREAKOUT/MAX-3 exp450b; SW-0.5 exp453; bot2/BOT2_MASTER.md BAKED RULES",
        "rule_set": {
            "calendar": "exp442_variants.king_day: Thursday through 2023-09-05, Wednesday afterward",
            "breakout": "09:15-09:45 initial box; previous-30-min re-entry box; max 3; ATM-at-signal; window 09:50-14:30",
            "swing": "SW-0.5 rolling-30-min high/low; cap 15; strict 1 lot; entries through 15:15",
            "exits": "sequential bar-close first-hit: 2x target, C2C, then 15:25",
            "sizing": "capital_7000: breakout 1 lot + swing 1 lot; capital_15000: breakout 3 lots + swing 1 lot",
            "costs": "buy-only; V.cost full costs; no overnight",
        },
        "data_sources": {
            "options": "bot2/harness/data/india_options_2023",
            "spot": "harness/data/india_1min/BANKNIFTY_1min_2023.csv",
            "calendar": "exp442_variants.king_day (code-derived)",
        },
        "scheduled_king_days": len(scheduled_dates),
        "processed_king_days": processed_days,
        "valid_king_days": len(valid_dates),
        "nodata_king_days": sum(entry.get("status") == "nodata" for entry in ordered),
        "errors": errors,
        "caveats": [
            "Only committed BANKNIFTY 2023 data; original baked evidence covers Kaggle 2020-2024 NIFTY+BANKNIFTY, so this is not a 10y verification.",
            "Three scheduled King Days have no committed options rows and are marked nodata.",
            "X4 exits are sequential bar-close first-hit; legacy independent target/C2C searches are not used because they can look ahead.",
            "Swing rolling high/low uses bars before the signal and entries stop at 15:15; no same-bar or overnight look-ahead.",
            "MAX-3 applies to BREAKOUT; SW-0.5 retains its separate original cap-15 and strict 1-lot rule.",
            "Exact bar-close premiums; no slippage or market-impact model.",
            "Multi-lot scaling uses V.cost with quantity=contract_lot*lots; brokerage remains per leg in the existing cost model.",
            "Sizing tiers are the existing exp454 table, not a new optimization.",
            "Legacy comparison rows are historical ledger aggregations, not causal reruns; they are shown only to explain differences.",
            "SCAN_ONLY_NOT_BAKE_ELIGIBLE: no new bake or live-deployment claim.",
        ],
        "components": {
            "BREAKOUT_1LOT": metrics(breakout, processed_days),
            "SW-0.5_1LOT": metrics(swing, processed_days),
        },
        "configurations": configurations,
    }
    if final:
        result["comparison_same_valid_days"] = comparison_rows(combo_rows, valid_dates)
    path = os.path.join(outdir, PREFIX + "_results.json")
    with open(path, "w") as handle:
        json.dump(result, handle, indent=2, default=float)
    print(json.dumps({
        "processed": processed_days,
        "valid": len(valid_dates),
        "nodata": result["nodata_king_days"],
        "configurations": {
            label: values["COMBO"] for label, values in configurations.items()
        },
    }, indent=2, default=float))
    print("SAVED", path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--output-dir", default=OUTD)
    args = parser.parse_args()
    outdir = os.path.abspath(args.output_dir)
    os.makedirs(outdir, exist_ok=True)
    progress_path = os.path.join(outdir, PREFIX + "_progress.jsonl")
    entries = read_entries(progress_path)
    done = {entry["date"] for entry in entries.values()}
    scheduled = king_dates()
    scheduled_set = set(scheduled)
    spot = load_spot()
    ran = 0
    stop = False
    for path in sorted(glob.glob(os.path.join(OPT_DIR, "banknifty_options_2023_*.csv.gz"))):
        frame = pd.read_csv(path, usecols=["Date", "Ticker", "Time", "Close", "CP"])
        frame["Date"] = frame["Date"].astype(str)
        frame = frame[frame["Date"].isin(scheduled_set)]
        for date, day in frame.groupby("Date", sort=True):
            if date in done:
                continue
            try:
                status, trades = process_day(date, day, spot.get(date, {}))
            except Exception as exc:
                status = f"error:{str(exc)[:120]}"
                trades = []
            entry = {
                "key": f"BANKNIFTY|{date}",
                "date": date,
                "status": status,
                "trades": trades,
            }
            append_entry(progress_path, entry)
            entries[entry["key"]] = entry
            done.add(date)
            ran += 1
            print(date, status, "trades", len(trades), flush=True)
            if args.limit and ran >= args.limit:
                stop = True
                break
        if stop:
            break
    if not stop:
        for date in scheduled:
            if date in done:
                continue
            entry = {
                "key": f"BANKNIFTY|{date}",
                "date": date,
                "status": "nodata",
                "trades": [],
            }
            append_entry(progress_path, entry)
            entries[entry["key"]] = entry
            done.add(date)
    write_outputs(outdir, entries, scheduled, final=not stop)


if __name__ == "__main__":
    main()
