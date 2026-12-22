#!/usr/bin/env python3
"""exp441f_universal.py — FINAL EXAM backtest (T1-T8 + N13-N36 variants) on KING DAYS.
Universal engine, chunked + resume-safe (progress ledger = exp441f_progress.jsonl).
Stage A data: Kaggle full-chain 1-min (NIFTY 2020-2024, BANKNIFTY 2020-2024), OI included.
King days (era-correct): NIFTY = Thursday weekly era | BANKNIFTY = Thursday till
2023-09-05, Wednesday 2023-09-06 -> 2024-12-31.
Tests (pre-registered; matrix + exp441e deltas):
  T1 gapdown-PE (gap<=-0.3%): entry 09:20 [A] and 09:45 [B] (N14), ATM PE
  T2 dip-CE: spot dips >=0.3% from running high (after 09:30) -> ATM CE
  T3 straddle buy ATM 09:20: exits 15:25 / 15:15 (N13) / 14:00-profit-book (N17)
  T4 momentum-OTM (N21): |ret 09:15->09:45| >=0.2% -> OTM(1 step) same side @09:45
  T5 breakout trigger (N20/N15): after 09:45 first 5-min close breaks 09:15-09:45
     range -> ATM same side (entry at that close)
  T6 afternoon-lottery (N21/N35): 13:30->14:30 |ret|>=0.3% -> ATM-3 OTM @14:30, exit 15:15
  T7 pin measure (N16/N27): final spot vs max-OI strike + ATM straddle, log-only
  T8 OI-momentum measure: ATM-strike OI change 09:20->12:00, log-only
Exit variants for T1/T2/T5: X1=15:25, X2=15:15, X3=C2C-stop (N18) else 15:25.
Costs: Rs20/leg + 0.05% exch + 0.0625% STT-sell + 18% GST. Buy-only. Fixed-strike K0.
"""
import os, re, json, glob, sys
import pandas as pd
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KAG = os.path.join(REPO, 'bot2', 'harness', 'data', 'kaggle_2020_2024')
OUTD = os.path.join(REPO, 'bot2', 'harness', 'data')
TRADES = os.path.join(OUTD, 'exp441f_trades.jsonl')
PROG = os.path.join(OUTD, 'exp441f_progress.jsonl')
BRK, EXCH, STT, GST = 20.0, 0.0005, 0.000625, 0.18
SYM_RE = re.compile(r'^(?:NIFTY|BANKNIFTY)(\d{2})([A-Z]{3})(\d{2})(\d+)(CE|PE)$')
MON = {'JAN': '01', 'FEB': '02', 'MAR': '03', 'APR': '04', 'MAY': '05', 'JUN': '06',
       'JUL': '07', 'AUG': '08', 'SEP': '09', 'OCT': '10', 'NOV': '11', 'DEC': '12'}

def king_day(instrument, date):
    dow = pd.Timestamp(date).day_of_week
    if instrument == 'NIFTY':
        return dow == 3
    if date <= '2023-09-05':
        return dow == 3
    return dow == 2

def cost(entry, exit_, lot, legs=1):
    exch = EXCH * (entry + exit_) * lot * legs
    stt = STT * exit_ * lot * legs
    gst = GST * (BRK * legs + exch)
    return BRK * legs + exch + stt + gst

def lot_size(instrument, date):
    if instrument == 'NIFTY':
        return 75 if date >= '2024-12-01' else 25
    return 15 if date >= '2023-07-01' else 25

def eligible_files(instrument):
    sub = 'nifty' if instrument == 'NIFTY' else 'banknifty'
    pat = os.path.join(KAG, f'{sub}_data', f'{sub}_options', '*', '*', f'{sub}_options_*.csv')
    out = []
    for f in sorted(glob.glob(pat)):
        m = re.search(r'_(\d{2})_(\d{2})_(\d{4})\.csv$', f)
        if not m:
            continue
        date = f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
        if king_day(instrument, date):
            out.append((date, f))
    return out

def spot_file(instrument, date):
    sub = 'nifty' if instrument == 'NIFTY' else 'banknifty'
    d = pd.Timestamp(date)
    p = os.path.join(KAG, f'{sub}_data', f'{sub}_spot', str(d.year), str(d.month),
                     f'{sub}_spot{d.day:02d}_{d.month:02d}_{d.year}.csv')
    return p if os.path.exists(p) else None

