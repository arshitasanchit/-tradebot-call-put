#!/usr/bin/env python3
"""exp475: BANKNIFTY 2023 King Day breakout scan using committed 1-min premiums.

Rules: data-derived expiry calendar, fixed ATM strike at 09:20, morning breakout,
max 3 trades/day, 2x target or cost-to-cost or 15:25 exit, buy-only, full costs.
One-year scan only: not bake-eligible without 4y/10y and independent-source proof.
"""
import argparse
import glob
import json
import os
import re
import sys

import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(BASE))
sys.path.insert(0, BASE)
import exp442_variants as V

OPT_DIR = os.path.join(BASE, "data", "india_options_2023")
SPOT_FILE = os.path.join(REPO, "harness", "data", "india_1min", "BANKNIFTY_1min_2023.csv")
CAL_FILE = os.path.join(BASE, "data", "exp436_expiry_days", "exp436_expiry_days_BANKNIFTY.csv")
TICK_RE = re.compile(r"BANKNIFTY(\d+)(CE|PE)$")


def king_dates():
    df = pd.read_csv(CAL_FILE, usecols=["date"])
    dates = pd.to_datetime(df["date"], errors="coerce").dropna()
    return set(dates[dates.dt.year == 2023].dt.strftime("%Y-%m-%d"))


def load_spot():
    df = pd.read_csv(SPOT_FILE, usecols=["Timestamp", "Close"])
    df["date"] = df["Timestamp"].str[:10]
    df["hm"] = df["Timestamp"].str[11:16]
    return {date: dict(zip(g["hm"], g["Close"].astype(float))) for date, g in df.groupby("date")}


def load_chain(day):
    extracted = day["Ticker"].str.extract(TICK_RE)
    day = day.copy()
    day["strike"] = pd.to_numeric(extracted[0], errors="coerce")
    day["cp"] = extracted[1]
    day["hm"] = day["Time"].str.slice(0, 5)
    day = day.dropna(subset=["strike", "cp", "hm"])
    chain = {"CE": {}, "PE": {}}
    for row in day.itertuples(index=False):
        if row.cp not in chain:
            continue
        chain[row.cp].setdefault(row.hm, {})[float(row.strike)] = float(row.Close)
    return chain


def px(chain, side, strike, hm):
    return chain[side].get(hm, {}).get(strike)


def before(hms, target):
    return next((h for h in reversed(hms) if h <= target), None)


def next_bar(hms, target):
    return next((h for h in hms if h > target), None)


def spot_value(spot, hm):
    if hm in spot:
        return spot[hm]
    previous = before(sorted(spot), hm)
    return spot.get(previous) if previous else None


def strikes_at(chain, side, hm):
    return chain[side].get(hm, {})


