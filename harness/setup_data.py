"""Harness data re-setup — sandbox reset / naya machine.

Ye script /tmp/spy_60d_5m.csv aur /tmp/breadth_5m.json banata hai —
verify84b/official_stack inhi paths par data uthate hain.

STHITI ke hisaab se:
1) REPO ME DATA COPIES HAIN (harness/data/spy_60d_5m.csv + breadth_5m.json):
   python harness/setup_data.py --from-repo
   -> bas copy karta hai /tmp me. GUARANTEED same baseline.
2) REPO ME DATA NAHI: pehle yfinance-fallback try karo (keys KI ZAROORAT NAHI):
   python harness/setup_data.py --fetch-yf
   -> yfinance se SPY + 12 breadth ETFs ki 60d 5m bars (ET, hours 9-15).
   Keys ho to: ALPACA_KEY_ID=... ALPACA_SECRET_KEY=... --fetch
   IMPORTANT (window-recovery seekh): fresh fetch ko CANONICAL WINDOW tak
   trim kiya jata hai (repo canonical copy ka aakhri din, abhi 2026-11-25)
   taaki +5598.75/69.2% baseline bana rahe. Repo me canonical data hai to
   --from-repo HAMESHA pehla choice hai.
"""
import csv
import json
import os
import sys
from zoneinfo import ZoneInfo

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

TMP_CSV = "/tmp/spy_60d_5m.csv"
TMP_JSON = "/tmp/breadth_5m.json"
REPO_DATA = os.path.join(REPO, "harness", "data")
BREADTH_SYMBOLS = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLB",
                   "XLU", "XLRE", "IWM", "SMH"]
ET = ZoneInfo("America/New_York")


def _write_csv(bars, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "open", "high", "low", "close", "volume"])
        for b in bars:
            w.writerow([b.timestamp.isoformat(), b.open, b.high, b.low,
                        b.close, b.volume])


def from_repo():
    for src, dst in ((os.path.join(REPO_DATA, "spy_60d_5m.csv"), TMP_CSV),
                     (os.path.join(REPO_DATA, "breadth_5m.json"), TMP_JSON)):
        if not os.path.exists(src):
            raise SystemExit(f"repo copy missing: {src} — --fetch-yf ya --fetch try karo")
        with open(src, "rb") as a, open(dst, "wb") as b:
            b.write(a.read())
        print("restored", dst)


def _canonical_end_date():
    """Repo canonical copy ka aakhri trading din (abhi 2026-11-25).
    Fresh fetch isi tak trim hota hai — warna baseline shift ho jayega."""
    src = os.path.join(REPO_DATA, "spy_60d_5m.csv")
    if not os.path.exists(src):
        return None
    last = None
    with open(src) as f:
        for row in csv.DictReader(f):
            last = row["timestamp"]
    return last[:10] if last else None


def _trim_canonical(bars):
    """Fresh fetch ko canonical window (repo copy ke end tak) kaat do."""
    from datetime import date
    end = _canonical_end_date()
    if end is None:
        print("WARNING: repo canonical copy nahi mili — FULL fetch rakha "
              "gaya; baseline shift ho sakta hai, pehle official_stack "
              "chalake naya baseline note karo!")
        return bars
    y, m, d = map(int, end.split("-"))
    end_d = date(y, m, d)
    trimmed = [b for b in bars if b.timestamp.date() <= end_d]
    if len(trimmed) != len(bars):
        print(f"trimmed {len(bars) - len(trimmed)} bars -> canonical end {end}")
    return trimmed


def _df_bars(df):
    from tradebot.indicators import Bar
    return [Bar(timestamp=ts.to_pydatetime(), open=float(r["Open"]),
                high=float(r["High"]), low=float(r["Low"]),
                close=float(r["Close"]), volume=float(r["Volume"]))
            for ts, r in df.iterrows()]


