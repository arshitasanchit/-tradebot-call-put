#!/usr/bin/env python3
"""exp279b: day-trader-skill FULL TEAM-PIPELINE test on SPY 10y 5m bars.

Pipeline (their flow): scanner -> entry -> exit -> timemachine -> budget -> risk.
On SPY single symbol, testable alpha stack = scanner(setups) x entry x exit x timemachine.
(news/analyst/pelosi need external per-day data - N/A here; budget/risk = sizing, axis closed.)

Pre-registered arms (16 total, multiple-testing noted):
  base            orb_mid_1R (reel claim, re-verify)
  volume          orb_mid_1R_vol15  trigger-bar volume >= 1.5x OR-bar avg (their --min-volume-x)
  level           lvl20d_atr15_2R   first 5m close above 20d-close-high level, stop=ATR-1.5, target=2R
  daily gates x5  orb_mid_1R gated by prev-day scanner setup:
                  breakout_20d, bull_flag, reclaim_ma20, oversold, oversold_bounce
  exit grid x4    mid_1.5R, low_2R, atr15_mid_1R, atr15_mid_2R
  timemachine x2  tm_pt (p_target > p_stop), tm_R (avg_R > 0)  [1000 replays, seed 19, window 2,
                  pool = previous 59 full 78-bar sessions, their exact ratio-draw algorithm]
"""
import csv, glob, json, math, os, random, statistics
from datetime import datetime, timedelta, timezone

CHUNKS = sorted(glob.glob("/tmp/era163_*.csv"))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "exp279b_full_pipeline.json")

def dst_offset_utc(d):
    year = d.year
    def nth_sun(month, n):
        d0 = datetime(year, month, 1, tzinfo=timezone.utc)
        return d0 + timedelta(days=(6 - d0.weekday()) % 7 + 7 * (n - 1))
    start = nth_sun(3, 2) + timedelta(hours=2)
    end = nth_sun(11, 1) + timedelta(hours=6)
    return -4 if start <= d < end else -5

def load():
    bars_by_day = {}
    for path in CHUNKS:
        with open(path) as f:
            for row in csv.DictReader(f):
                d = datetime.fromisoformat(row["timestamp"])
                local = d + timedelta(hours=dst_offset_utc(d))
                day = local.strftime("%Y-%m-%d")
                m = local.hour * 60 + local.minute
                if 9 * 60 + 30 <= m <= 15 * 60 + 55:
                    bars_by_day.setdefault(day, []).append({
                        "m": m, "o": float(row["open"]), "h": float(row["high"]),
                        "l": float(row["low"]), "c": float(row["close"]), "v": float(row["volume"]),
                    })
    for day in bars_by_day:
        bars_by_day[day].sort(key=lambda b: b["m"])
    return bars_by_day

def rsi14_wilder(closes, idx):
    if idx < 15:
        return None
    gains = losses = 0.0
    for i in range(idx - 13, idx + 1):
        ch = closes[i] - closes[i - 1]
        gains += max(ch, 0.0); losses += max(-ch, 0.0)
    ag, al = gains / 14.0, losses / 14.0
    for i in range(idx + 1, len(closes)):
        ch = closes[i] - closes[i - 1]
        ag = (ag * 13 + max(ch, 0.0)) / 14.0
        al = (al * 13 + max(-ch, 0.0)) / 14.0
    if al == 0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + ag / al)

def daily_setups(bars_by_day):
    days = sorted(bars_by_day)
    closes = []
    for day in days:
        b = bars_by_day[day][-1]
        closes.append(b["c"])
    flags = {s: {} for s in ("breakout_20d", "bull_flag", "reclaim_ma20", "oversold", "oversold_bounce")}
    rsi_cache = {}
    for i in range(25, len(days)):
        d = days[i]
        y = i - 1  # yesterday (scan runs before today's open)
        if closes[y] > max(closes[y - 20:y]):
            flags["breakout_20d"][d] = True
        if closes[y - 6] / closes[y - 16] - 1 > 0.10 and max(closes[y - 4:y + 1]) / min(closes[y - 4:y + 1]) - 1 < 0.05:
            flags["bull_flag"][d] = True
        ma_prev = statistics.mean(closes[y - 20:y])
        ma_last = statistics.mean(closes[y - 19:y + 1])
        if closes[y - 1] < ma_prev and closes[y] > ma_last:
            flags["reclaim_ma20"][d] = True
        r1 = rsi_cache.get(y) or rsi14_wilder(closes, y)
        rsi_cache[y] = r1
        if r1 is not None and r1 < 30:
            flags["oversold"][d] = True
            if i >= 2:
                r2 = rsi_cache.get(y - 1) or rsi14_wilder(closes, y - 1)
                rsi_cache[y - 1] = r2
                if r2 is not None and r2 < 30 and closes[y] > closes[y - 1]:
                    flags["oversold_bounce"][d] = True
    return flags