def load_day(opt_path, spot_path):
    df = pd.read_csv(opt_path, usecols=['time', 'symbol', 'close', 'oi'])
    m = df['symbol'].str.extract(SYM_RE)
    m.columns = ['dd', 'mm', 'yy', 'strike', 'cp']
    m['mm'] = m['mm'].map(MON)
    df = df.join(m)
    df = df.dropna(subset=['strike', 'mm'])
    df['strike'] = df['strike'].astype(float)
    df['cp'] = df['cp'].astype(str)
    df['exp'] = pd.to_datetime('20' + df['yy'] + '-' + df['mm'] + '-' + df['dd'])
    df = df[df['exp'] == df['exp'].min()]
    df['hm'] = df['time'].str.slice(0, 5)
    if spot_path:
        sp = pd.read_csv(spot_path)
        sp['hm'] = sp['time'].astype(str).str.slice(0, 5)
        smap = dict(zip(sp['hm'], sp['close'].astype(float)))
    else:
        smap = {}
    ce = df[df['cp'] == 'CE'].groupby('hm').apply(
        lambda g: dict(zip(g['strike'], zip(g['close'], g['oi']))), include_groups=False).to_dict()
    pe = df[df['cp'] == 'PE'].groupby('hm').apply(
        lambda g: dict(zip(g['strike'], zip(g['close'], g['oi']))), include_groups=False).to_dict()
    return ce, pe, smap

def px(side_maps, hm, K):
    v = side_maps.get(hm, {}).get(K)
    return v[0] if v else None

def oi(side_maps, hm, K):
    v = side_maps.get(hm, {}).get(K)
    return v[1] if v else None

def nearest(strikes, target):
    return min(strikes, key=lambda s: abs(s - target))

