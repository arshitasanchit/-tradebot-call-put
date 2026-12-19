#!/usr/bin/env python3
"""exp427 (BOT 2): poora gyaan-khazana India pe — corpus mine + conditional pockets.

Part A: YT transcripts + books fulltext me India-specific tinka census (kaunsi
        strategies kitni baar, kaunse sources).
Part B: exp425 ka mean-revert tilt (RSI2<10 next-bar wr 53-54%) CONDITIONAL scan —
        tod / vol-regime / gap-day / hold-duration / direction pockets, dono eras.
        Bar: net avg_bps > +3 (India cost floor) dono eras, warna dead.
SCAN-CLASS — multiple-testing note. Not proof.
"""
import json
import os
import re
from collections import Counter

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(REPO, "harness", "data")
COST_BPS = 5.0


def part_a():
    yt_dir = os.path.join(DATA, "yt_transcripts")
    kws = ["nifty", "banknifty", "bank nifty", "option buying", "intraday",
           "straddle", "strangle", " scalp", "expiry", "vwap", "supertrend"]
    counts = Counter()
    files_hit = Counter()
    if os.path.isdir(yt_dir):
        for fn in os.listdir(yt_dir):
            p = os.path.join(yt_dir, fn)
            try:
                txt = open(p, encoding="utf-8", errors="ignore").read().lower()
            except OSError:
                continue
            for k in kws:
                n = txt.count(k)
                if n:
                    counts[k] += n
                    files_hit[k] += 1
    books_kws = {}
    for fn in sorted(os.listdir(os.path.join(REPO, "books"))):
        if "fulltext" in fn and fn.endswith(".txt"):
            try:
                txt = open(os.path.join(REPO, "books", fn), encoding="utf-8", errors="ignore").read().lower()
            except OSError:
                continue
            n = sum(txt.count(k) for k in ("nifty", "banknifty", "india", "sensex"))
            if n >= 10:
                books_kws[fn] = n
    return {"yt_keyword_counts": dict(counts.most_common()),
            "yt_files_hit": dict(files_hit.most_common()),
            "books_india_mentions_top": dict(sorted(books_kws.items(), key=lambda x: -x[1])[:10])}


def load_index(index_name):
    parts = []
    base = os.path.join(DATA, "india_1min")
    for p in sorted(os.listdir(base)):
        f = os.path.join(base, p)
        if not os.path.isfile(f):
            continue
        if "sandeepkapri" in p and p.lower().startswith(index_name.lower()):
            df = pd.read_csv(f)
            df["ts"] = pd.to_datetime(df["Date"] + " " + df["Time"], format="%d-%m-%Y %H:%M:%S")
            parts.append(df[["ts", "Open", "High", "Low", "Close"]])
        elif p.startswith("NIFTY50_1min_" if index_name == "nifty" else "BANKNIFTY_1min_"):
            df = pd.read_csv(f)
            df["ts"] = pd.to_datetime(df["Timestamp"])
            d = df[["ts", "Open", "High", "Low", "Close"]]
            parts.append(d[d["ts"] >= "2024-04-01"])
    df = pd.concat(parts).sort_values("ts").drop_duplicates("ts").reset_index(drop=True)
    df.columns = ["ts", "open", "high", "low", "close"]
    df = df.set_index("ts")
    o = df["open"].resample("5min", label="left", closed="left").first()
    h = df["high"].resample("5min", label="left", closed="left").max()
    l = df["low"].resample("5min", label="left", closed="left").min()
    c = df["close"].resample("5min", label="left", closed="left").last()
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c}).dropna()