def atr14(bars, k):
    n = min(14, k + 1)
    trs = []
    for i in range(k, k - n, -1):
        b = bars[i]
        pc = bars[i - 1]["c"] if i > 0 else b["o"]
        trs.append(max(b["h"] - b["l"], abs(b["h"] - pc), abs(b["l"] - pc)))
    return sum(trs) / len(trs)

def or_info(bars):
    or_bars = [b for b in bars if b["m"] in (570, 575, 580)]
    if len(or_bars) < 3:
        return None
    return max(b["h"] for b in or_bars), min(b["l"] for b in or_bars), \
           sum(b["v"] for b in or_bars) / 3.0

def resolve_trade(bars, k, entry, stop, R, flat_m):
    risk = entry - stop
    if risk <= 0 or risk / entry < 0.0005:
        return None
    target = round((entry + R * risk) * 100) / 100.0
    for b in bars[k + 1:]:
        if b["m"] > flat_m:
            break
        if b["o"] <= stop:
            return b["o"], "stop_gap", risk / entry * 100.0
        if b["l"] <= stop:
            return stop, "stop", risk / entry * 100.0
        if b["o"] >= target:
            return b["o"], "target_gap", risk / entry * 100.0
        if b["h"] >= target:
            return target, "target", risk / entry * 100.0
    tail = [b for b in bars[k + 1:] if b["m"] <= flat_m]
    if tail:
        return tail[-1]["c"], "flat", risk / entry * 100.0
    return entry, "no_bars", risk / entry * 100.0

def scan_entries(bars_by_day, mode="orb", vol_x=0.0):
    """Yield (day, bars, k, entry) triggers for orb or level mode."""
    days = sorted(bars_by_day)
    for day in days:
        bars = bars_by_day[day]
        if len(bars) < 10:
            continue
        early = bars[-1]["m"] <= 13 * 60
        entry_cutoff = 12 * 60 + 30 if early else 15 * 60 + 30
        flat_m = 12 * 60 + 55 if early else 15 * 60 + 55
        if mode == "orb":
            oi = or_info(bars)
            if not oi:
                continue
            or_hi, or_lo, or_vavg = oi
            for k, b in enumerate(bars):
                if b["m"] < 9 * 60 + 45 or b["m"] > entry_cutoff:
                    continue
                if b["m"] <= 580:
                    continue
                if b["c"] > or_hi:
                    if vol_x and b["v"] < vol_x * or_vavg:
                        continue
                    yield day, bars, k, b["c"], or_hi, or_lo, flat_m, entry_cutoff
                    break
        else:  # level: 20d closing-high level from previous sessions
            i = days.index(day)
            if i < 21:
                continue
            level = max(bars_by_day[days[j]][-1]["c"] for j in range(i - 20, i))
            for k, b in enumerate(bars):
                if b["m"] < 9 * 60 + 45 or b["m"] > entry_cutoff:
                    continue
                if b["c"] > level:
                    yield day, bars, k, b["c"], level, None, flat_m, entry_cutoff
                    break

def run_exit_arm(bars_by_day, stop_kind, R, vol_x=0.0, setup_gate=None, flags=None, mode="orb"):
    trades = []
    for day, bars, k, entry, hi, lo, flat_m, ec in scan_entries(bars_by_day, mode=mode, vol_x=vol_x):
        if setup_gate and not flags.get(setup_gate, {}).get(day):
            continue
        if stop_kind == "mid":
            stop = int(((hi + lo) / 2.0) * 100) / 100.0
        elif stop_kind == "low":
            stop = int(lo * 100) / 100.0
        else:  # atr15
            stop = int((entry - 1.5 * atr14(bars, k)) * 100) / 100.0
        res = resolve_trade(bars, k, entry, stop, R, flat_m)
        if res:
            px, reason, risk_pct = res
            trades.append({"date": day, "pnl_pct": (px - entry) / entry * 100.0,
                           "risk_pct": risk_pct, "reason": reason, "tod": bars[k]["m"]})
    trades.sort(key=lambda t: t["date"])
    return trades

def build_tm_pool(bars_by_day, trade_day, n_prev=59):
    days = sorted(bars_by_day)
    i = days.index(trade_day)
    pool = [[] for _ in range(78)]
    used = 0
    j = i - 1
    while used < n_prev and j >= 0:
        D = bars_by_day[days[j]]
        if len(D) == 78:
            for b in range(1, 78):
                pc = D[b - 1]["c"]
                pool[b].append((D[b]["o"] / pc, D[b]["h"] / pc, D[b]["l"] / pc, D[b]["c"] / pc))
            used += 1
        j -= 1
    return pool if used >= 20 else None