def fetch_yf():
    """yfinance fallback — keys ki zaroorat nahi. Canonical-window trim ke saath."""
    import yfinance as yf
    os.makedirs(REPO_DATA, exist_ok=True)
    spy_df = _clean(yf.download("SPY", period="60d", interval="5m", progress=False))
    spy = [b for b in _df_bars(spy_df)
           if b.timestamp.hour in (9, 10, 11, 12, 13, 14, 15)]
    spy = _trim_canonical(spy)
    _write_csv(spy, TMP_CSV)
    if _canonical_end_date() is None:
        _write_csv(spy, os.path.join(REPO_DATA, "spy_60d_5m.csv"))
    print(f"spy: {len(spy)} bars -> {TMP_CSV}")
    breadth = {}
    for s in BREADTH_SYMBOLS:
        df = _clean(yf.download(s, period="60d", interval="5m", progress=False))
        bs = _trim_canonical(_df_bars(df))
        breadth[s] = {b.timestamp.isoformat(): b.close for b in bs}
        print(f"breadth {s}: {len(breadth[s])} bars")
    for dst in (TMP_JSON, os.path.join(REPO_DATA, "breadth_5m.json")):
        with open(dst, "w") as f:
            json.dump(breadth, f)
    print("breadth ->", TMP_JSON)


def fetch(days=None):
    """Alpaca fetch. days=60 (default) = CANONICAL 60d window — canonical
    files direct update hote hain. days>60 (jaise --fetch --days 126 =
    6-month) = EXTENDED window — ALAG files (spy_6mo_5m.csv/breadth_6mo.json)
    me jata hai, canonical 60d baseline data UNTOUCHED rehta hai. End
    canonical-end-date tak trim hota hai (continuity), earlier days add
    hote hain. WARNING: 6mo run par baseline numbers CHANGE honge
    (sizing cascade — balance pichle trades par depend karta hai);
    official 60d baseline +5598.75 wahi rahega."""
    from tradebot.backtest import fetch_alpaca_bars
    os.makedirs(REPO_DATA, exist_ok=True)
    days = days or 60
    extended = days > 60
    if not extended:
        spy_name, breadth_name = "spy_60d_5m.csv", "breadth_5m.json"
    elif days >= 1095:  # 3y+ = multi-year window (jaise --days 1460 = 4y)
        yrs = round(days / 365)
        spy_name, breadth_name = f"spy_{yrs}y_5m.csv", f"breadth_{yrs}y.json"
    else:
        spy_name, breadth_name = "spy_6mo_5m.csv", "breadth_6mo.json"
    tmp_csv = "/tmp/" + spy_name if extended else TMP_CSV
    tmp_json = "/tmp/" + breadth_name if extended else TMP_JSON
    # SPY 5m, ET hours 9-15 (harness convention)
    spy = fetch_alpaca_bars("SPY", days=days, timeframe="5Min")
    spy = [b for b in spy
           if b.timestamp.astimezone(ET).hour in (9, 10, 11, 12, 13, 14, 15)]
    spy = _trim_canonical(spy)
    _write_csv(spy, tmp_csv)
    _write_csv(spy, os.path.join(REPO_DATA, spy_name))
    print(f"spy: {len(spy)} bars -> {tmp_csv}")
    breadth = {}
    for s in BREADTH_SYMBOLS:
        bs = _trim_canonical(fetch_alpaca_bars(s, days=days, timeframe="5Min"))
        breadth[s] = {b.timestamp.astimezone(ET).isoformat(): b.close for b in bs}
        print(f"breadth {s}: {len(bs)} bars")
    for dst in (tmp_json, os.path.join(REPO_DATA, breadth_name)):
        with open(dst, "w") as f:
            json.dump(breadth, f)
    print("breadth ->", tmp_json)
    if extended:
        print(f"EXTENDED PROTOCOL ({days}d): run = "
              f"HARNESS_SPY_CSV={tmp_csv} "
              f"HARNESS_BREADTH_JSON={tmp_json} "
              "python harness/official_stack.py")


def from_repo6mo():
    """Repo ki 6mo copies ko /tmp me restore karo (extended-mode runs)."""
    import shutil
    for name, dst in (("spy_6mo_5m.csv", "/tmp/spy_6mo_5m.csv"),
                      ("breadth_6mo.json", "/tmp/breadth_6mo.json")):
        src = os.path.join(REPO_DATA, name)
        if not os.path.exists(src):
            raise SystemExit(f"repo me {name} nahi hai — "
                             "pehle --fetch --days 126 chalao")
        shutil.copy(src, dst)
        print(f"{name} -> {dst}")


if __name__ == "__main__":
    if "--from-repo" in sys.argv:
        from_repo()
    elif "--from-repo6mo" in sys.argv:
        from_repo6mo()
    elif "--fetch-yf" in sys.argv:
        fetch_yf()
    elif "--fetch" in sys.argv:
        days = 60
        if "--days" in sys.argv:
            days = int(sys.argv[sys.argv.index("--days") + 1])
        fetch(days)
    else:
        print(__doc__)
