#!/usr/bin/env python3
"""exp279: external repo test — Jakeschincariol/day-trader-skill ORB claim.

Exact rule set (from trader-entry/SKILL.md + trader-exit/SKILL.md):
  OR        = first 15 min of session (9:30, 9:35, 9:40 5m bars, ET)
  trigger   = first 5m bar after OR that CLOSES above OR high (close-time 9:45..15:30)
  side      = LONG only (repo is long-only)
  stop      = OR midpoint (floor to cent), or OR low (variant)
  target    = entry + R * risk, R in {1 (reel), 2 (repo default)}
  refuse    = risk < 0.05% of entry (their own rule)
  flat      = by 15:55 ET (early close days: by 12:55, entries until 12:30)
  same-bar  = stop checked first (conservative)
  one trade per day max (first close above; "one trigger per setup per day")

Data: /tmp/era163_XXX.csv = 120 chunks of SPY 5-minute bars, 10 years.
"""
import csv, glob, json, os, sys
from datetime import datetime, timedelta, timezone

CHUNKS = sorted(glob.glob("/tmp/era163_*.csv"))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp279_orb.json")

def dst_offset_utc(d):
    """ET offset from UTC for a UTC datetime d (US rule, valid 2007+)."""
    year = d.year
    def nth_sun(month, n):
        d0 = datetime(year, month, 1, tzinfo=timezone.utc)
        return d0 + timedelta(days=(6 - d0.weekday()) % 7 + 7 * (n - 1))
    start = nth_sun(3, 2) + timedelta(hours=2)   # 2nd Sun Mar 02:00 UTC
    end = nth_sun(11, 1) + timedelta(hours=6)    # 1st Sun Nov 06:00 UTC (EDT->EST 02:00 EDT)
    return -4 if start <= d < end else -5

def et_parts(ts):
    d = datetime.fromisoformat(ts)
    off = dst_offset_utc(d)
    local = d + timedelta(hours=off)
    return local, off

def minutes_of(local):
    return local.hour * 60 + local.minute

def run_arm(bars_by_day, stop_kind, R):
    trades = []
    for day, bars in bars_by_day.items():
        # session bars: 9:30..15:55 ET regular hours (early close detection below)
        sess = [b for b in bars if 9 * 60 + 30 <= minutes_of(b["local"]) <= 15 * 60 + 55]
        if len(sess) < 10:
            continue
        early = minutes_of(sess[-1]["local"]) <= 13 * 60  # last bar by 13:00 => early close
        entry_cutoff = 12 * 60 + 30 if early else 15 * 60 + 30
        flat_minute = 12 * 60 + 55 if early else 15 * 60 + 55
        or_bars = [b for b in sess if minutes_of(b["local"]) in (9 * 60 + 30, 9 * 60 + 35, 9 * 60 + 40)]
        if len(or_bars) < 3:
            continue
        or_hi = max(b["high"] for b in or_bars)
        or_lo = min(b["low"] for b in or_bars)
        stop = (or_hi + or_lo) / 2.0 if stop_kind == "mid" else or_lo
        stop = int(stop * 100) / 100.0  # long stop rounds down to cent
        # trigger: first completed bar after OR closing above or_hi
        trig = None
        for b in sess:
            m = minutes_of(b["local"])
            if m < 9 * 60 + 45:
                continue
            if m > entry_cutoff:
                break
            if b["close"] > or_hi:
                trig = b
                break
        if trig is None:
            continue
        entry = trig["close"]
        risk = entry - stop
        if risk <= 0 or risk / entry < 0.0005:  # their refuse rule: risk < 0.05%
            continue
        target = round((entry + R * risk) * 100) / 100.0
        # walk forward from the bar AFTER the trigger bar
        after = [b for b in sess if b["local"] > trig["local"] and minutes_of(b["local"]) <= flat_minute]
        exit_price, exit_reason, n_bars = None, None, 0
        for b in after:
            n_bars += 1
            if b["open"] <= stop:
                exit_price, exit_reason = b["open"], "stop_gap"
                break
            if b["low"] <= stop:
                exit_price, exit_reason = stop, "stop"
                break
            if b["open"] >= target:
                exit_price, exit_reason = b["open"], "target_gap"
                break
            if b["high"] >= target:
                exit_price, exit_reason = target, "target"
                break
        if exit_price is None:
            if after:
                exit_price, exit_reason = after[-1]["close"], "flat"
            else:
                exit_price, exit_reason = entry, "no_bars"
        pnl_pct = (exit_price - entry) / entry * 100.0
        trades.append({
            "date": day, "tod": minutes_of(trig["local"]), "entry": entry,
            "stop": stop, "target": target, "exit": exit_price, "reason": exit_reason,
            "bars": n_bars, "risk_pct": risk / entry * 100.0, "pnl_pct": pnl_pct,
            "R": pnl_pct / (risk / entry * 100.0),
        })
    return trades

