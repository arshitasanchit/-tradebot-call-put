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
   (Agar yfinance blocked ho tab: ALPACA_KEY_ID=... ALPACA_SECRET_KEY=...
   python harness/setup_data.py --fetch)
   NOTE: fresh fetch = NAYA data = baseline numbers shift ho sakte hain.
   Fetch ke BAAD pehla kaam: `python harness/official_stack.py` chala ke
   naya official baseline note karo, phir wahi se compare.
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
            raise SystemExit(f"repo copy missing: {src} — --fetch try karo")
        with open(src, "rb") as a, open(dst, "wb") as b:
            b.write(a.read())
        print("restored", dst)


def _clean(df):
    import pandas as pd
    if isinstance(df.columns, pd.MultiIndex):
        df = df.droplevel(1, axis=1)
    return df


def fetch_yf():
    """yfinance fallback — keys ki zaroorat nahi (canonical restore path)."""
    import yfinance as yf
    os.makedirs(REPO_DATA, exist_ok=True)
    spy_df = _clean(yf.download("SPY", period="60d", interval="5m", progress=False))
    spy = [b for b in _df_bars(spy_df)
           if b.timestamp.hour in (9, 10, 11, 12, 13, 14, 15)]
    _write_csv(spy, TMP_CSV)
    _write_csv(spy, os.path.join(REPO_DATA, "spy_60d_5m.csv"))
    print(f"spy: {len(spy)} bars -> {TMP_CSV}")
    breadth = {}
    for s in BREADTH_SYMBOLS:
        df = _clean(yf.download(s, period="60d", interval="5m", progress=False))
        breadth[s] = {b.timestamp.isoformat(): b.close for b in _df_bars(df)}
        print(f"breadth {s}: {len(breadth[s])} bars")
    for dst in (TMP_JSON, os.path.join(REPO_DATA, "breadth_5m.json")):
        with open(dst, "w") as f:
            json.dump(breadth, f)
    print("breadth ->", TMP_JSON)


def _df_bars(df):
    from tradebot.indicators import Bar
    return [Bar(timestamp=ts.to_pydatetime(), open=float(r["Open"]),
                high=float(r["High"]), low=float(r["Low"]),
                close=float(r["Close"]), volume=float(r["Volume"]))
            for ts, r in df.iterrows()]


def fetch():
    from tradebot.backtest import fetch_alpaca_bars
    os.makedirs(REPO_DATA, exist_ok=True)
    # SPY 5m, ET hours 9-15 (harness convention)
    spy = fetch_alpaca_bars("SPY", days=60, timeframe="5Min")
    spy = [b for b in spy
           if b.timestamp.astimezone(ET).hour in (9, 10, 11, 12, 13, 14, 15)]
    _write_csv(spy, TMP_CSV)
    _write_csv(spy, os.path.join(REPO_DATA, "spy_60d_5m.csv"))
    print(f"spy: {len(spy)} bars -> {TMP_CSV}")
    breadth = {}
    for s in BREADTH_SYMBOLS:
        bs = fetch_alpaca_bars(s, days=60, timeframe="5Min")
        breadth[s] = {b.timestamp.astimezone(ET).isoformat(): b.close for b in bs}
        print(f"breadth {s}: {len(bs)} bars")
    for dst in (TMP_JSON, os.path.join(REPO_DATA, "breadth_5m.json")):
        with open(dst, "w") as f:
            json.dump(breadth, f)
    print("breadth ->", TMP_JSON)


if __name__ == "__main__":
    if "--from-repo" in sys.argv:
        from_repo()
    elif "--fetch-yf" in sys.argv:
        fetch_yf()
    elif "--fetch" in sys.argv:
        fetch()
    else:
        print(__doc__)
