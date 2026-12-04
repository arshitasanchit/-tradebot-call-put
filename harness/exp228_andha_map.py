"""exp228 ANDHA-DHUN MAP — unlimited-balance paper experiment (user request).

Har bar pe har side (PUT+CALL) 1-lot entry, engine ke paper-premium model se
(entry premium 1.0, +-8x leverage-proxy move on underlying close vs entry-bar
close) aur engine ke core deterministic exits se (SL -27% / TP +9% /
time-stop 18 bars & gain<2% — smart_exit.py:783-795). Confluence-trend exits
replicate NAHI hote (documented deviation — validation leg se measure hota
hai). Output = opportunity map: kaha kaha profit hota, kaha kaha loss, aur
current design (522t) ne kya miss kiya / kya avoid kiya.
"""
import csv
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

OUT = "/tmp/exp228"
LEV = 8.0
TP = 0.09
SL = 0.27
TS_BARS = 18
TS_MIN_GAIN = 0.02


def load_chunk(path):
    ts, close = [], []
    with open(path) as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            ts.append(row[0])
            close.append(float(row[4]))
    return ts, close


def sim_side(ts, close, side):
    """Sequential andha scan: enter every bar when flat, core exits only."""
    sgn = -1.0 if side == "put" else 1.0
    trades = []
    i = 0
    n = len(ts)
    while i < n - 1:
        ref = close[i]
        entry_ts = ts[i]
        exit_j = None
        exit_prem = None
        for j in range(i + 1, min(i + 1 + TS_BARS + 5, n)):
            move = close[j] / ref - 1.0
            prem = max(0.01, 1.0 + sgn * LEV * move)
            bars_held = j - i
            if prem <= 1.0 - SL:
                exit_j, exit_prem = j, prem
                break
            if prem >= 1.0 + TP:
                exit_j, exit_prem = j, prem
                break
            if bars_held >= TS_BARS and prem < 1.0 + TS_MIN_GAIN:
                exit_j, exit_prem = j, prem
                break
        if exit_j is None:
            # position still open at chunk end or gain>=2% beyond window: force close at last scanned bar per rules
            j = min(i + 1 + TS_BARS, n - 1)
            move = close[j] / ref - 1.0
            exit_prem = max(0.01, 1.0 + sgn * LEV * move)
            exit_j = j
        pnl = (exit_prem - 1.0) * 100.0
        trades.append({
            "entry_ts": entry_ts, "exit_ts": ts[exit_j], "side": side,
            "pnl": round(pnl, 2), "tod": int(entry_ts[11:13]) * 60 + int(entry_ts[14:16]),
            "bars": exit_j - i,
        })
        i = exit_j  # same-bar re-entry allowed
    return trades


def run_chunk(args):
    path, idx = args
    outp = f"{OUT}/andha_{idx:03d}.json"
    if os.path.exists(outp):
        return outp
    ts, close = load_chunk(path)
    all_tr = []
    for side in ("put", "call"):
        all_tr.extend(sim_side(ts, close, side))
    json.dump({"start": ts[0][:10], "trades": all_tr}, open(outp, "w"))
    return outp


def main():
    os.makedirs(OUT, exist_ok=True)
    csvs = sorted(glob.glob("/tmp/era163_*.csv"))
    jobs = [(c, int(c.split("_")[-1].split(".")[0])) for c in csvs]
    with ProcessPoolExecutor(max_workers=8) as ex:
        list(ex.map(run_chunk, jobs))
    print("chunks done:", len(jobs))


if __name__ == "__main__":
    sys.exit(main())