def pocket_stats(sig_ret, label, out, name):
    if len(sig_ret) < 30:
        out[name][label] = {"n": len(sig_ret), "net_avg_bps": None}
        return
    early = sig_ret[sig_ret.index < "2021-01-01"]
    late = sig_ret[sig_ret.index >= "2021-01-01"]
    out[name][label] = {
        "n": len(sig_ret),
        "net_avg_bps": round(sig_ret.mean() - COST_BPS, 2),
        "gross_avg_bps": round(sig_ret.mean(), 2),
        "wr": round((sig_ret > COST_BPS).mean(), 3),
        "net_pre2021": round(early.mean() - COST_BPS, 2) if len(early) > 30 else None,
        "net_2021p": round(late.mean() - COST_BPS, 2) if len(late) > 30 else None,
    }


def part_b(index_name):
    df = load_index(index_name).copy()
    df["ret_bps"] = df["close"].pct_change() * 10000
    df["rng"] = (df["high"] - df["low"]) / df["close"] * 10000
    df["rng_med"] = df["rng"].rolling(100, min_periods=20).median().shift(1)
    delta = df["close"].diff()
    up = delta.clip(lower=0).rolling(2).mean()
    dn = (-delta.clip(upper=0)).rolling(2).mean()
    df["rsi2"] = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    df["day"] = df.index.date
    day_open = df.groupby("day")["open"].transform("first")
    daily_close = df.groupby("day")["close"].last()
    df["prev_close"] = daily_close.shift(1).reindex(df["day"]).values
    df["gap_pct"] = (day_open / df["prev_close"] - 1) * 100
    df["tod"] = df.index.hour * 60 + df.index.minute
    next_open = df["open"].shift(-1)
    next_close = {}
    for hold in (1, 3, 6):
        next_close[hold] = df["close"].shift(-hold)
    out = {index_name: {}}
    sig = df["rsi2"] < 10

    for lo, hi, lab in ((555, 600, "0915-1000"), (600, 720, "1000-1200"),
                        (720, 840, "1200-1400"), (840, 930, "1400-1530")):
        pocket_stats((next_close[1] / next_open - 1).mul(10000)[sig & df["tod"].between(lo, hi)].dropna(),
                     lab, out, index_name)
    dz = df["rng"] < df["rng_med"]
    pocket_stats((next_close[1] / next_open - 1).mul(10000)[sig & dz].dropna(), "vol_deadzone", out, index_name)
    pocket_stats((next_close[1] / next_open - 1).mul(10000)[sig & ~dz].dropna(), "vol_hot", out, index_name)
    for cond, lab in ((df["gap_pct"] < -0.3, "gapdown"), (df["gap_pct"] > 0.3, "gapup"),
                      (df["gap_pct"].abs() <= 0.3, "flat_open")):
        pocket_stats((next_close[1] / next_open - 1).mul(10000)[sig & cond].dropna(), lab, out, index_name)
    for hold in (1, 3, 6):
        pocket_stats((next_close[hold] / next_open - 1).mul(10000)[sig].dropna(),
                     f"hold{hold}bars", out, index_name)
    hi_sig = df["rsi2"] > 90
    short_ret = ((next_open - next_close[1]) / next_open * 10000)[hi_sig].dropna()
    pocket_stats(short_ret, "SHORT_rsi2gt90_hold1", out, index_name)
    combo = sig & dz & df["tod"].between(600, 840)
    pocket_stats((next_close[1] / next_open - 1).mul(10000)[combo].dropna(), "COMBO_dz_midday", out, index_name)
    return out


def main():
    res = {"part_a_corpus_mine": part_a(), "part_b_pockets": {}}
    for idx in ("nifty", "banknifty"):
        res["part_b_pockets"].update(part_b(idx))
    path = os.path.join(HERE, "data", "exp427_bot2_knowledge_round.json")
    with open(path, "w") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print(json.dumps(res["part_b_pockets"], indent=1))
    print("PART_A yt:", json.dumps(res["part_a_corpus_mine"]["yt_keyword_counts"]))
    print("PART_A books:", json.dumps(res["part_a_corpus_mine"]["books_india_mentions_top"]))
    print("SAVED", path)


if __name__ == "__main__":
    main()
