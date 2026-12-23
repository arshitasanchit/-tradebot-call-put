#!/usr/bin/env python3
"""exp469 — STOCK OPTIONS 1-MIN non-king breakout test (user ka original sapna: stocks pe test).
Data: HF thetrademarkk 1-min chains, 11 stocks (TATAMOTORS folder nahi — demerger rename),
2022→2026, monthly expiries. Spot 1-min PUT-CALL PARITY proxy: S = K0 + CE - PE (fixed K0 =
max-OI strike at day start; disclosed adaptation — stock spot 1-min free me nahi milta).
King day (stocks) = expiry day (trading_day == expiry). Non-king = baaki.
Engine: breakout (exp462 exact) max-3, ATM-at-entry, 2x/c2c/15:25 exits, V.cost lot 250
(disclosed: per-order brokerage normalized to uniform lot 250; exch/STT/GST exact).
Outputs: trades jsonl + per-stock king/non-king summary.
"""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, 'data', 'hf_stocks_1min')
OUTD = V.OUTD
LOT = 250
STOCKS = ['RELIANCE', 'HDFCBANK', 'TCS', 'INFY', 'ICICIBANK', 'SBIN', 'TATASTEEL',
          'AXISBANK', 'WIPRO', 'LT', 'KOTAKBANK']


def parity_spot(chain, k0):
    s = {}
    for t in sorted({t for (t, side) in chain if side == 'CE'}):
        ce = chain.get((t, 'CE'), {}).get(k0)
        pe = chain.get((t, 'PE'), {}).get(k0)
        if ce is not None and pe is not None and ce > 0 and pe > 0:
            s[t] = k0 + ce - pe
            continue
        for back in range(1, 6):
            hh, mm = divmod(int(t[:2]) * 60 + int(t[3:5]) - back, 60)
            h2 = f'{hh:02d}:{mm:02d}'
            ce = chain.get((h2, 'CE'), {}).get(k0)
            pe = chain.get((h2, 'PE'), {}).get(k0)
            if ce is not None and pe is not None and ce > 0 and pe > 0:
                s[t] = k0 + ce - pe
                break
    return s


def pick_k0(day_chain):
    best, best_oi = None, -1
    for (t, side), strikes in day_chain.items():
        if t > '09:40':
            break
    for t in sorted({t for (t, side) in day_chain if t <= '09:40'}):
        for st in set(day_chain.get((t, 'CE'), {})) & set(day_chain.get((t, 'PE'), {})):
            pass
    return best