def summarize(trades):
    n = len(trades)
    tot = sum(t["pnl_pct"] for t in trades)
    wins = sum(1 for t in trades if t["pnl_pct"] > 0)
    return {"n": n, "total_pct": round(tot, 2), "avg_pct": round(tot / n, 4) if n else 0.0,
            "win_pct": round(100.0 * wins / n, 1) if n else 0.0}

def main():
    bars_by_day = {}
    for path in CHUNKS:
        with open(path) as f:
            for row in csv.DictReader(f):
                local, _ = et_parts(row["timestamp"])
                day = local.strftime("%Y-%m-%d")
                bars_by_day.setdefault(day, []).append({
                    "local": local, "open": float(row["open"]), "high": float(row["high"]),
                    "low": float(row["low"]), "close": float(row["close"]),
                })
    days = sorted(bars_by_day)
    arms = {}
    for stop_kind, R, name in [("mid", 1.0, "orb_mid_1R"), ("mid", 2.0, "orb_mid_2R"), ("low", 1.0, "orb_low_1R")]:
        tr = run_arm(bars_by_day, stop_kind, R)
        tr.sort(key=lambda t: t["date"])
        per_year = {}
        for t in tr:
            y = t["date"][:4]
            per_year.setdefault(y, []).append(t)
        pre = [t for t in tr if t["date"] < "2022-01-01"]
        post = [t for t in tr if t["date"] >= "2022-01-01"]
        arms[name] = {
            "summary": summarize(tr),
            "pre_era": summarize(pre),
            "post_era": summarize(post),
            "per_year": {y: summarize(v) for y, v in sorted(per_year.items())},
            "reasons": {r: sum(1 for t in tr if t["reason"] == r) for r in set(t["reason"] for t in tr)},
            "trades_sample": tr[:5],
        }
    out = {
        "exp": "exp279", "repo": "Jakeschincariol/day-trader-skill",
        "claim": "ORB long: 15m opening-range breakout, first 5m close above OR high, stop=OR-mid, target=1R/2R, flat 15:55",
        "data": {"chunks": len(CHUNKS), "sessions": len(days), "first": days[0], "last": days[-1]},
        "arms": arms,
        "filters": {
            "spot_edge_floor_pct": 0.3,
            "notes": "spot-level test; premium translation only if spot edge survives; pre-registered 3 arms only",
        },
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    for name, a in arms.items():
        s = a["summary"]
        print(f"{name}: n={s['n']} total={s['total_pct']}% avg={s['avg_pct']}%/t win={s['win_pct']}% "
              f"pre={a['pre_era']['total_pct']} post={a['post_era']['total_pct']}")
        print("  per_year:", {y: v["total_pct"] for y, v in a["per_year"].items()})
        print("  reasons:", a["reasons"])
    print("sessions:", len(days), "days", days[0], "->", days[-1])
    print("staged ->", OUT)

if __name__ == "__main__":
    main()
