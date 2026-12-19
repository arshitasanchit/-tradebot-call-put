#!/usr/bin/env python3
"""exp442_stageB.py — cross-source validation on dhan (NIFTY+SENSEX 2021-2026).
Experiments: T5-X4 (breakout ATM, target 2x else C2C else 15:25) and
T1-bear50 (gapdown PE only when prev close < SMA50). Daily closes from dhan spot.
Resume-safe: exp442B_progress.jsonl.
"""
import os, json, glob, gzip
import pandas as pd
import numpy as np

REPO = '/workspace/github__arshitasanchit__-tradebot-call-put'
ROLL = os.path.join(REPO, 'bot2', 'harness', 'data', 'dhan_rolling', 'extracted', 'rolling')
OUTD = os.path.join(REPO, 'bot2', 'harness', 'data')
TRADES = os.path.join(OUTD, 'exp442B_trades.jsonl')
PROG = os.path.join(OUTD, 'exp442B_progress.jsonl')
BRK, EXCH, STT, GST = 20.0, 0.0005, 0.000625, 0.18

def king_day(inst, date):
    dow = pd.Timestamp(date).day_of_week
    if date <= '2025-08-31':
        return dow == (3 if inst == 'NIFTY' else 1)
    return dow == (1 if inst == 'NIFTY' else 3)

def cost(entry, exit_, lot, legs=1):
    exch = EXCH * (entry + exit_) * lot * legs
    stt = STT * exit_ * lot * legs
    gst = GST * (BRK * legs + exch)
    return BRK * legs + exch + stt + gst

def lot_size(inst, date):
    if inst == 'NIFTY':
        return 75 if date >= '2024-12-01' else 25
    return 20 if date >= '2024-12-01' else 10

def load_day(path):
    day = json.load(gzip.open(path))
    ce, pe, smap = {}, {}, {}
    for key, s in day['series'].items():
        side = 'CE' if key.endswith('_CALL') else ('PE' if key.endswith('_PUT') else None)
        if side is None:
            continue
        t = pd.to_datetime(pd.to_datetime(s['timestamp'], unit='s', utc=True)).tz_convert('Asia/Kolkata')
        hhmm = [x.strftime('%H:%M') for x in t] if hasattr(t, '__iter__') else [t.strftime('%H:%M')]
        m = ce if side == 'CE' else pe
        for i in range(len(s['strike'])):
            if s['strike'][i] is None or s['close'][i] is None:
                continue
            m.setdefault(hhmm[i], {})[float(s['strike'][i])] = (
                float(s['close'][i]), float(s['oi'][i]) if s.get('oi') and s['oi'][i] is not None else 0.0)
            if side == 'CE' and s.get('spot') and s['spot'][i] is not None:
                smap[hhmm[i]] = float(s['spot'][i])
    return ce, pe, smap

def main():
    done = set()
    if os.path.exists(PROG):
        for line in open(PROG):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    tf = open(TRADES, 'a')
    for inst in ('NIFTY', 'SENSEX'):
        files = sorted(glob.glob(os.path.join(ROLL, f'{inst}_*.json.gz')))
        closes = {}
        for f in files:
            date = os.path.basename(f)[len(inst) + 1:len(inst) + 11]
            try:
                d = json.load(gzip.open(f))
                for s in d['series'].values():
                    if s.get('spot') and s['spot']:
                        v = [x for x in s['spot'] if x is not None]
                        if v:
                            closes[date] = float(v[-1])
                        break
            except Exception:
                pass
        cl = pd.Series(closes).sort_index()
        sma50 = cl.rolling(50).mean()
        dates = list(cl.index)
        print(f'{inst}: {len(files)} files, {len(cl)} closes', flush=True)
        prev_close = None
        for f in files:
            date = os.path.basename(f)[len(inst) + 1:len(inst) + 11]
            key = f'{inst}|{date}'
            if not king_day(inst, date) or key in done:
                continue
            i = dates.index(date) if date in dates else None
            regime_bear50 = bool(i is not None and i >= 50 and cl.iloc[i - 1] < sma50.iloc[i - 1])
            try:
                ce, pe, smap = load_day(f)
            except Exception as e:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'err', 'e': str(e)[:60]}) + '\n')
                continue
            spot = pd.Series(smap).sort_index()
            if len(spot) < 100:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nodata'}) + '\n')
                continue
            lot = lot_size(inst, date)
            s0915 = spot.get('09:15', spot.iloc[0])
            s0920 = spot.get('09:20', spot.iloc[min(5, len(spot) - 1)])
            ce_st = sorted(ce.get('09:20', {}))
            if not ce_st:
                continue
            K0 = min(ce_st, key=lambda s: abs(s - s0920))
            step = float(np.median(np.diff(ce_st))) if len(ce_st) > 1 else 50.0
            gap = (s0920 / prev_close - 1) * 100 if prev_close else None
            prev_close = spot.iloc[-1]
            hms = sorted(spot.index)
            before = lambda t: next((h for h in reversed(hms) if h <= t), None)

            def emit(exp, side, K, et, ep, xt, xp, **extra):
                if ep is None or xp is None or ep <= 0 or xp <= 0:
                    return
                rs = (xp - ep) * lot - cost(ep, xp, lot)
                tf.write(json.dumps({'exp': exp, 'date': date, 'inst': inst, 'side': side,
                                     'K': K, 'et': et, 'ep': round(ep, 2), 'xt': xt,
                                     'xp': round(xp, 2), 'rs': round(rs, 2), 'gap': gap,
                                     'step': step, **extra}, ensure_ascii=False) + '\n')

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
                        hms2 = [h for h in hms if h > w[-1]]
                        c2c = next((h for h in hms2 if (mp.get(h, {}).get(K5, (None,))[0] or 9e9) <= ep), None)
                        tgt = next((h for h in hms2 if (mp.get(h, {}).get(K5, (None,))[0] or 0) >= ep * 2), None)
                        x25 = before('15:25')
                        xfin, xpfin = (tgt or c2c or x25), mp.get(tgt or c2c or x25, {}).get(K5, (None,))[0]
                        emit('T5-X4', side, K5, w[-1], ep, xfin, xpfin)
                    break

            if gap is not None and gap <= -0.3 and regime_bear50:
                ep = pe.get('09:20', {}).get(K0, (None,))[0]
                if ep:
                    x25 = before('15:25')
                    emit('T1-bear50', 'PE', K0, '09:20', ep, x25, pe.get(x25, {}).get(K0, (None,))[0])
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('ALL_DONE', flush=True)

if __name__ == '__main__':
    main()
