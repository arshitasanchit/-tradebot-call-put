#!/usr/bin/env python3
"""exp436: 10-year expiry-day dataset (NIFTY + BANKNIFTY, 2015-2026). v2
Fixes: dayfirst date parse (sandeepkapri), ISO expiry fallback (2024-07+ format),
ATM = nearest-strike-to-spot-open when OI=0 era, pandas-3.1.2 mixed date parse.
Output: bot2/harness/data/exp436_expiry_days/ (CSV per symbol + master JSON).
"""
import os, glob, json
import pandas as pd
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EOD = os.path.join(REPO, 'bot2', 'harness', 'data', 'india_eod_options')
SPOT = os.path.join(REPO, 'harness', 'data', 'india_1min')
OUT = os.path.join(REPO, 'bot2', 'harness', 'data', 'exp436_expiry_days')
CACHE = os.path.join(OUT, '_cache')
os.makedirs(CACHE, exist_ok=True)

SYMBOLS = ['NIFTY', 'BANKNIFTY']


def parse_dates_mixed(s):
    """ISO dates parse plain; dd-mm-yyyy parse dayfirst. (pandas 3.1.2 quirk:
    dayfirst=True corrupts ISO dates with day>12.)"""
    s = s.astype(str).str.slice(0, 10)
    iso = s.str.match(r'^\d{4}-')
    out = pd.to_datetime(s.where(iso, None), errors='coerce')
    dmy = s.where(~iso & s.str.match(r'^\d'), None)
    if dmy.notna().any():
        out = out.fillna(pd.to_datetime(dmy, dayfirst=True, errors='coerce'))
    return out


def day_ohlc_from_1min(symbol):
    cf = os.path.join(CACHE, f'spot_ohlc_{symbol}.csv')
    if os.path.exists(cf):
        return pd.read_csv(cf, parse_dates=['date'])
    files = sorted(glob.glob(os.path.join(SPOT, '*.csv')))
    rows = []
    for f in files:
        base = os.path.basename(f).upper()
        if not base.startswith(symbol):
            continue
        try:
            for chunk in pd.read_csv(f, chunksize=2_000_000, usecols=lambda c: c.lower() in
                                     ('date', 'datetime', 'timestamp', 'time', 'open', 'high', 'low', 'close')):
                chunk.columns = [c.lower() for c in chunk.columns]
                tcol = 'date' if 'date' in chunk.columns else ('datetime' if 'datetime' in chunk.columns
                        else ('timestamp' if 'timestamp' in chunk.columns else 'time'))
                dt = parse_dates_mixed(chunk[tcol])
                g = chunk.assign(date=dt).dropna(subset=['date']).groupby('date')
                rows.append(g.agg(open=('open', 'first'), high=('high', 'max'),
                                  low=('low', 'min'), close=('close', 'last')))
        except Exception as e:
            print('  spot skip', os.path.basename(f), e)
    df = pd.concat(rows).groupby(level=0).agg(
        open=('open', 'first'), high=('high', 'max'), low=('low', 'min'), close=('close', 'last'))
    df = df.reset_index()
    if 'index' in df.columns:
        df = df.rename(columns={'index': 'date'})
    df = df.drop_duplicates(subset='date').sort_values('date')
    df.to_csv(cf, index=False)
    return df


