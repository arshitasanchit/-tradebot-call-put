#!/usr/bin/env python3
"""exp465 — OUT-OF-SAMPLE EXAM: baked rules on ZENODO 2017-2020 (user order).
Baked rules run on data-years NEVER engine-tested before:
  - BREAKOUT max-3 (baked #1+#2) on NIFTY king days 2017-2020
  - SWING SW-0.5 1-lot (baked #3) on same days
Zenodo format: per-strike files (NIFTY11350CE.txt / 'CE 8800'), rows
  SYM,date,time,O,H,L,C,volume — SPARSE (only traded minutes).
King days: exp436_expiry_days_NIFTY.csv (true expiry dates, 2015-2026).
Spot: india_1min/NIFTY50_1min_YYYY.csv (full 1-min).
Engine adaptation (disclosed): premium(t) = last traded close <= t (sparse).
Lot 25 (repo convention as exp438-464, cross-era comparable), V.cost full.
Success bar: all-years positive for BOTH systems, compare per-day vs 2020-24.
"""
import os, sys, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
ZEN = os.path.join(BASE, 'data', 'zenodo_2017_2020', 'Nifty Options Data')
CAL = os.path.join(BASE, 'data', 'exp436_expiry_days', 'exp436_expiry_days_NIFTY.csv')
SPOTD = os.path.join(BASE, '..', '..', 'harness', 'data', 'india_1min')
OUTD = V.OUTD
LOT = 25

SYM_RE = re.compile(r'^(?:NIFTY)?(\d+)(CE|PE)$|^CE (\d+)$|^PE (\d+)$')


def king_dates():
    df = pd.read_csv(CAL)
    df['date'] = pd.to_datetime(df['date'])
    sub = df[(df['date'] >= '2017-01-01') & (df['date'] <= '2020-12-31')]
    return {d.strftime('%Y-%m-%d') for d in sub['date']}


def minutes(h):
    return int(h[:2]) * 60 + int(h[3:5])


def scan(kingset):
    """Parse all zenodo files; keep rows for king dates. -> {date:{sym:[(tmin,close)]}}"""
    prem = {}
    files = glob.glob(os.path.join(ZEN, '**', '*.txt'), recursive=True) + \
            glob.glob(os.path.join(ZEN, '**', '*.csv'), recursive=True)
    n = 0
    for f in files:
        try:
            with open(f, errors='ignore') as fh:
                base = None
                for line in fh:
                    parts = line.strip().split(',')
                    if len(parts) < 7:
                        continue
                    sym = parts[0]
                    d = parts[1].replace('/', '-')
                    if d not in kingset:
                        continue
                    if base is None:
                        m = re.match(r'^(?:NIFTY)?(\d+)(CE|PE)$', sym)
                        if m:
                            base = f"{m.group(1)}{m.group(2)}"
                        else:
                            m2 = re.match(r'^(CE|PE)\s+(\d+)$', sym)
                            if m2:
                                base = f"{m2.group(2)}{m2.group(1)}"
                            else:
                                base = sym
                    hm = parts[2][:5]
                    try:
                        c = float(parts[6])
                    except Exception:
                        continue
                    if c <= 0:
                        continue
                    prem.setdefault(d, {}).setdefault(base, []).append((minutes(hm), c))
        except Exception:
            continue
        n += 1
    # sort bars per symbol
    for d in prem:
        for s in prem[d]:
            prem[d][s].sort()
    print(f'scanned {n} files, days with data: {len(prem)}', flush=True)
    return prem


def spot_map(date):
    d = pd.Timestamp(date)
    f = os.path.join(SPOTD, f'NIFTY50_1min_{d.year}.csv')
    if not os.path.exists(f):
        f = os.path.join(SPOTD, f'nifty_1min_2015-01_2024-03_sandeepkapri.csv')
        if not os.path.exists(f):
            return None
    df = pd.read_csv(f)
    col = 'Timestamp' if 'Timestamp' in df.columns else 'Date'
    ts = df[col].astype(str)
    if col == 'Timestamp':
        day = ts.str[:10] == date
        sub = df[day]
        if sub.empty:
            return None
        hm = sub['Timestamp'].str[11:16]
        return dict(zip(hm, sub['Close'].astype(float)))
    return None


def prem_at(bars, t):
    """last traded close <= t (t in minutes); None if none."""
    lo, hi, ans = 0, len(bars) - 1, None
    while lo <= hi:
        mid = (lo + hi) // 2
        if bars[mid][0] <= t:
            ans = bars[mid][1]
            lo = mid + 1
        else:
            hi = mid - 1
    return ans


