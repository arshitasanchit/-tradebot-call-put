"""Harness data re-setup — sandbox reset / naya machine.

Ye script /tmp/spy_60d_5m.csv aur /tmp/breadth_5m.json banata hai —
verify84b/official_stack inhi paths par data uthate hain.

STHITI ke hisaab se:
1) REPO ME DATA COPIES HAIN (harness/data/spy_60d_5m.csv + breadth_5m.json):
   python harness/setup_data.py --from-repo
   -> bas copy karta hai /tmp me. GUARANTEED same baseline.
2) REPO ME DATA NAHI (pehli baar / keys mil gayi):
   ALPACA_KEY_ID=... ALPACA_SECRET_KEY=... python harness/setup_data.py --fetch
   -> Alpaca se SPY + 12 breadth ETFs ki 60d 5m bars fetch karke banata hai
   (aur harness/data/ me copy bhi save karta hai, taaki agla reset safe rahe).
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
    elif "--fetch" in sys.argv:
        fetch()
    else:
        print(__doc__)