def expiry_days_eod(symbol, year, spot_open):
    rows = []
    for f in sorted(glob.glob(os.path.join(EOD, str(year), f'{symbol.lower()}_eod_*.csv.gz'))):
        try:
            df = pd.read_csv(f)
        except Exception as e:
            print('  eod skip', f, e)
            continue
        df.columns = [c.lower() for c in df.columns]
        if 'expiry' not in df.columns:
            continue
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        exp_dt = pd.to_datetime(df['expiry'], format='%d-%b-%Y', errors='coerce')
        exp_dt = exp_dt.fillna(pd.to_datetime(df['expiry'], errors='coerce'))
        mask = (exp_dt == df['date'])
        exp = df[mask]
        if exp.empty:
            continue
        for date, day in exp.groupby('date'):
            day = day.dropna(subset=['strike'])
            if day.empty:
                continue
            day['strike'] = day['strike'].astype(float)
            w = day.groupby('strike')['oi'].sum() + day.groupby('strike')['contracts'].sum() * 1000
            if w.max() > 0:
                atm = float(w.idxmax())
            else:
                so = spot_open.get(date)
                if so is None or (isinstance(so, float) and np.isnan(so)):
                    continue
                atm = float(min(day['strike'].unique(), key=lambda s: abs(s - so)))
            lo, hi = atm * 0.995, atm * 1.005
            row = {'date': date.strftime('%Y-%m-%d'), 'symbol': symbol, 'atm_strike': atm}
            for cp in ('CE', 'PE'):
                sub = day[day['cp'] == cp].groupby('strike')['close'].last()
                side = [s for s in sub.index if s != atm]
                target = hi if cp == 'CE' else lo
                otm = min(side, key=lambda s: abs(s - target)) if side else np.nan
                row[f'atm_{cp.lower()}'] = float(sub.get(atm, np.nan))
                row[f'otm05_{cp.lower()}'] = float(sub.get(otm, np.nan))
                row[f'otm05_strike_{cp.lower()}'] = otm
            row['n_contracts'] = int(day['contracts'].sum())
            row['oi_zero_era'] = bool(w.max() == 0)
            rows.append(row)
    return rows


def main():
    master = {'_comment': 'exp436 v2: 10y expiry-day dataset (2015-2026). ATM = max-OI strike '
                          '(OI era) or nearest-strike-to-spot-open (zero-OI era); spot OHLC from 1-min; '
                          'otm05 = 0.5% away strike close premium.',
              'symbols': {}}
    for symbol in SYMBOLS:
        out_csv = os.path.join(OUT, f'exp436_expiry_days_{symbol}.csv')
        spot = day_ohlc_from_1min(symbol)
        spot_open = dict(zip(spot['date'], spot['open']))
        all_rows = []
        years = sorted({os.path.basename(d) for d in glob.glob(os.path.join(EOD, '*')) if os.path.isdir(d)},
                       key=int)
        for year in years:
            cf = os.path.join(CACHE, f'{symbol}_{year}.csv')
            if os.path.exists(cf):
                yr = pd.read_csv(cf, parse_dates=['date'])
            else:
                yr = pd.DataFrame(expiry_days_eod(symbol, int(year), spot_open))
                yr.to_csv(cf, index=False)
            if yr.empty:
                continue
            all_rows.append(yr)
            print(symbol, year, len(yr), 'expiry days')
        if not all_rows:
            print(symbol, 'NO DATA')
            continue
        df = pd.concat(all_rows, ignore_index=True)
        df['date'] = pd.to_datetime(df['date'])
        df = df.drop_duplicates(subset=['date']).sort_values('date')
        df['weekday'] = df['date'].dt.day_name()
        spot_all = spot.drop_duplicates(subset='date').sort_values('date').set_index('date')
        prev_close = spot_all['close'].shift(1)
        df = df.join(spot_all, on='date')
        df['prev_close'] = df['date'].map(prev_close)
        df['gap_pct'] = (df['open'] / df['prev_close'] - 1) * 100
        df['range_pct'] = (df['high'] - df['low']) / df['open'] * 100
        df['close_chg_pct'] = (df['close'] / df['open'] - 1) * 100
        df.to_csv(out_csv, index=False)
        wd = df['weekday'].value_counts().to_dict()
        master['symbols'][symbol] = {
            'expiry_days': len(df),
            'first': str(df['date'].min().date()),
            'last': str(df['date'].max().date()),
            'by_weekday': wd,
            'gapdown_03pct_days': int((df['gap_pct'] <= -0.3).sum()),
            'dip_03pct_days': int((df['close_chg_pct'] <= -0.3).sum()),
            'file': os.path.relpath(out_csv, REPO),
        }
        print(symbol, 'TOTAL', len(df), wd)
    with open(os.path.join(OUT, 'exp436_master.json'), 'w') as fh:
        json.dump(master, fh, indent=1)
    print('DONE')


if __name__ == '__main__':
    main()
