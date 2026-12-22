#!/usr/bin/env python3
"""exp442_variants.py — deep-dive experiments (NO final verdict yet, user order).
On kaggle primary data (traded premiums). Pre-registered experiments:
  E1: T5 exit variants — A 15:25 | X2 15:15 | X3 C2C-stop | X4 target+100% else C2C else 15:25
  E2: T5 on BANKNIFTY with same variants (retry after Stage-A fail)
  E3: T1 gapdown-PE regime filters — bear20 / bear50 (close_prev < SMA) / weekdown
  E4: T2 dip-CE bull-regime filter (close_prev > SMA50)
  E5: T7/T8 measurement analysis (pin distance distribution, OI-change vs move)
Daily closes for regime: from kaggle spot files (last close per day).
Resume-safe: exp442_progress.jsonl.
"""
import os, re, json, glob
import pandas as pd
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KAG = os.path.join(REPO, 'bot2', 'harness', 'data', 'kaggle_2020_2024')
OUTD = os.path.join(REPO, 'bot2', 'harness', 'data')
TRADES = os.path.join(OUTD, 'exp442_trades.jsonl')
PROG = os.path.join(OUTD, 'exp442_progress.jsonl')
BRK, EXCH, STT, GST = 20.0, 0.0005, 0.000625, 0.18
SYM_RE = re.compile(r'^(?:NIFTY|BANKNIFTY)(\d{2})([A-Z]{3})(\d{2})(\d+)(CE|PE)$')
MON = {'JAN': '01', 'FEB': '02', 'MAR': '03', 'APR': '04', 'MAY': '05', 'JUN': '06',
       'JUL': '07', 'AUG': '08', 'SEP': '09', 'OCT': '10', 'NOV': '11', 'DEC': '12'}

def king_day(inst, date):
    dow = pd.Timestamp(date).day_of_week
    if inst == 'NIFTY':
        return dow == 3
    return dow == 3 if date <= '2023-09-05' else dow == 2

def cost(entry, exit_, lot, legs=1):
    exch = EXCH * (entry + exit_) * lot * legs
    stt = STT * exit_ * lot * legs
    gst = GST * (BRK * legs + exch)
    return BRK * legs + exch + stt + gst

def lot_size(inst, date):
    if inst == 'NIFTY':
        return 75 if date >= '2024-12-01' else 25
    return 15 if date >= '2023-07-01' else 25

def daily_closes(sub):
    """date -> last spot close, from kaggle spot per-day files."""
    out = {}
    for f in glob.glob(os.path.join(KAG, f'{sub}_data', f'{sub}_spot', '*', '*', f'{sub}_spot*.csv')):
        m = re.search(r'_spot(\d{2})_(\d{2})_(\d{4})\.csv$', f)
        if not m:
            continue
        date = f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
        try:
            df = pd.read_csv(f, usecols=['close'])
            out[date] = float(df['close'].iloc[-1])
        except Exception:
            pass
    return out

def eligible(inst):
    sub = 'nifty' if inst == 'NIFTY' else 'banknifty'
    out = []
    for f in sorted(glob.glob(os.path.join(KAG, f'{sub}_data', f'{sub}_options', '*', '*', f'{sub}_options_*.csv'))):
        m = re.search(r'_(\d{2})_(\d{2})_(\d{4})\.csv$', f)
        if not m:
            continue
        date = f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
        if king_day(inst, date):
            out.append((date, f))
    return out

def spot_file(inst, date):
    sub = 'nifty' if inst == 'NIFTY' else 'banknifty'
    d = pd.Timestamp(date)
    p = os.path.join(KAG, f'{sub}_data', f'{sub}_spot', str(d.year), str(d.month),
                     f'{sub}_spot{d.day:02d}_{d.month:02d}_{d.year}.csv')
    return p if os.path.exists(p) else None

def load_day(opt_path, spot_path):
    df = pd.read_csv(opt_path, usecols=['time', 'symbol', 'close', 'oi'])
    m = df['symbol'].str.extract(SYM_RE)
    m.columns = ['dd', 'mm', 'yy', 'strike', 'cp']
    m['mm'] = m['mm'].map(MON)
    df = df.join(m).dropna(subset=['strike', 'mm'])
    df['strike'] = df['strike'].astype(float)
    df['exp'] = pd.to_datetime('20' + df['yy'] + '-' + df['mm'] + '-' + df['dd'])
    df = df[df['exp'] == df['exp'].min()]
    df['hm'] = df['time'].str.slice(0, 5)
    sp = pd.read_csv(spot_path)
    sp['hm'] = sp['time'].astype(str).str.slice(0, 5)
    smap = dict(zip(sp['hm'], sp['close'].astype(float)))
    ce = df[df['cp'] == 'CE'].groupby('hm').apply(
        lambda g: dict(zip(g['strike'], zip(g['close'], g['oi']))), include_groups=False).to_dict()
    pe = df[df['cp'] == 'PE'].groupby('hm').apply(
        lambda g: dict(zip(g['strike'], zip(g['close'], g['oi']))), include_groups=False).to_dict()
    return ce, pe, smap

