#!/usr/bin/env python3
"""exp441f_stageC.py — zenodo 2017-2020 NIFTY king days (monthly era + weekly era).
SACH: zenodo = sparse traded-minutes only -> fixed-time tests only (T1 gapdown-PE,
T3 straddle); trigger/intraday tests NOT genuine here (skip, logged as limitation).
King days: <2019-02-11 = monthly last-Thursday; >=2019-02-11 = weekly Thursday.
Spot: nifty_1min_sandeepkapri (dd-mm-yyyy). Costs same master model. Lot 75.
"""
import os, re, glob, json
import pandas as pd
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ZEN = os.path.join(REPO, 'bot2', 'harness', 'data', 'zenodo_2017_2020', 'Nifty Options Data')
if not os.path.isdir(ZEN):
    ZEN = os.path.join(REPO, 'bot2', 'harness', 'data', 'zenodo_2017_2020', 'extracted', 'csv')
SPOT = os.path.join(REPO, 'harness', 'data', 'india_1min', 'nifty_1min_2015-01_2024-03_sandeepkapri.csv')
OUTD = os.path.join(REPO, 'bot2', 'harness', 'data')
TRADES = os.path.join(OUTD, 'exp441fC_trades.jsonl')
PROG = os.path.join(OUTD, 'exp441fC_progress.jsonl')
BRK, EXCH, STT, GST = 20.0, 0.0005, 0.000625, 0.18
LOT = 75
ROW_RE = re.compile(r'^(CE|PE)\s+(\d+),(\d{4})/(\d{2})/(\d{2}),(\d{2}:\d{2}),([\d.]+),')

def cost(entry, exit_, lot, legs=1):
    exch = EXCH * (entry + exit_) * lot * legs
    stt = STT * exit_ * lot * legs
    gst = GST * (BRK * legs + exch)
    return BRK * legs + exch + stt + gst

def king_days_from(dates):
    out = set()
    for d in dates:
        ts = pd.Timestamp(d)
        if ts.day_of_week != 3:
            continue
        if ts < pd.Timestamp('2019-02-11'):
            last = ts + pd.offsets.MonthEnd(0)
            lastthu = last - pd.offsets.Week(weekday=3)
            if lastthu.month != ts.month:
                lastthu -= pd.offsets.Week(4)
                if lastthu.month != ts.month:
                    lastthu += pd.offsets.Week(1)
            if ts == lastthu:
                out.add(d)
        else:
            out.add(d)
    return out

def main():
    spot = pd.read_csv(SPOT)
    spot['d'] = pd.to_datetime(spot['Date'], format='%d-%m-%Y').dt.strftime('%Y-%m-%d')
    spot['hm'] = spot['Time'].astype(str).str.slice(0, 5)
    spot_by_day = {d: g.set_index('hm')['Close'].astype(float) for d, g in spot.groupby('d')}

    chain = {}
    files = sorted(glob.glob(os.path.join(ZEN, '**', '*.txt'), recursive=True))
    print(f'{len(files)} strike-files', flush=True)
    for i, f in enumerate(files):
        base = os.path.basename(f)[:-4]
        m = re.match(r'^(CE|PE)\s+(\d+)$', base)
        if m:
            side, strike = m.group(1), float(m.group(2))
        else:
            m2 = re.match(r'^NIFTY(\d+)(CE|PE)$', base)
            if not m2:
                continue
            side, strike = m2.group(2), float(m2.group(1))
        try:
            df = pd.read_csv(f, names=['id', 'date', 'time', 'o', 'h', 'l', 'c', 'v'],
                             dtype=str, on_bad_lines='skip')
        except Exception:
            continue
        for _, row in df.iterrows():
            d, t, c = row.get('date'), row.get('time'), row.get('c')
            if not isinstance(d, str) or not isinstance(t, str) or not isinstance(c, str):
                continue
            mm = re.match(r'^(\d{4})/(\d{2})/(\d{2})$', d.strip())
            if not mm:
                continue
            try:
                cl = float(c)
            except ValueError:
                continue
            date = f'{mm.group(1)}-{mm.group(2)}-{mm.group(3)}'
            hm = t.strip()[:5]
            chain.setdefault(date, {'CE': {}, 'PE': {}})[side].setdefault(strike, {})[hm] = cl
        if i % 500 == 0:
            print(i, flush=True)

    kdays = sorted(king_days_from(chain.keys()))
    print(f'{len(kdays)} king days with option data', flush=True)
    tf = open(TRADES, 'w')
    prev_close = None
    n_ok = 0
    for date in kdays:
        sp = spot_by_day.get(date)
        if sp is None or len(sp) < 100:
            continue
        s0920 = sp.get('09:20', sp.iloc[min(5, len(sp) - 1)])
        gap = (s0920 / prev_close - 1) * 100 if prev_close else None
        prev_close = sp.iloc[-1]
        ch = chain[date]
        ce_st = sorted(ch['CE'])
        pe_st = sorted(ch['PE'])
        common = sorted(set(ce_st) & set(pe_st))
        if not common:
            continue
        K0 = min(common, key=lambda s: abs(s - s0920))

        def px(side, K, target, tol=3):
            mp = ch[side].get(K, {})
            best = None
            for hm, v in mp.items():
                t = int(hm[:2]) * 60 + int(hm[3:])
                tt = int(target[:2]) * 60 + int(target[3:])
                if abs(t - tt) <= tol:
                    if best is None or abs(t - tt) < best[0]:
                        best = (abs(t - tt), v)
            return best[1] if best else None

        recs = []

        def emit(test, side, K, et, ep, xt, xp, note=''):
            if ep is None or xp is None or ep <= 0 or xp <= 0:
                return
            rs = (xp - ep) * LOT - cost(ep, xp, LOT, legs=2 if test == 'T3' else 1)
            recs.append({'test': test, 'date': date, 'inst': 'NIFTY', 'side': side, 'K': K,
                         'et': et, 'ep': ep, 'xt': xt, 'xp': xp, 'rs': round(rs, 2),
                         'gap': gap, 'note': note})

        if gap is not None and gap <= -0.3:
            ep = px('PE', K0, '09:20')
            for tag, xt in (('A', '15:25'), ('X2', '15:15')):
                emit('T1', 'PE', K0, '09:20', ep, xt, px('PE', K0, xt), tag)
        cep = px('CE', K0, '09:20'); pep = px('PE', K0, '09:20')
        if cep and pep:
            comb = cep + pep
            for tag, xt in (('A', '15:25'), ('X2', '15:15')):
                xc = px('CE', K0, xt); xp_ = px('PE', K0, xt)
                if xc and xp_:
                    rs = (xc + xp_ - comb) * LOT - cost(comb, xc + xp_, LOT, legs=2)
                    recs.append({'test': 'T3', 'date': date, 'inst': 'NIFTY', 'side': 'CE+PE',
                                 'K': K0, 'et': '09:20', 'ep': comb, 'xt': xt, 'xp': xc + xp_,
                                 'rs': round(rs, 2), 'gap': gap, 'note': tag})
        for r in recs:
            r['key'] = f'NIFTY|{date}'
            tf.write(json.dumps(r, ensure_ascii=False) + '\n')
        n_ok += 1
        if n_ok % 20 == 0:
            print(date, n_ok, flush=True)
    tf.close()
    with open(PROG, 'w') as pf:
        pf.write(json.dumps({'status': 'done', 'days_ok': n_ok, 'days_total': len(kdays)}) + '\n')
    print('ALL_DONE', n_ok, flush=True)

if __name__ == '__main__':
    main()