def run():
    done = set()
    if os.path.exists(PROG):
        with open(PROG) as fh:
            for line in fh:
                try:
                    done.add(json.loads(line)['key'])
                except Exception:
                    pass
    tf = open(TRADES, 'a')
    prev_spot_close = {}
    for instrument in ('NIFTY', 'BANKNIFTY'):
        files = eligible_files(instrument)
        print(f'{instrument}: {len(files)} king days', flush=True)
        for date, path in files:
            key = f'{instrument}|{date}'
            if key in done:
                continue
            try:
                ce, pe, smap = load_day(path, spot_file(instrument, date))
            except Exception as e:
                tf.write(json.dumps({'key': key, 'err': str(e)[:100]}) + '\n')
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'err'}) + '\n')
                continue
            spot = pd.Series(smap).sort_index()
            if len(spot) < 100 or not ce or not pe:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nodata'}) + '\n')
                continue
            lot = lot_size(instrument, date)
            s0920 = spot.get('09:20')
            s0915 = spot.get('09:15')
            if s0920 is None or s0915 is None:
                s0915 = spot.iloc[0]; s0920 = spot.iloc[min(5, len(spot) - 1)]
            ce_st = sorted(ce.get('09:20', {}))
            if not ce_st:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nostrikes'}) + '\n')
                continue
            K0 = nearest(ce_st, s0920)
            step = float(np.median(np.diff(ce_st))) if len(ce_st) > 1 else 50.0
            pclose = prev_spot_close.get(instrument)
            prev_spot_close[instrument] = spot.iloc[-1]
            gap = (s0920 / pclose - 1) * 100 if pclose else None
            recs = []

            def emit(test, side, K, et, ep, xt, xp, note=''):
                if ep is None or xp is None or ep <= 0 or xp <= 0:
                    return
                pts = (xp - ep) * (1 if side == 'CE' else 1)
                rs = pts * lot - cost(ep, xp, lot)
                recs.append({'test': test, 'date': date, 'inst': instrument, 'side': side,
                             'K': K, 'et': et, 'ep': round(ep, 2), 'xt': xt,
                             'xp': round(xp, 2), 'pts': round(pts, 2),
                             'rs': round(rs, 2), 'gap': gap, 'note': note})

            hms = sorted(spot.index)
            def after(t):
                return next((h for h in hms if h >= t), None)
            def before(t):
                return next((h for h in reversed(hms) if h <= t), None)
            def lastpx(hm):
                return spot.get(hm)

            e1 = '09:20'
            if gap is not None and gap <= -0.3:
                K1 = K0
                ep = px(pe, e1, K1)
                e2 = after('09:45'); ep2 = px(pe, e2, K1) if e2 else None
                for tag, et, epv in (('A', e1, ep), ('B', e2, ep2)):
                    if epv:
                        xt = before('15:25'); emit('T1', 'PE', K1, et, epv, xt, px(pe, xt, K1), tag)
                        xt2 = before('15:15'); emit('T1', 'PE', K1, et, epv, xt2, px(pe, xt2, K1), tag + '-X2')
                        c2c = epv
                        xt3 = c2c and next((h for h in hms if h > et and (px(pe, h, K1) or 0) <= c2c), before('15:25'))
                        if xt3:
                            emit('T1', 'PE', K1, et, epv, xt3, px(pe, xt3, K1), tag + '-X3')

            runhi = s0915
            dip_et = dip_ep = None
            for h in hms:
                if h < '09:30':
                    runhi = max(runhi, spot.get(h, runhi)); continue
                sp_h = spot.get(h)
                if sp_h is None:
                    continue
                if dip_et is None and sp_h <= runhi * 0.997 and h >= '09:30':
                    dip_et = h
                runhi = max(runhi, sp_h)
            if dip_et:
                K2 = nearest(ce_st, lastpx(dip_et) or s0920)
                ep = px(ce, dip_et, K2)
                if ep:
                    for tag, xt in (('A', before('15:25')), ('X2', before('15:15'))):
                        emit('T2', 'CE', K2, dip_et, ep, xt, px(ce, xt, K2), tag)
                    xt3 = next((h for h in hms if h > dip_et and (px(ce, h, K2) or 0) <= ep), before('15:25'))
                    if xt3:
                        emit('T2', 'CE', K2, dip_et, ep, xt3, px(ce, xt3, K2), 'X3')

            c920 = px(ce, '09:20', K0); p920 = px(pe, '09:20', K0)
            if c920 and p920:
                comb = c920 + p920
                for tag, xt in (('A', before('15:25')), ('X2', before('15:15'))):
                    emit('T3', 'CE+PE', K0, '09:20', comb, xt,
                         (px(ce, xt, K0) or 0) + (px(pe, xt, K0) or 0), tag)
                x14 = before('14:00'); c14 = px(ce, x14, K0); p14 = px(pe, x14, K0)
                if c14 and p14 and c14 + p14 < comb:
                    emit('T3', 'CE+PE', K0, '09:20', comb, x14, c14 + p14, 'N17')

            r1545 = (spot.get('09:45', s0920) / s0915 - 1) * 100
            if abs(r1545) >= 0.2:
                K4 = K0 + (1 if r1545 > 0 else -1) * step
                e = after('09:45')
                side = 'CE' if r1545 > 0 else 'PE'
                ep = px(ce if side == 'CE' else pe, e, K4)
                if ep:
                    emit('T4', side, K4, e, ep, before('15:25'), px(ce if side == 'CE' else pe, before('15:25'), K4), 'N21')

            if '09:45' in spot.index:
                seg = spot.loc['09:15':'09:45']
                hi, lo = seg.max(), seg.min()
                five = [h for h in hms if '09:50' <= h <= '11:30']
                for i in range(4, len(five)):
                    w = five[i - 4:i + 1]
                    cs = [spot.get(h) for h in w]
                    if None in cs:
                        continue
                    if cs[-1] > hi and cs[-2] <= hi:
                        K5 = nearest(ce_st, cs[-1])
                        ep = px(ce, w[-1], K5)
                        if ep:
                            emit('T5', 'CE', K5, w[-1], ep, before('15:25'), px(ce, before('15:25'), K5), 'N20')
                        break
                    if cs[-1] < lo and cs[-2] >= lo:
                        K5 = nearest(ce_st, cs[-1])
                        ep = px(pe, w[-1], K5)
                        if ep:
                            emit('T5', 'PE', K5, w[-1], ep, before('15:25'), px(pe, before('15:25'), K5), 'N20')
                        break

            if '13:30' in spot.index and '14:30' in spot.index:
                r = (spot.get('14:30') / spot.get('13:30') - 1) * 100
                if abs(r) >= 0.3:
                    K6 = K0 + (3 if r > 0 else -3) * step
                    side = 'CE' if r > 0 else 'PE'
                    mp = ce if side == 'CE' else pe
                    ep = px(mp, '14:30', K6)
                    if ep:
                        emit('T6', side, K6, '14:30', ep, before('15:15'), px(mp, before('15:15'), K6), 'N21/N35')

            o_atm_0920 = oi(ce, '09:20', K0) or 0
            o_atm_1200 = oi(ce, '12:00', K0) or o_atm_0920
            close1515 = spot.get('15:15', spot.iloc[-1])
            cstr = sorted(ce.get(before('15:25') or '15:25', {}))
            maxoi_K = None
            if cstr:
                maxoi_K = max(cstr, key=lambda s: (ce.get(before('15:25')) or {}).get(s, (0, 0))[1])
            recs.append({'test': 'T7pin', 'date': date, 'inst': instrument,
                         'close': close1515, 'maxoi_K': maxoi_K,
                         'pin_dist': round(close1515 - maxoi_K, 1) if maxoi_K else None,
                         'atm_K': K0, 'step': step})
            recs.append({'test': 'T8oi', 'date': date, 'inst': instrument,
                         'oi_0920': o_atm_0920, 'oi_1200': o_atm_1200, 'K': K0,
                         'gap': gap})
            for r in recs:
                r['key'] = key
                tf.write(json.dumps(r, ensure_ascii=False) + '\n')
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok', 'n': len(recs)}) + '\n')
            if len(done) % 10 == 0:
                print(f'{instrument} {date} ok ({len(done)} done)', flush=True)
    tf.close()
    print('ALL_DONE', flush=True)

if __name__ == '__main__':
    run()
