#!/usr/bin/env python3
"""exp446B.py — dhan-side confirm of portable Bot-1 rules (R2/R3 prev-day-gap,
R8 round-near). OHLC-only rules (doji/csd/rsi) not computable on dhan spot.
Recomputes BASE breakout trade per king day (exp445B logic) + features.
"""
import os, json, glob, gzip
import numpy as np
import pandas as pd

REPO = '/workspace/github__arshitasanchit__-tradebot-call-put'
ROLL = os.path.join(REPO, 'bot2', 'harness', 'data', 'dhan_rolling', 'extracted', 'rolling')
OUTD = os.path.join(REPO, 'bot2', 'harness', 'data')
FEAT = os.path.join(OUTD, 'exp446B_features.jsonl')
PROG = os.path.join(OUTD, 'exp446B_progress.jsonl')


def king_day(inst, date):
    dow = pd.Timestamp(date).day_of_week
    if date <= '2025-08-31':
        return dow == (3 if inst == 'NIFTY' else 1)
    return dow == (1 if inst == 'NIFTY' else 3)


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
            m.setdefault(hhmm[i], {})[float(s['strike'][i])] = float(s['close'][i])
            if s.get('spot') and s['spot'][i] is not None:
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
    ff = open(FEAT, 'a')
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
        dates = list(cl.index)
        for f in files:
            date = os.path.basename(f)[len(inst) + 1:len(inst) + 11]
            key = f'{inst}|{date}'
            if not king_day(inst, date) or key in done:
                continue
            try:
                ce, pe, smap = load_day(f)
            except Exception:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'err'}) + '\n')
                continue
            spot = pd.Series(smap).sort_index()
            if len(spot) < 100 or not ce:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nodata'}) + '\n')
                continue
            ce_st = sorted(ce.get('09:20', {}))
            if not ce_st:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nostrikes'}) + '\n')
                continue
            hms = sorted(spot.index)
            before = lambda t: next((h for h in reversed(hms) if h <= t), None)
            seg = spot.loc['09:15':'09:45']
            if seg.empty or '09:45' not in spot.index:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nobox'}) + '\n')
                continue
            hi, lo = seg.max(), seg.min()
            five = [h for h in hms if '09:50' <= h <= '14:30']
            sig = None
            for i in range(4, len(five)):
                w = five[i - 4:i + 1]
                cs = [spot.get(h) for h in w]
                if None in cs:
                    continue
                side = 'CE' if (cs[-1] > hi and cs[-2] <= hi) else ('PE' if (cs[-1] < lo and cs[-2] >= lo) else None)
                if side:
                    sig = (side, w[-1], cs[-1])
                    break
            if sig is None:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nosignal'}) + '\n')
                continue
            side, et0, sp0 = sig
            K = min(ce_st, key=lambda s: abs(s - sp0))
            mp = ce if side == 'CE' else pe
            ep0 = mp.get(et0, {}).get(K)
            if not ep0 or ep0 <= 0:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'noep0'}) + '\n')
                continue
            hms2 = [h for h in hms if h > et0]
            c2c = next((h for h in hms2 if (mp.get(h, {}).get(K) or 9e9) <= ep0), None)
            tgt = next((h for h in hms2 if (mp.get(h, {}).get(K) or 0) >= ep0 * 2), None)
            xt = tgt or c2c or before('15:25')
            xp = mp.get(xt, {}).get(K) if xt else None
            if xp is None or xp <= 0:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'noxp'}) + '\n')
                continue
            lot = 20 if date >= '2024-12-01' else 10
            rs_ = (xp - ep0) * lot - (20.0 + 0.0005 * (ep0 + xp) * lot + 0.000625 * xp * lot + 0.18 * (20.0 + 0.0005 * (ep0 + xp) * lot))
            i = dates.index(date) if date in dates else None
            prevchg = (cl.iloc[i] / cl.iloc[i - 1] - 1) * 100 if i is not None and i >= 1 else None
            rn = 25 if inst == 'NIFTY' else 100
            feat = {
                'key': key, 'inst': inst, 'date': date, 'side': side, 'et': et0,
                'rs': round(rs_, 2),
                'R2_crashfade': bool(side == 'PE' and prevchg is not None and prevchg <= -3.0),
                'R3_upgap': bool(side == 'PE' and prevchg is not None and prevchg >= 2.0 and et0 < '13:00'),
                'R8_round_near': bool(abs(sp0 - round(sp0 / 100.0) * 100) <= rn),
                'prevchg': round(prevchg, 2) if prevchg is not None else None,
            }
            ff.write(json.dumps(feat, ensure_ascii=False) + '\n')
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    ff.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    main()
