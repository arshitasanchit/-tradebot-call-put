#!/usr/bin/env python3
"""exp448.py — USER-ORDERED: N34 averaging test + N32 IV filter (IV computed via
Black-Scholes from premiums+spot; no IV data exists in any repo source) +
A9 event-day tagging. Kaggle primary, full costs.
  T1-N34 AVGDOWN: if premium <= 50% of entry, add 1 lot once; combined exit at
        2x-avg else C2C-avg else 15:25 (2 legs entry + 2 legs exit costs).
  T2-N32 IVCOLD: ATM-CE BS-IV at signal vs morning running max (09:15-09:45);
        rule claim: buy only when IV cooled -> skip if signal IV >= 0.99*max.
  T3-A9  EVENT days tagged on BASE trades (separate output using exp445 BASE).
"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp448_trades.jsonl')
PROG = os.path.join(OUTD, 'exp448_progress.jsonl')
EVENTS = {
    '2020-02-01', '2020-02-06', '2020-03-27', '2020-05-22', '2020-08-06', '2020-10-09', '2020-12-04',
    '2021-02-01', '2021-02-05', '2021-04-07', '2021-06-04', '2021-08-06', '2021-10-08', '2021-12-08',
    '2022-02-01', '2022-02-10', '2022-04-08', '2022-05-04', '2022-06-08', '2022-08-05', '2022-09-30', '2022-11-04', '2022-12-07',
    '2023-02-01', '2023-02-08', '2023-04-06', '2023-06-08', '2023-08-10', '2023-10-06', '2023-12-08',
    '2024-02-01', '2024-02-08', '2024-06-04', '2024-06-07', '2024-08-08', '2024-10-09', '2024-12-06',
}


def norm_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bs_call(S, K, T, r, sig):
    if T <= 0 or sig <= 0:
        return max(0.0, S - K)
    d1 = (math.log(S / K) + (r + sig * sig / 2) * T) / (sig * math.sqrt(T))
    d2 = d1 - sig * math.sqrt(T)
    return S * norm_cdf(d1) - K * math.exp(-r * T) * norm_cdf(d2)


def iv_call(price, S, K, T, r=0.065):
    if price <= 0 or S <= 0 or T <= 0:
        return None
    lo, hi = 0.01, 5.0
    for _ in range(60):
        mid = (lo + hi) / 2
        p = bs_call(S, K, T, r, mid)
        if p > price:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def mins(hm):
    return int(hm[:2]) * 60 + int(hm[3:5])


def run():
    done = set()
    if os.path.exists(PROG):
        for line in open(PROG):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    tf = open(TRADES, 'a')

    def emit(tag, date, inst, side, K, et, ep, xt, xp, lot, note=''):
        if ep is None or xp is None or ep <= 0 or xp <= 0:
            return
        rs = (xp - ep) * lot - V.cost(ep, xp, lot)
        row = {'exp': tag, 'date': date, 'inst': inst, 'side': side, 'K': K,
               'et': et, 'ep': round(ep, 2), 'xt': xt, 'xp': round(xp, 2),
               'rs': round(rs, 2), 'key': f'{inst}|{date}'}
        if note:
            row['note'] = note
        tf.write(json.dumps(row, ensure_ascii=False) + '\n')

    for inst in ('NIFTY', 'BANKNIFTY'):
        for date, path in V.eligible(inst):
            key = f'{inst}|{date}'
            if key in done:
                continue
            try:
                ce, pe, smap = V.load_day(path, V.spot_file(inst, date))
            except Exception:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'err'}) + '\n')
                continue
            spot = pd.Series(smap).sort_index()
            if len(spot) < 100 or not ce:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nodata'}) + '\n')
                continue
            lot = V.lot_size(inst, date)
            ce_st = sorted(ce.get('09:20', {}))
            if not ce_st:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nostrikes'}) + '\n')
                continue
            hms = sorted(spot.index)
            before = lambda t: next((h for h in reversed(hms) if h <= t), None)
            s0920 = spot.get('09:20', spot.iloc[0])
            K0 = min(ce_st, key=lambda s: abs(s - s0920))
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
            ep0 = mp.get(et0, {}).get(K, (None,))[0]
            if not ep0 or ep0 <= 0:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'noep0'}) + '\n')
                continue
            xt0, xp0 = None, None
            hms2 = [h for h in hms if h > et0]
            c2c = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 9e9) <= ep0), None)
            tgt = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 0) >= ep0 * 2), None)
            xt0 = tgt or c2c or before('15:25')
            xp0 = mp.get(xt0, {}).get(K, (None,))[0] if xt0 else None
            emit('BASE', date, inst, side, K, et0, ep0, xt0, xp0, lot)

            # T1-N34: averaging down at 50% drop (1 extra lot, once)
            ep1 = ep0
            ep2 = None
            xa = pa = None
            for h in hms2:
                p = mp.get(h, {}).get(K, (None,))[0]
                if p is None or p <= 0:
                    continue
                if ep2 is None:
                    if p <= ep1 * 0.5:
                        ep2 = p
                    elif p >= ep1 * 2:
                        xa, pa = h, p
                        break
                else:
                    avg = (ep1 + ep2) / 2
                    if p >= avg * 2:
                        xa, pa = h, p
                        break
                    if p <= avg:
                        xa, pa = h, p
                        break
            if xa is None:
                xa = before('15:25')
                pa = mp.get(xa, {}).get(K, (None,))[0]
            if ep2 is not None and pa and pa > 0:
                pnl = ((pa - ep1) + (pa - ep2)) * lot
                cst = V.cost(ep1, pa, lot) + V.cost(ep2, pa, lot)
                tf.write(json.dumps({'exp': 'AVGDOWN-N34', 'date': date, 'inst': inst,
                                     'side': side, 'K': K, 'et': et0, 'ep': round(ep1, 2),
                                     'xt': xa, 'xp': round(pa, 2), 'rs': round(pnl - cst, 2),
                                     'key': key, 'note': f'avg2@{round(ep2,2)}'},
                                    ensure_ascii=False) + '\n')
            else:
                emit('AVGDOWN-N34-noavg', date, inst, side, K, et0, ep0, xa, pa, lot)

            # T2-N32: IV cold filter (ATM CE IV, morning max vs signal)
            t_exp = 1.0
            ivmax = 0.0
            for h in hms:
                if '09:15' <= h <= '09:45':
                    p = ce.get(h, {}).get(K0, (None,))[0]
                    S = spot.get(h)
                    if p and S and p > 0:
                        T = max((990 - mins(h)) / (60.0 * 24 * 365), 1 / (60.0 * 24 * 365))
                        iv = iv_call(p, S, K0, T)
                        if iv:
                            ivmax = max(ivmax, iv)
            iv_sig = None
            p_sig = ce.get(et0, {}).get(K0, (None,))[0]
            if p_sig and p_sig > 0:
                T = max((990 - mins(et0)) / (60.0 * 24 * 365), 1 / (60.0 * 24 * 365))
                iv_sig = iv_call(p_sig, spot.get(et0, sp0), K0, T)
            iv_cold = bool(iv_sig and ivmax and iv_sig < 0.99 * ivmax)
            tf.write(json.dumps({'exp': 'IV-MEASURE', 'date': date, 'inst': inst,
                                 'key': key, 'iv_sig': round(iv_sig, 3) if iv_sig else None,
                                 'iv_max': round(ivmax, 3), 'iv_cold': iv_cold,
                                 'side': side, 'rs': round(
                                     (xp0 - ep0) * lot - V.cost(ep0, xp0, lot), 2) if xp0 else None},
                                ensure_ascii=False) + '\n')
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    run()