def breakout_day(spot, chain, lot, date):
    hms = sorted(spot)
    if len(hms) < 100:
        return []
    spot_0920 = spot_value(spot, "09:20")
    strikes = strikes_at(chain, "CE", "09:20")
    if spot_0920 is None or not strikes:
        return []
    k0 = min(strikes, key=lambda s: abs(s - spot_0920))
    trades = []
    cursor = "09:50"
    attempted = False
    while len(trades) < 3:
        start = next_bar(hms, cursor) if attempted else "09:50"
        if trades:
            box_end = cursor
            box_start = before(hms, (pd.Timestamp(f"2000-01-01 {cursor}") - pd.Timedelta(minutes=30)).strftime("%H:%M")) or "09:15"
        else:
            box_start, box_end = "09:15", "09:45"
        attempted = True
        if start is None or start > "11:30":
            break
        segment = [spot[h] for h in hms if box_start <= h <= box_end and h in spot]
        if not segment:
            break
        box_high, box_low = max(segment), min(segment)
        five = [h for h in hms if start <= h <= "11:30"]
        signal = None
        for i in range(4, len(five)):
            window = five[i - 4:i + 1]
            closes = [spot.get(h) for h in window]
            if any(v is None for v in closes):
                continue
            if closes[-1] > box_high and closes[-2] <= box_high:
                signal = ("CE", window[-1])
                break
            if closes[-1] < box_low and closes[-2] >= box_low:
                signal = ("PE", window[-1])
                break
        if signal is None:
            break
        side, entry_time = signal
        entry = px(chain, side, k0, entry_time)
        if entry is None or entry <= 0:
            cursor = entry_time
            continue
        exit_time = exit_premium = exit_reason = None
        for hm in [h for h in hms if entry_time < h <= "15:25"]:
            premium = px(chain, side, k0, hm)
            if premium is None:
                continue
            if premium >= entry * 2:
                exit_time, exit_premium, exit_reason = hm, premium, "target_2x"
                break
            if premium <= entry:
                exit_time, exit_premium, exit_reason = hm, premium, "cost_to_cost"
                break
        if exit_time is None:
            candidates = [h for h in hms if entry_time < h <= "15:25"]
            for hm in reversed(candidates):
                premium = px(chain, side, k0, hm)
                if premium is not None:
                    exit_time, exit_premium, exit_reason = hm, premium, "eod_15:25"
                    break
        if exit_time is None or exit_premium is None or exit_premium < 0:
            cursor = entry_time
            continue
        gross = (exit_premium - entry) * lot
        cost = V.cost(entry, exit_premium, lot)
        trades.append({
            "date": date,
            "instrument": "BANKNIFTY",
            "side": side,
            "strike": float(k0),
            "entry_time": entry_time,
            "entry_premium": round(float(entry), 4),
            "exit_time": exit_time,
            "exit_premium": round(float(exit_premium), 4),
            "exit_reason": exit_reason,
            "lot": int(lot),
            "gross": round(float(gross), 2),
            "cost": round(float(cost), 2),
            "net": round(float(gross - cost), 2),
            "source": "committed_banknifty_2023_1min",
        })
        cursor = exit_time
    return trades


def metrics(df, processed_days=None):
    if df.empty:
        return {"trades": 0, "total_net": 0.0, "win_rate_pct": 0.0, "active_days": 0,
                "per_active_day": 0.0, "worst_day": 0.0}
    if processed_days is None:
        processed_days = df["date"].nunique()
    daily = df.groupby("date")["net"].sum()
    return {
        "trades": int(len(df)),
        "total_net": round(float(df["net"].sum()), 2),
        "win_rate_pct": round(float((df["net"] > 0).mean() * 100), 2),
        "active_days": int(len(daily)),
        "per_active_day": round(float(df["net"].sum() / len(daily)), 2),
        "per_processed_king_day": round(float(df["net"].sum() / processed_days), 2) if processed_days else 0.0,
        "win_days_pct": round(float((daily > 0).mean() * 100), 2),
        "worst_day": round(float(daily.min()), 2),
    }