def breakout_day(spot, hms, chain, lot, ce_st, before):
    """exp462 breakout exact, premium from chain dict {strike: close} per (t,side)."""
    out = []
    n = 0
    cursor = '09:50'
    while n < 3:
        lo_t = cursor
        box_from = before((pd.Timestamp(f'2000-01-01 {lo_t}') - pd.Timedelta(minutes=30)).strftime('%H:%M')) or '09:15'
        seg = pd.Series({h: spot.get(h) for h in hms if box_from <= h <= lo_t}).dropna()
        if seg.empty:
            break
        hi, lo = seg.max(), seg.min()
        five = [h for h in hms if lo_t <= h <= '14:30']
        sig = None
        for j in range(4, len(five)):
            w = five[j - 4:j + 1]
            cs = [spot.get(h) for h in w]
            if None in cs:
                continue
            side = 'CE' if (cs[-1] > hi and cs[-2] <= hi) else ('PE' if (cs[-1] < lo and cs[-2] >= lo) else None)
            if side:
                sig = (side, w[-1], cs[-1])
                break
        if sig is None:
            break
        side, et, sp0 = sig
        K = min(ce_st, key=lambda s: abs(s - sp0))
        ep = chain.get((et, side), {}).get(K)
        if ep is None:
            tm = int(et[:2]) * 60 + int(et[3:5])
            for back in range(1, 6):
                hh, mm = divmod(tm - back, 60)
                ep = chain.get((f'{hh:02d}:{mm:02d}', side), {}).get(K)
                if ep is not None:
                    break
        if not ep or ep <= 0:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        hms2 = [h for h in hms if h > et]

        def prem_at(t):
            p = chain.get((t, side), {}).get(K)
            if p is not None:
                return p
            tm = int(t[:2]) * 60 + int(t[3:5])
            for back in range(1, 6):
                hh, mm = divmod(tm - back, 60)
                p = chain.get((f'{hh:02d}:{mm:02d}', side), {}).get(K)
                if p is not None:
                    return p
            return None

        c2c = next((h for h in hms2 if (prem_at(h) or 9e9) <= ep), None)
        tgt = next((h for h in hms2 if (prem_at(h) or 0) >= ep * 2), None)
        xt = tgt or c2c or before('15:25')
        xp = prem_at(xt) if xt else None
        if not xp or xp <= 0:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        rs = (xp - ep) * lot - V.cost(ep, xp, lot)
        out.append({'side': side, 'K': float(K), 'et': et, 'ep': round(ep, 2),
                    'xt': xt, 'xp': round(xp, 2), 'rs': round(rs, 2), 'n': n + 1})
        n += 1
        cursor = xt if xt else (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
    return out


def run_stock(stock, prog, tf):
    files = sorted(glob.glob(os.path.join(SRC, stock, '*.parquet')))
    frames = []
    for f in files:
        try:
            df = pd.read_parquet(f, columns=['timestamp', 'close', 'open_interest', 'trading_day', 'strike', 'option_type', 'expiry'])
        except Exception:
            continue
        df['hm'] = df['timestamp'].dt.strftime('%H:%M')
        frames.append((f, df))
    if not frames:
        return
    # day -> file with min expiry covering that day
    day_file = {}
    for f, df in frames:
        exp = df['expiry'].iloc[0]
        for d in df['trading_day'].unique():
            if d not in day_file or exp < day_file[d][1]:
                day_file[d] = (f, exp)
    nking = nnk = 0
    for day in sorted(day_file):
        f, exp = day_file[day]
        df = pd.read_parquet(f)
        df['hm'] = df['timestamp'].dt.strftime('%H:%M')
        dd = df[df['trading_day'] == day]
        if len(dd) < 500:
            continue
        chain = {}
        for t, side, st, c in zip(dd['hm'], dd['option_type'], dd['strike'], dd['close']):
            chain.setdefault((t, side), {})[float(st)] = float(c)
        # K0: max OI strike with both sides early
        oi = {}
        for (t, side), strikes in chain.items():
            if t <= '09:40':
                for st, c in strikes.items():
                    pass
        subs = dd[dd['hm'] <= '09:40']
        oisum = subs.groupby(['strike', 'option_type'])['open_interest'].sum().unstack(fill_value=0)
        if oisum.empty or 'CE' not in oisum or 'PE' not in oisum:
            continue
        oisum['tot'] = oisum['CE'] + oisum['PE']
        k0 = float(oisum['tot'].idxmax())
        spot = parity_spot(chain, k0)
        hms = sorted(spot)
        if len(hms) < 100:
            continue
        ce_st = sorted({float(st) for (t, side), m in chain.items() if side == 'CE' for st in m})
        before = lambda t: next((h for h in reversed(hms) if h <= t), None)
        trades = breakout_day(spot, hms, chain, LOT, ce_st, before)
        mv = (list(spot.values())[-1] / list(spot.values())[0] - 1) if spot else 0
        king = day == exp
        for t_ in trades:
            t_['date'] = str(day)
            t_['stock'] = stock
            t_['src'] = 'HF-1MIN'
            t_['king'] = king
            t_['day_move'] = round(mv, 5)
            tf.write(json.dumps(t_, ensure_ascii=False) + '\n')
        if king:
            nking += 1
        else:
            nnk += 1
        with open(prog, 'a') as pf:
            pf.write(json.dumps({'key': f'{stock}|{day}', 'status': 'ok', 'n': len(trades), 'king': king}) + '\n')
    print(f'{stock}: king-days {nking}, non-king {nnk}', flush=True)


def main():
    prog = os.path.join(OUTD, 'exp469_progress.jsonl')
    done = set()
    if os.path.exists(prog):
        for line in open(prog):
            try:
                done.add(json.loads(line)['key'].split('|')[0])
            except Exception:
                pass
    tf = open(os.path.join(OUTD, 'exp469_trades.jsonl'), 'a')
    for stock in STOCKS:
        if stock in done:
            continue
        run_stock(stock, prog, tf)
    tf.close()
    print('ANALYZE', flush=True)
    rows = [json.loads(l) for l in open(os.path.join(OUTD, 'exp469_trades.jsonl'))]
    df = pd.DataFrame(rows)
    res = {}
    for tag, sub in (('NONKING', df[~df['king']]), ('KING', df[df['king']])):
        days = sub.groupby(['stock', 'date']).ngroups
        dd = sub.groupby(['stock', 'date'])['rs'].sum()
        res[tag] = {'trades': int(len(sub)), 'days': int(days),
                    'total': round(sub['rs'].sum(), 0),
                    'per_day': round(sub['rs'].sum() / days, 0) if days else 0,
                    'win_days_pct': round((dd > 0).mean() * 100, 1) if days else 0,
                    'worst_day': round(dd.min(), 0) if days else 0,
                    'mean_trade': round(sub['rs'].mean(), 1)}
        per_stock = sub.groupby('stock')['rs'].sum().round(0).to_dict()
        res[tag]['per_stock_total'] = per_stock
    with open(os.path.join(OUTD, 'exp469_results.json'), 'w') as f:
        json.dump(res, f, indent=1, default=float)
    print(json.dumps(res, indent=1, default=float)[:1800], flush=True)


if __name__ == '__main__':
    main()
