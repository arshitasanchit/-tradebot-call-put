#!/usr/bin/env python3
"""exp468 — MCX/currency/stocks DATA HUNT (user order). NSE archives keyless (exp428b rasta):
  FO bhavcopy = OPTSTK (stock options EOD) 2015→2026, 12 liquid stocks
  CD bhavcopy = CDO (currency options EOD) 2024-07→2026 (UDiFF era; USDINR/EURINR/GBPINR/JPYINR)
  Old-CD availability probe (pre-2024-07, monthly samples)
MCX site = Akamai 403 (blocked); kaggle/github MCX = futures-price only (no options) — logged.
Resume-safe manifest; 1.2s delay; browser UA + Referer.
"""
import os, sys, io, json, gzip, time, csv, datetime as dt
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_S = os.path.join(BASE, 'data', 'stocks_eod')
OUT_C = os.path.join(BASE, 'data', 'currency_eod')
os.makedirs(OUT_S, exist_ok=True)
os.makedirs(OUT_C, exist_ok=True)
MAN = os.path.join(BASE, 'data', 'exp468_manifest.jsonl')

STOCKS = {'RELIANCE', 'HDFCBANK', 'TCS', 'INFY', 'ICICIBANK', 'SBIN', 'TATASTEEL',
          'TATAMOTORS', 'AXISBANK', 'WIPRO', 'LT', 'KOTAKBANK'}
MON = {1: 'JAN', 2: 'FEB', 3: 'MAR', 4: 'APR', 5: 'MAY', 6: 'JUN',
       7: 'JUL', 8: 'AUG', 9: 'SEP', 10: 'OCT', 11: 'NOV', 12: 'DEC'}
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
      'Referer': 'https://www.nseindia.com/'}
SLEEP = 1.2
UDIFF_FROM = dt.date(2024, 7, 8)
END = dt.date(2026, 12, 18)
START = dt.date(2015, 1, 1)
CD_START = dt.date(2024, 7, 8)


def done_keys():
    d = set()
    if os.path.exists(MAN):
        for line in open(MAN):
            try:
                j = json.loads(line)
                if j.get('status') in ('ok', '404', 'err'):
                    d.add(j['key'])
            except Exception:
                pass
    return d


def mark(key, status, n=0):
    with open(MAN, 'a') as f:
        f.write(json.dumps({'key': key, 'status': status, 'n': n}) + '\n')


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()


def fo_url(date):
    if date >= UDIFF_FROM:
        return 'udiff', f'https://archives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{date:%Y%m%d}_F_0000.csv.zip'
    return 'old', f'https://archives.nseindia.com/content/historical/DERIVATIVES/{date.year}/{MON[date.month]}/fo{date.day:02d}{MON[date.month]}{date.year}bhav.csv.zip'


def cd_url(date):
    return f'https://nsearchives.nseindia.com/archives/cd/bhav/BhavCopy_NSE_CD_0_0_0_{date:%Y%m%d}_F_0000.csv.zip'


def rows_csv(zbytes):
    import zipfile
    zf = zipfile.ZipFile(io.BytesIO(zbytes))
    name = zf.namelist()[0]
    return list(csv.DictReader(io.TextIOWrapper(zf.open(name), 'utf-8', errors='ignore')))


def fnum(x):
    try:
        return float(x)
    except Exception:
        return 0.0


def out_path(outd, date, kind):
    return os.path.join(outd, f'{kind}_{date.year}.csv')


def write_rows(outd, date, kind, rows, header):
    p = out_path(outd, date, kind)
    new = not os.path.exists(p)
    with open(p, 'a', newline='') as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerows(rows)