def tm_gate_sim(bars_by_day, day, bars, k, entry, stop, R, replays=1000, seed=19, window=2):
    pool = build_tm_pool(bars_by_day, day)
    if pool is None:
        return None
    risk = entry - stop
    target = round((entry + R * risk) * 100) / 100.0
    r_target = round((target - entry) / risk, 4)
    last = 77
    rng = random.Random(seed)
    choice = rng.choice
    def slot(i):
        return min(77, max(1, i + rng.randint(-window, window)))
    tgt = stp = 0
    rs = []
    for n in range(replays):
        p = entry
        outcome = None
        for i in range(k + 1, last + 1):
            o, h, l, c = choice(pool[slot(i)])
            hi, lo, cl = p * h, p * l, p * c
            if outcome is None:
                if lo <= stop:
                    outcome = "stop"
                elif hi >= target:
                    outcome = "target"
            p = cl
        if outcome == "target":
            tgt += 1; rs.append(r_target)
        elif outcome == "stop":
            stp += 1; rs.append(-1.0)
        else:
            rs.append((p - entry) / risk)
    avg_r = statistics.mean(rs)
    return {"p_target": tgt / replays, "p_stop": stp / replays, "avg_R": avg_r}

def summarize(trades):
    n = len(trades)
    if not n:
        return {"n": 0}
    tot = sum(t["pnl_pct"] for t in trades)
    mu = tot / n
    sd = statistics.pstdev([t["pnl_pct"] for t in trades]) if n > 1 else 0.0
    return {"n": n, "total_pct": round(tot, 2), "avg_pct": round(mu, 4),
            "z": round(tot / (sd * math.sqrt(n)), 2) if sd > 0 else None,
            "win_pct": round(100.0 * sum(1 for t in trades if t["pnl_pct"] > 0) / n, 1),
            "pre": round(sum(t["pnl_pct"] for t in trades if t["date"] < "2022-01-01"), 2),
            "post": round(sum(t["pnl_pct"] for t in trades if t["date"] >= "2022-01-01"), 2)}

def main():
    bars_by_day = load()
    flags = daily_setups(bars_by_day)
    arms = {}
    arms["orb_mid_1R"] = run_exit_arm(bars_by_day, "mid", 1.0)
    arms["orb_mid_1R_vol15"] = run_exit_arm(bars_by_day, "mid", 1.0, vol_x=1.5)
    arms["orb_mid_1.5R"] = run_exit_arm(bars_by_day, "mid", 1.5)
    arms["orb_mid_2R"] = run_exit_arm(bars_by_day, "mid", 2.0)
    arms["orb_low_1R"] = run_exit_arm(bars_by_day, "low", 1.0)
    arms["orb_low_2R"] = run_exit_arm(bars_by_day, "low", 2.0)
    arms["orb_atr15_1R"] = run_exit_arm(bars_by_day, "atr", 1.0)
    arms["orb_atr15_2R"] = run_exit_arm(bars_by_day, "atr", 2.0)
    arms["lvl20d_atr15_2R"] = run_exit_arm(bars_by_day, "atr", 2.0, mode="level")
    for s in ("breakout_20d", "bull_flag", "reclaim_ma20", "oversold", "oversold_bounce"):
        arms[f"orb_mid_1R_g_{s}"] = run_exit_arm(bars_by_day, "mid", 1.0, setup_gate=s, flags=flags)
    base = {t["date"] + "|" + str(t["tod"]): t for t in arms["orb_mid_1R"]}
    tm_cache = {}
    for key, t in base.items():
        day = t["date"]
        bars = bars_by_day[day]
        k = next(i for i, b in enumerate(bars) if b["m"] == t["tod"])
        entry = None
        oi = or_info(bars)
        or_hi = oi[0]
        entry = bars[k]["c"]
        stop = int(((oi[0] + oi[1]) / 2.0) * 100) / 100.0
        sim = tm_gate_sim(bars_by_day, day, bars, k, entry, stop, 1.0)
        if sim:
            tm_cache[key] = sim
    arms["orb_mid_1R_tm_pt"] = [t for key, t in base.items() if tm_cache.get(key, {}).get("p_target", 0) > tm_cache.get(key, {}).get("p_stop", 1)]
    arms["orb_mid_1R_tm_R"] = [t for key, t in base.items() if tm_cache.get(key, {}).get("avg_R", -1) > 0]
    out = {"exp": "exp279b", "n_arms": len(arms),
           "multiplicity": "16 arms; Bonferroni-corrected threshold ~|z|>=2.8",
           "tm_replays": 1000, "tm_seed": 19, "tm_pool": "prev 59 full 78-bar sessions, window +-2 (their exact algorithm)",
           "arms": {}}
    for name, tr in arms.items():
        tr.sort(key=lambda t: t["date"])
        s = summarize(tr)
        per_year = {}
        for t in tr:
            y = t["date"][:4]
            per_year.setdefault(y, []).append(t)
        s["per_year_total"] = {y: round(sum(x["pnl_pct"] for x in v), 2) for y, v in sorted(per_year.items())}
        out["arms"][name] = s
        print(name, s)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("staged ->", OUT)

if __name__ == "__main__":
    main()