def run():
    done = set()
    if os.path.exists(PROG):
        for line in open(PROG):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    tf = open(TRADES, 'a')
    closes = {'NIFTY': daily_closes('nifty'), 'BANKNIFTY': daily_closes('banknifty')}
    print('daily closes:', {k: len(v) for k, v in closes.items()}, flush=True)
    for inst in ('NIFTY', 'BANKNIFTY'):
        cl = pd.Series(closes[inst]).sort_index()
        sma20 = cl.rolling(20).mean()
        sma50 = cl.rolling(50).mean()
        dates = list(cl.index)
        files = eligible(inst)
        print(f'{inst}: {len(files)} king days', flush=True)
        for date, path in files:
            key = f'{inst}|{date}'
            if key in done:
                continue
            i = dates.index(date) if date in dates else None
            regime = {}
            if i is not None and i >= 50:
                c = cl.iloc[i - 1]
                regime = {'bear20': bool(c < sma20.iloc[i - 1]),
                          'bear50': bool(c < sma50.iloc[i - 1]),
                          'weekdown': bool(i >= 5 and cl.iloc[i - 1] < cl.iloc[i - 5]),
                          'bull50': bool(c > sma50.iloc[i - 1])}
            try:
                ce, pe, smap = load_day(path, spot_file(inst, date))
            except Exception as e:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'err', 'e': str(e)[:60]}) + '\n')
                continue
            spot = pd.Series(smap).sort_index()
            if len(spot) < 100 or not ce:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nodata'}) + '\n')
                continue
            lot = lot_size(inst, date)
            s0915 = spot.get('09:15', spot.iloc[0])
            s0920 = spot.get('09:20', spot.iloc[min(5, len(spot) - 1)])
            ce_st = sorted(ce.get('09:20', {}))
            if not ce_st:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nostrikes'}) + '\n')
                continue
            K0 = min(ce_st, key=lambda s: abs(s - s0920))
            hms = sorted(spot.index)
            before = lambda t: next((h for h in reversed(hms) if h <= t), None)
            after = lambda t: next((h for h in hms if h >= t), None)

            def emit(tag, side, K, et, ep, xt, xp):
                if ep is None or xp is None or ep <= 0 or xp <= 0:
                    return
                rs = (xp - ep) * lot - cost(ep, xp, lot)
                tf.write(json.dumps({'exp': tag, 'date': date, 'inst': inst, 'side': side,
                                     'K': K, 'et': et, 'ep': round(ep, 2), 'xt': xt,
                                     'xp': round(xp, 2), 'rs': round(rs, 2),
                                     'regime': regime, 'key': key}, ensure_ascii=False) + '\n')

            def var_exit(mp, et, ep, K):
                hms2 = [h for h in hms if h > et]
                c2c = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 9e9) <= ep), None)
                tgt = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 0) >= ep * 2), None)
                x25, x15 = before('15:25'), before('15:15')
                return {'A': (x25, mp.get(x25, {}).get(K, (None,))[0]),
                        'X2': (x15, mp.get(x15, {}).get(K, (None,))[0]),
                        'X3': (c2c or x25, mp.get(c2c or x25, {}).get(K, (None,))[0]),
                        'X4': ((tgt or c2c or x25), mp.get(tgt or c2c or x25, {}).get(K, (None,))[0])}

            # E1/E2: T5 with 4 exit variants (both instruments)
            if '09:45' in spot.index:
                seg = spot.loc['09:15':'09:45']
                hi, lo = seg.max(), seg.min()
                five = [h for h in hms if '09:50' <= h <= '11:30']
                for i5 in range(4, len(five)):
                    w = five[i5 - 4:i5 + 1]
                    cs = [spot.get(h) for h in w]
                    if None in cs:
                        continue
                    side = 'CE' if (cs[-1] > hi and cs[-2] <= hi) else ('PE' if (cs[-1] < lo and cs[-2] >= lo) else None)
                    if not side:
                        continue
                    K5 = min(ce_st, key=lambda s: abs(s - cs[-1]))
                    mp = ce if side == 'CE' else pe
                    ep = mp.get(w[-1], {}).get(K5, (None,))[0]
                    if ep:
                        for tag, (xt, xp) in var_exit(mp, w[-1], ep, K5).items():
                            emit(f'E1-T5{inst[0]}-{tag}', side, K5, w[-1], ep, xt, xp)
                    break

            # E3: T1 with regime filters (NIFTY + BN)
            prev_close = cl.iloc[i - 1] if i is not None and i >= 1 else None
            gap = (s0920 / prev_close - 1) * 100 if prev_close else None
            if gap is not None and gap <= -0.3:
                ep = pe.get('09:20', {}).get(K0, (None,))[0]
                if ep:
                    for f_key in ('bear20', 'bear50', 'weekdown', 'ALL'):
                        if f_key != 'ALL' and not regime.get(f_key):
                            continue
                        for tag, xt in (('A', before('15:25')), ('X2', before('15:15'))):
                            emit(f'E3-T1-{f_key}', 'PE', K0, '09:20', ep, xt,
                                 pe.get(xt, {}).get(K0, (None,))[0], )

            # E4: T2 dip-CE only in bull50 regime
            runhi = s0915; dip_et = None
            for h in hms:
                sp_h = spot.get(h)
                if sp_h is None:
                    continue
                if dip_et is None and h >= '09:30' and sp_h <= runhi * 0.997:
                    dip_et = h
                runhi = max(runhi, sp_h)
            if dip_et and regime.get('bull50'):
                K2 = min(ce_st, key=lambda s: abs(s - (spot.get(dip_et) or s0920)))
                ep = ce.get(dip_et, {}).get(K2, (None,))[0]
                if ep:
                    for tag, xt in (('A', before('15:25')), ('X2', before('15:15'))):
                        emit(f'E4-T2-bull50-{tag}', 'CE', K2, dip_et, ep, xt,
                             ce.get(xt, {}).get(K2, (None,))[0])
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('ALL_DONE', flush=True)

if __name__ == '__main__':
    run()