def run_day(pday, spot, ce_st_list):
    """returns list of trades for both engines on one king day."""
    spot_s = pd.Series(spot).sort_index()
    hms = sorted(spot_s.index)
    if len(hms) < 100:
        return []
    openp = spot_s.get('09:15', spot_s.iloc[0])
    strikes = sorted({s[:-2] for s in pday if s[-2:] in ('CE', 'PE')})
    if not strikes:
        return []
    K = min(strikes, key=lambda s: abs(float(s) - float(openp)))
    ce_b, pe_b = pday.get(f'{K}CE', []), pday.get(f'{K}PE', [])
    if len(ce_b) < 8 or len(pe_b) < 8:
        return []
    before = lambda t: next((h for h in reversed(hms) if h <= t), None)
    trades = []

    def get_prem(side, t):
        bars = pday.get(f'{K}{side}')
        if not bars:
            return None
        return prem_at(bars, minutes(t))

    # BREAKOUT max-3
    n = 0
    cursor = '09:50'
    while n < 3:
        box_from = before((pd.Timestamp(f'2000-01-01 {cursor}') - pd.Timedelta(minutes=30)).strftime('%H:%M')) or hms[0]
        seg = spot_s.loc[box_from:cursor]
        if seg.empty:
            break
        hi, lo = seg.max(), seg.min()
        five = [h for h in hms if cursor <= h <= '14:30']
        sig = None
        for j in range(4, len(five)):
            w = five[j - 4:j + 1]
            cs = [spot_s.get(h) for h in w]
            if None in cs:
                continue
            side = 'CE' if (cs[-1] > hi and cs[-2] <= hi) else ('PE' if (cs[-1] < lo and cs[-2] >= lo) else None)
            if side:
                sig = (side, w[-1])
                break
        if sig is None:
            break
        side, et = sig
        ep = get_prem(side, et)
        if not ep or ep <= 0:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        hms2 = [h for h in hms if h > et]
        tgt = c2c = None
        for h in hms2:
            p = get_prem(side, h)
            if p is None:
                continue
            if tgt is None and p >= ep * 2:
                tgt = h
            if c2c is None and p <= ep:
                c2c = h
            if tgt and c2c:
                break
        xt = tgt or c2c or before('15:25')
        xp = get_prem(side, xt) if xt else None
        if not xp or xp <= 0:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        rs = (xp - ep) * LOT - V.cost(ep, xp, LOT)
        trades.append({'sys': 'BRK-OS', 'side': side, 'K': float(K), 'et': et, 'ep': round(ep, 2),
                       'xt': xt, 'xp': round(xp, 2), 'rs': round(rs, 2), 'n': n + 1})
        n += 1
        cursor = xt if xt else (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')

    # SWING SW-0.5 (1 lot, cap 15)
    n = 0
    cursor = '09:50'
    while n < 15:
        win = [h for h in hms if hms[0] <= h <= cursor]
        if len(win) < 6:
            break
        last30 = [h for h in win if minutes(cursor) - minutes(h) <= 30]
        rh = max(spot_s.get(h) for h in last30 if spot_s.get(h) is not None)
        rl = min(spot_s.get(h) for h in last30 if spot_s.get(h) is not None)
        fwd = [h for h in hms if h >= cursor]
        sig = None
        for h in fwd:
            p = spot_s.get(h)
            if p is None:
                continue
            if p <= rh * (1 - 0.005):
                sig = ('CE', h)
                break
            if p >= rl * (1 + 0.005):
                sig = ('PE', h)
                break
        if sig is None:
            break
        side, et = sig
        ep = get_prem(side, et)
        if not ep or ep <= 0:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        hms2 = [h for h in hms if h > et]
        tgt = c2c = None
        for h in hms2:
            p = get_prem(side, h)
            if p is None:
                continue
            if tgt is None and p >= ep * 2:
                tgt = h
            if c2c is None and p <= ep:
                c2c = h
            if tgt and c2c:
                break
        xt = tgt or c2c or before('15:25')
        xp = get_prem(side, xt) if xt else None
        if not xp or xp <= 0:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        rs = (xp - ep) * LOT - V.cost(ep, xp, LOT)
        trades.append({'sys': 'SW-OS', 'side': side, 'K': float(K), 'et': et, 'ep': round(ep, 2),
                       'xt': xt, 'xp': round(xp, 2), 'rs': round(rs, 2), 'n': n + 1})
        n += 1
        cursor = xt
    return trades


def main():
    kingset = king_dates()
    prem = scan(kingset)
    tf = open(os.path.join(OUTD, 'exp465_trades.jsonl'), 'w')
    results = {}
    done = 0
    for date in sorted(prem.keys()):
        spot = spot_map(date)
        if not spot:
            continue
        pday = prem[date]
        try:
            trades = run_day(pday, spot, None)
        except Exception as e:
            continue
        for t in trades:
            t['date'] = date
            t['key'] = f'NIFTY|{date}'
            tf.write(json.dumps(t, ensure_ascii=False) + '\n')
        done += 1
    tf.close()
    print(f'days run: {done}', flush=True)
    df = pd.read_json(os.path.join(OUTD, 'exp465_trades.jsonl'), lines=True)
    if df.empty:
        print('NO TRADES')
        return
    res = {}
    for sysname, sub in df.groupby('sys'):
        d = sub.groupby('key')['rs'].sum()
        res[sysname] = {'n': len(sub), 'total': round(sub['rs'].sum(), 0),
                        'mean': round(sub['rs'].mean(), 1), 'days': len(d),
                        'per_day': round(d.mean(), 0),
                        'lossday_%': round(100 * (d < 0).mean(), 1),
                        'worst_day': round(d.min(), 0),
                        'years': {y: round(v, 0) for y, v in sub.assign(yr=pd.to_datetime(sub['date']).dt.year.astype(str)).groupby('yr')['rs'].sum().items()}}
    with open(os.path.join(OUTD, 'exp465_results.json'), 'w') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