def write_results(outdir, processed_days, errors):
    status_by_key = {}
    progress_path = os.path.join(outdir, "exp475_kingday_banknifty_2023_progress.jsonl")
    if os.path.exists(progress_path):
        with open(progress_path) as fh:
            for line in fh:
                try:
                    entry = json.loads(line)
                    status_by_key[entry["key"]] = entry.get("status", "")
                except Exception:
                    pass
    valid_days = sum(status == "ok" for status in status_by_key.values())
    nodata_days = sum(status == "nodata" for status in status_by_key.values())
    trades_path = os.path.join(outdir, "exp475_kingday_banknifty_2023_trades.jsonl")
    rows = []
    if os.path.exists(trades_path):
        with open(trades_path) as fh:
            rows = [json.loads(line) for line in fh if line.strip()]
    df = pd.DataFrame(rows)
    result = {
        "status": "SCAN_ONLY_NOT_BAKE_ELIGIBLE",
        "instrument": "BANKNIFTY",
        "year": 2023,
        "data_sources": {
            "options": "bot2/harness/data/india_options_2023",
            "spot": "harness/data/india_1min/BANKNIFTY_1min_2023.csv",
            "calendar": "bot2/harness/data/exp436_expiry_days/exp436_expiry_days_BANKNIFTY.csv",
        },
        "processed_king_days": int(processed_days),
        "valid_king_days": int(valid_days),
        "nodata_king_days": int(nodata_days),
        "overall": metrics(df, processed_days),
        "errors": errors,
        "caveats": [
            "One-year 2023 bull-year scan only; not a 4y/10y bake.",
            "Entry and exit use exact bar-close premiums; no slippage or market-impact model.",
            "Exits are sequential bar-close first-hit (target/C2C/EOD); no future-target look-ahead.",
            "Fixed ATM strike selected at 09:20; max 3 morning trades; buy-only; one date-wise lot per trade.",
            "win_days_pct uses active days; per_processed_king_day uses all processed expiry days.",
            "Expiry dates come from committed exp436 BANKNIFTY calendar; historical weekday conventions vary.",
            "4y chunk audit and independent-source replication are PENDING-EXTERNAL.",
        ],
    }
    result["overall"]["per_valid_king_day"] = round(float(df["net"].sum() / valid_days), 2) if valid_days and not df.empty else 0.0
    if not df.empty:
        daily = df.groupby("date")["net"].sum().sort_index()
        equity = pd.concat([pd.Series([0.0]), daily.reset_index(drop=True)]).reset_index(drop=True).cumsum()
        result["overall"]["max_drawdown"] = round(float((equity.cummax() - equity).max()), 2)
        processed_dates = set(status_by_key) or set(df["date"])
        result["direction_split"] = {
            side: metrics(group, len(processed_dates)) for side, group in df.groupby("side")
        }
        result["era_split"] = {
            "pre_2023_09_06": metrics(
                df[df["date"] < "2023-09-06"],
                sum(date < "2023-09-06" for date in processed_dates),
            ),
            "post_2023_09_06": metrics(
                df[df["date"] >= "2023-09-06"],
                sum(date >= "2023-09-06" for date in processed_dates),
            ),
        }
        result["monthly_chunks_not_4y"] = {
            month: metrics(group, sum(date.startswith(month) for date in processed_dates))
            for month, group in df.groupby(df["date"].str[:7])
        }
    path = os.path.join(outdir, "exp475_kingday_banknifty_2023_results.json")
    with open(path, "w") as fh:
        json.dump(result, fh, indent=2, default=float)
    print(json.dumps(result, indent=2, default=float))
    print("SAVED", path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--output-dir", default=os.path.join(BASE, "data"))
    args = parser.parse_args()
    outdir = os.path.abspath(args.output_dir)
    os.makedirs(outdir, exist_ok=True)
    progress_path = os.path.join(outdir, "exp475_kingday_banknifty_2023_progress.jsonl")
    trades_path = os.path.join(outdir, "exp475_kingday_banknifty_2023_trades.jsonl")
    done = set()
    errors = []
    if os.path.exists(progress_path):
        with open(progress_path) as fh:
            for line in fh:
                try:
                    entry = json.loads(line)
                    done.add(entry["key"])
                    if str(entry.get("status", "")).startswith("error"):
                        errors.append(entry)
                except Exception:
                    pass
    dates = king_dates()
    spot = load_spot()
    ran = 0
    stop = False
    for path in sorted(glob.glob(os.path.join(OPT_DIR, "banknifty_options_2023_*.csv.gz"))):
        frame = pd.read_csv(path, usecols=["Date", "Ticker", "Time", "Close", "CP"])
        frame["Date"] = frame["Date"].astype(str)
        frame = frame[frame["Date"].isin(dates)]
        for date, day in frame.groupby("Date", sort=True):
            if date in done:
                continue
            try:
                chain = load_chain(day)
                spot_day = spot.get(date, {})
                if len(spot_day) < 100 or not chain["CE"].get("09:20"):
                    trades = []
                    status = "nodata"
                else:
                    trades = breakout_day(spot_day, chain, V.lot_size("BANKNIFTY", date), date)
                    status = "ok"
            except Exception as exc:
                trades = []
                status = f"error:{str(exc)[:120]}"
                errors.append({"key": date, "status": status})
            with open(trades_path, "a") as fh:
                for trade in trades:
                    fh.write(json.dumps(trade, ensure_ascii=False) + "\n")
            with open(progress_path, "a") as fh:
                fh.write(json.dumps({"key": date, "status": status, "n": len(trades)}) + "\n")
            done.add(date)
            ran += 1
            print(date, status, "trades", len(trades), flush=True)
            if args.limit and ran >= args.limit:
                stop = True
                break
        if stop:
            break
    write_results(outdir, len(done), errors)


if __name__ == "__main__":
    main()
