#!/usr/bin/env python3
"""exp428b: NSE F&O bhavcopy archives -> NIFTY + BANKNIFTY options EOD history.

Jugaad (Bot 1 style): keyless public archives, browser headers, polite delay,
resume-safe/idempotent (existing files skip), unified schema monthly gz.

Old format: archives.nseindia.com/content/historical/DERIVATIVES/YYYY/MON/foDDMONYYYYbhav.csv.zip (till mid-2024)
UDiFF:      archives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_YYYYMMDD_F_0000.csv.zip (2024+)
Output: bot2/harness/data/india_eod_options/YYYY/banknifty_eod_YYYYMM.csv.gz (+ nifty_)
"""
import gzip
import io
import json
import os
import sys
import time
import zipfile
from datetime import date, timedelta
from urllib.request import Request, urlopen

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "india_eod_options")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
      "Referer": "https://www.nseindia.com/", "Accept": "*/*"}
MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
SYMBOLS = ("BANKNIFTY", "NIFTY")
DELAY = 1.2
UDIFF_FROM = date(2024, 7, 8)


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = Request(url, headers=UA)
            with urlopen(req, timeout=45) as r:
                return r.read()
        except Exception as e:
            code = getattr(e, "code", None)
            if code == 404:
                return None
            time.sleep(2 + i * 3)
    return None


def rows_old(raw, dstr):
    zf = zipfile.ZipFile(io.BytesIO(raw))
    name = [n for n in zf.namelist() if n.lower().endswith(".csv")][0]
    lines = zf.read(name).decode("utf-8", "ignore").splitlines()
    hdr = lines[0].split(",")
    idx = {k: hdr.index(k) for k in ("INSTRUMENT", "SYMBOL", "EXPIRY_DT", "STRIKE_PR", "OPTION_TYP",
                                     "OPEN", "HIGH", "LOW", "CLOSE", "SETTLE_PR", "OPEN_INT", "CONTRACTS")}
    out = []
    for ln in lines[1:]:
        p = ln.split(",")
        if len(p) < len(hdr):
            continue
        if p[idx["INSTRUMENT"]] == "OPTIDX" and p[idx["SYMBOL"]] in SYMBOLS:
            out.append([dstr, p[idx["SYMBOL"]], p[idx["EXPIRY_DT"]], p[idx["STRIKE_PR"]], p[idx["OPTION_TYP"]],
                        p[idx["OPEN"]], p[idx["HIGH"]], p[idx["LOW"]], p[idx["CLOSE"]],
                        p[idx["SETTLE_PR"]], p[idx["OPEN_INT"]], p[idx["CONTRACTS"]]])
    return out


def rows_udiff(raw, dstr):
    zf = zipfile.ZipFile(io.BytesIO(raw))
    name = [n for n in zf.namelist() if n.lower().endswith(".csv")][0]
    lines = zf.read(name).decode("utf-8", "ignore").splitlines()
    hdr = lines[0].split(",")
    need = {"FinInstrmTp": "FININSTRMTP", "TckrSymb": "TCKRSYMB", "XpryDt": "XPRYDT", "StrkPric": "STRKPRIC",
            "OptnTp": "OPTNTP", "OpnPric": "OPNPRIC", "HghPric": "HGHPRIC", "LwPric": "LWPRIC",
            "ClsPric": "CLSPRIC", "SttlmPric": "STTLMPRIC", "OpnIntrst": "OPNINTRST", "TtlTradgVol": "TTLTRADGVOL"}
    idx = {}
    for k, v in need.items():
        for j, h in enumerate(hdr):
            if h.strip().upper() == v:
                idx[k] = j
                break
    if len(idx) < len(need):
        return []
    out = []
    for ln in lines[1:]:
        p = ln.split(",")
        if len(p) < len(hdr):
            continue
        if p[idx["FinInstrmTp"]] == "IDO" and p[idx["TckrSymb"]] in SYMBOLS:
            out.append([dstr, p[idx["TckrSymb"]], p[idx["XpryDt"]], p[idx["StrkPric"]], p[idx["OptnTp"]],
                        p[idx["OpnPric"]], p[idx["HghPric"]], p[idx["LwPric"]], p[idx["ClsPric"]],
                        p[idx["SttlmPric"]], p[idx["OpnIntrst"]], p[idx["TtlTradgVol"]]])
    return out


def process_day(d, progress):
    dstr = d.strftime("%Y-%m-%d")
    if dstr in progress:
        return "skip"
    if d >= UDIFF_FROM:
        url = f"https://archives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{d.strftime('%Y%m%d')}_F_0000.csv.zip"
        raw = fetch(url)
        rows = rows_udiff(raw, dstr) if raw else []
    else:
        url = f"https://archives.nseindia.com/content/historical/DERIVATIVES/{d.year}/{MON[d.month-1]}/fo{d.strftime('%d')}{MON[d.month-1]}{d.year}bhav.csv.zip"
        raw = fetch(url)
        rows = rows_old(raw, dstr) if raw else []
    progress.add(dstr)
    if not rows:
        return "empty"
    by = {s: [r for r in rows if r[1] == s] for s in SYMBOLS}
    ym = f"{d.year}{d.month:02d}"
    os.makedirs(os.path.join(OUT, str(d.year)), exist_ok=True)
    for s in SYMBOLS:
        if not by[s]:
            continue
        path = os.path.join(OUT, str(d.year), f"{s.lower()}_eod_{ym}.csv.gz")
        header = "date,symbol,expiry,strike,cp,open,high,low,close,settle,oi,contracts\n"
        body = "".join(",".join(map(str, r)) + "\n" for r in by[s])
        mode = "ab" if os.path.exists(path) else "wb"
        with gzip.open(path, mode) as f:
            if mode == "wb":
                f.write(header.encode())
            f.write(body.encode())
    return "ok"


def main():
    start = date(int(sys.argv[1]), int(sys.argv[2]), 1) if len(sys.argv) > 2 else date(2015, 1, 1)
    end = date(int(sys.argv[3]), int(sys.argv[4]), 28) if len(sys.argv) > 4 else date.today()
    os.makedirs(OUT, exist_ok=True)
    prog_path = os.path.join(OUT, f"progress{sys.argv[5] if len(sys.argv)>5 else ''}.json")
    progress = set()
    if os.path.exists(prog_path):
        progress = set(json.load(open(prog_path)))
    stat = {"ok": 0, "empty": 0, "skip": 0}
    d = start
    while d <= end:
        if d.weekday() < 5:
            try:
                r = process_day(d, progress)
                stat[r] = stat.get(r, 0) + 1
                if d.weekday() == 4:
                    json.dump(sorted(progress), open(prog_path, "w"))
            except Exception as e:
                print(f"ERR {d}: {e}", flush=True)
            time.sleep(DELAY)
        d += timedelta(days=1)
    json.dump(sorted(progress), open(prog_path, "w"))
    print(json.dumps(stat), flush=True)


if __name__ == "__main__":
    main()
