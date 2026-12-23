#!/usr/bin/env python3
"""exp469 — STOCK OPTIONS 1-MIN download (user order: "1 min wala dhundo — use API anything").
JACKPOT: HuggingFace thetrademarkk/india-index-options-1m (102k downloads, cc-by-nc):
  stocks_options/{STOCK}/{expiry}.parquet — 1-min OHLC+OI full chain, 2022→2026, 210 stocks.
  options/{NIFTY,BANKNIFTY,SENSEX}/{expiry}.parquet — index chains 1-min.
  mcx/{3 symbols} — futures only. NO currency.
This fetcher: 12 liquid stocks (~360MB) resume-safe + one parquet schema inspect.
Spot-proxy note: engine needs stock spot 1-min — derive via put-call parity from chain.
"""
import os, sys, json, time, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, 'data', 'hf_stocks_1min')
os.makedirs(OUT, exist_ok=True)
MAN = os.path.join(BASE, 'data', 'exp469_manifest.jsonl')
REPO = 'thetrademarkk/india-index-options-1m'
STOCKS = ['RELIANCE', 'HDFCBANK', 'TCS', 'INFY', 'ICICIBANK', 'SBIN', 'TATASTEEL',
          'TATAMOTORS', 'AXISBANK', 'WIPRO', 'LT', 'KOTAKBANK']
UA = {'User-Agent': 'Mozilla/5.0'}


def api(path):
    req = urllib.request.Request(f'https://huggingface.co/api/datasets/{REPO}/tree/main/{path}', headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def dl(url, dest):
    tmp = dest + '.tmp'
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, 'wb') as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    os.replace(tmp, dest)


def done_keys():
    d = set()
    if os.path.exists(MAN):
        for line in open(MAN):
            try:
                j = json.loads(line)
                if j['status'] == 'ok':
                    d.add(j['key'])
            except Exception:
                pass
    return d


def mark(key, status, mb=0):
    with open(MAN, 'a') as f:
        f.write(json.dumps({'key': key, 'status': status, 'mb': round(mb, 2)}) + '\n')


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if mode == 'inspect':
        import pandas as pd
        p = os.path.join(OUT, 'RELIANCE')
        f = sorted(os.listdir(p))[len(os.listdir(p)) // 2]
        df = pd.read_parquet(os.path.join(p, f))
        print(f, len(df))
        print(df.head(3).to_string())
        print(df.dtypes.to_dict())
        print('minutes/day sample:', df[df.trading_day == df.trading_day.iloc[0]].shape if 'trading_day' in df else '?')
        return
    keys = done_keys()
    total_mb = 0
    for stock in STOCKS:
        try:
            files = api(f'stocks_options/{stock}')
        except Exception as e:
            print(stock, 'NO FOLDER', e, flush=True)
            continue
        for f in files:
            name = f['path'].split('/')[-1]
            dest = os.path.join(OUT, stock, name)
            key = f'{stock}/{name}'
            if key in keys:
                continue
            os.makedirs(os.path.join(OUT, stock), exist_ok=True)
            try:
                dl(f'https://huggingface.co/datasets/{REPO}/resolve/main/{f["path"]}', dest)
                mb = os.path.getsize(dest) / 1e6
                mark(key, 'ok', mb)
                total_mb += mb
                if total_mb > 400:
                    time.sleep(0.5)
            except Exception as e:
                mark(key, 'err', 0)
                print(key, 'ERR', e, flush=True)
            time.sleep(0.3)
        print(stock, 'done', flush=True)
    print('ALL DONE', flush=True)


if __name__ == '__main__':
    main()