def fo_job(keys):
    d = START
    n_ok = 0
    while d <= END:
        if d.weekday() < 5:
            key = f'FO|{d}'
            if key not in keys:
                kind, url = fo_url(d)
                try:
                    data = fetch(url)
                    rows = rows_csv(data)
                    out = []
                    if kind == 'old':
                        for r in rows:
                            if r.get('INSTRUMENT') == 'OPTSTK' and r.get('SYMBOL') in STOCKS:
                                out.append([f'{d}', r['SYMBOL'], r['EXPIRY_DT'], fnum(r['STRIKE_PR']),
                                            r['OPTION_TYP'], fnum(r['OPEN']), fnum(r['HIGH']), fnum(r['LOW']),
                                            fnum(r['CLOSE']), fnum(r['SETTLE_PR']), fnum(r['OPEN_INT'])])
                    else:
                        for r in rows:
                            if r.get('FinInstrmTp') == 'STO' and r.get('TckrSymb') in STOCKS:
                                out.append([f'{d}', r['TckrSymb'], r['XpryDt'][:10], fnum(r['StrkPric']),
                                            r['OptnTp'], fnum(r['OpnPric']), fnum(r['HghPric']), fnum(r['LwPric']),
                                            fnum(r['ClsPric']), fnum(r['SttlmPric']), fnum(r['OpnIntrst'])])
                    if out:
                        write_rows(OUT_S, d, 'stocks', out,
                                   ['date', 'sym', 'exp', 'strike', 'cp', 'open', 'high', 'low', 'close', 'settle', 'oi'])
                    mark(key, 'ok', len(out))
                    n_ok += 1
                except urllib.error.HTTPError as e:
                    mark(key, '404' if e.code == 404 else 'err', 0)
                except Exception as e:
                    mark(key, 'err', 0)
                time.sleep(SLEEP)
        d += dt.timedelta(days=1)
    return n_ok


def cd_job(keys):
    d = CD_START
    n_ok = 0
    while d <= END:
        if d.weekday() < 5:
            key = f'CD|{d}'
            if key not in keys:
                try:
                    data = fetch(cd_url(d))
                    rows = rows_csv(data)
                    out = []
                    for r in rows:
                        if r.get('FinInstrmTp') == 'CDO':
                            out.append([f'{d}', r['TckrSymb'], r['XpryDt'][:10], fnum(r['StrkPric']),
                                        r['OptnTp'], fnum(r['OpnPric']), fnum(r['HghPric']), fnum(r['LwPric']),
                                        fnum(r['ClsPric']), fnum(r['SttlmPric']), fnum(r['OpnIntrst']), fnum(r['TtlTradgVol'])])
                    if out:
                        write_rows(OUT_C, d, 'currency', out,
                                   ['date', 'sym', 'exp', 'strike', 'cp', 'open', 'high', 'low', 'close', 'settle', 'oi', 'vol'])
                    mark(key, 'ok', len(out))
                    n_ok += 1
                except urllib.error.HTTPError as e:
                    mark(key, '404' if e.code == 404 else 'err', 0)
                except Exception:
                    mark(key, 'err', 0)
                time.sleep(SLEEP)
        d += dt.timedelta(days=1)
    return n_ok


def old_cd_probe():
    """Monthly samples 2021-01→2024-06: old-style CD bhavcopy names, 2 hosts."""
    res = []
    d = dt.date(2021, 1, 4)
    while d < dt.date(2024, 7, 1):
        for host in ('https://archives.nseindia.com', 'https://nsearchives.nseindia.com'):
            for pat in (f'/content/historical/DERIVATIVES/{d.year}/{MON[d.month]}/cd{d.day:02d}{MON[d.month]}{d.year}bhav.csv.zip',
                        f'/archives/cd/bhav/cd{d.day:02d}{MON[d.month]}{d.year}bhav.csv.zip'):
                url = host + pat
                try:
                    data = fetch(url)
                    ok = data[:2] == b'PK'
                    res.append({'url': url, 'status': 'zip' if ok else 'html'})
                except urllib.error.HTTPError as e:
                    res.append({'url': url, 'status': f'http{e.code}'})
                except Exception as e:
                    res.append({'url': url, 'status': 'err'})
                time.sleep(0.8)
        d = (d.replace(day=28) + dt.timedelta(days=10)).replace(day=1)
    with open(os.path.join(BASE, 'data', 'exp468_oldcd_probe.json'), 'w') as f:
        json.dump(res, f, indent=1)
    zips = [r['url'] for r in res if r['status'] == 'zip']
    print(f'old-CD probe: {len(zips)} zip of {len(res)} tries', flush=True)
    for z in zips[:5]:
        print('ZIP FOUND:', z, flush=True)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    keys = done_keys()
    if mode in ('cd', 'all'):
        print('CD job start', flush=True)
        cd_job(keys)
    if mode in ('oldcd', 'all'):
        old_cd_probe()
    if mode in ('fo', 'all'):
        print('FO job start', flush=True)
        keys = done_keys()
        fo_job(keys)
    print('DONE', flush=True)


if __name__ == '__main__':
    main()
