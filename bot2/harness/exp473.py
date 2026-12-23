#!/usr/bin/env python3
"""exp473 — DIP-BOUNCE WEAPON REPLICATION (user order: "har jagah test karo jab tak prove na ho").
exp472: k>=5 down-bars -> ATM CE, exit +15/+30min, full costs — kaggle pe +ve (BN +3.02L).
Replicate on 2 fresh sources:
  PART A: DHAN NIFTY rolling 2021-26 (1-min chains json.gz; lot V.lot_size; king=dow Tue>=2025 else Thu).
  PART B: HF stocks 1-min chains 2022-26 (parity spot proxy S=K0+CE-PE, K0=max-OI; lot 250;
          king tag = expiry day).
Success bar (pre-registered): net > 0 after FULL V.cost per source-family; consistency across
holds 15/30; king vs non-king split reported. Honest prior: 16th-test inflation possible.
"""
import os, sys, json, glob, gzip, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
OUTD = V.OUTD
ROLL = os.path.join(BASE, 'data', 'dhan_rolling', 'rolling')
SRC = os.path.join(BASE, 'data', 'hf_stocks_1min')
KS = 5
HOLDS = (15, 30)
LAST_T = '15:05'
LOT_S = 250
STOCKS = ['RELIANCE', 'HDFCBANK', 'TCS', 'INFY', 'ICICIBANK', 'SBIN', 'TATASTEEL',
          'AXISBANK', 'WIPRO', 'LT', 'KOTAKBANK']
PROG_A = os.path.join(OUTD, 'exp473_dhan_progress.jsonl')
PROG_B = os.path.join(OUTD, 'exp473_stocks_progress.jsonl')


def tmin(h):
    return int(h[:2]) * 60 + int(h[3:5])


def bounce_trades(spot, ce, lot, king):
    """spot: {h: close}; ce: {h: {strike: close}} -> list of trade dicts."""
    times = sorted(spot)
    if len(times) < 100:
        return []
    closes = pd.Series([spot[h] for h in times], index=times)
    r = closes.diff().dropna()
    sign = np.sign(r.values)
    tv = list(closes.index)
    cv = closes.values
    n = len(r)
    strikes_all = sorted({st for m in ce.values() for st in m})
    if not strikes_all:
        return []
    out = []
    last_e = -999
    i = 0
    while i < n:
        s = sign[i]
        if s != -1:
            i += 1
            continue
        j = i
        while j + 1 < n and sign[j + 1] == -1:
            j += 1
        k = j - i + 1
        e = j + 1
        if k >= KS and e <= n - 1 and tmin(tv[e]) <= tmin(LAST_T) and tmin(tv[e]) - last_e >= 30:
            t0 = tv[e]
            s0 = cv[e]
            m0 = ce.get(t0, {})
            K = min(m0, key=lambda x: abs(x - s0)) if m0 else min(strikes_all, key=lambda x: abs(x - s0))
            ep = m0.get(K)
            if ep is None:
                for back in range(1, 6):
                    hh, mm = divmod(tmin(t0) - back, 60)
                    ep = ce.get(f'{hh:02d}:{mm:02d}', {}).get(K)
                    if ep is not None:
                        break
            if ep and ep > 0:
                for hold in HOLDS:
                    tgt = tmin(t0) + hold
                    ht = next((t for t in times if tmin(t) >= tgt), None)
                    if ht is None:
                        continue
                    xp = ce.get(ht, {}).get(K)
                    if xp is None:
                        for back in range(1, 6):
                            hh, mm = divmod(tmin(ht) - back, 60)
                            xp = ce.get(f'{hh:02d}:{mm:02d}', {}).get(K)
                            if xp is not None:
                                break
                    if xp and xp > 0:
                        pnl = (xp - ep) * lot - V.cost(ep, xp, lot)
                        out.append({'k': k, 'hold': hold, 'K': float(K), 't0': t0,
                                    'ep': round(ep, 2), 'xp': round(xp, 2),
                                    'pnl': round(pnl, 2), 'king': king})
                last_e = tmin(t0)
        i = j + 1
    return out


def part_a():
    done = set()
    if os.path.exists(PROG_A):
        for l in open(PROG_A):
            try:
                r = json.loads(l)
                if r.get('status') == 'ok':
                    done.add(r['date'])
            except Exception:
                pass
    out_f = open(PROG_A, 'a')
    for f in sorted(glob.glob(os.path.join(ROLL, 'NIFTY_*.json.gz'))):
        try:
            day = json.load(gzip.open(f))
        except Exception:
            continue
        rows_ce, spotv = [], []
        for key, s in day['series'].items():
            if key.endswith('_PUT'):
                continue
            if not key.endswith('_CALL'):
                if s.get('spot'):
                    t = pd.DatetimeIndex(pd.to_datetime(pd.to_datetime(s['timestamp'], unit='s', utc=True).tz_convert('Asia/Kolkata')))
                    for i in range(min(len(t), len(s['spot']))):
                        if s['spot'][i] is not None:
                            spotv.append((t[i].strftime('%Y-%m-%d'), t[i].strftime('%H:%M'), float(s['spot'][i])))
                continue
            t = pd.DatetimeIndex(pd.to_datetime(pd.to_datetime(s['timestamp'], unit='s', utc=True).tz_convert('Asia/Kolkata')))
            for i in range(min(len(t), len(s['close']))):
                st = s['strike'][i] if i < len(s['strike']) else None
                c = s['close'][i]
                if st is None or c is None:
                    continue
                rows_ce.append((t[i].strftime('%Y-%m-%d'), t[i].strftime('%H:%M'), float(st), float(c)))
                if s.get('spot') and i < len(s['spot']) and s['spot'][i] is not None:
                    spotv.append((t[i].strftime('%Y-%m-%d'), t[i].strftime('%H:%M'), float(s['spot'][i])))
        for date in sorted({r[0] for r in spotv}):
            if date in done:
                continue
            rec = {'status': 'ok', 'date': date}
            ce = {}
            for d_, h, st, c in rows_ce:
                if d_ == date:
                    ce.setdefault(h, {})[st] = c
            spot = {h: v for d_, h, v in spotv if d_ == date}
            if len(spot) >= 100 and ce:
                lot = V.lot_size('NIFTY', date)
                king = pd.Timestamp(date).day_of_week == 1 if date >= '2025-01-01' else pd.Timestamp(date).day_of_week == 3
                rec['trades'] = bounce_trades(spot, ce, lot, king)
            out_f.write(json.dumps(rec) + '\n')
            out_f.flush()
    out_f.close()


def part_b():
    done = set()
    if os.path.exists(PROG_B):
        for l in open(PROG_B):
            try:
                r = json.loads(l)
                if r.get('status') == 'ok':
                    done.add(r['key'])
            except Exception:
                pass
    out_f = open(PROG_B, 'a')
    for stock in STOCKS:
        files = sorted(glob.glob(os.path.join(SRC, stock, '*.parquet')))
        day_file = {}
        for f in files:
            try:
                df = pd.read_parquet(f, columns=['trading_day', 'expiry'])
            except Exception:
                continue
            exp = df['expiry'].iloc[0]
            for d in df['trading_day'].unique():
                if d not in day_file or exp < day_file[d][1]:
                    day_file[d] = (f, exp)
        for day in sorted(day_file):
            key = f'{stock}|{day}'
            if key in done:
                continue
            rec = {'status': 'ok', 'key': key, 'stock': stock, 'date': str(day)}
            f, exp = day_file[day]
            try:
                df = pd.read_parquet(f)
            except Exception:
                out_f.write(json.dumps(rec) + '\n')
                continue
            df['hm'] = df['timestamp'].dt.strftime('%H:%M')
            dd = df[df['trading_day'] == day]
            if len(dd) < 500:
                out_f.write(json.dumps(rec) + '\n')
                continue
            chain = {}
            for t, side, st, c in zip(dd['hm'], dd['option_type'], dd['strike'], dd['close']):
                chain.setdefault((t, str(side)), {})[float(st)] = float(c)
            subs = dd[dd['hm'] <= '09:40']
            oisum = subs.groupby(['strike', 'option_type'])['open_interest'].sum().unstack(fill_value=0)
            if oisum.empty or 'CE' not in oisum or 'PE' not in oisum:
                out_f.write(json.dumps(rec) + '\n')
                continue
            oisum['tot'] = oisum['CE'] + oisum['PE']
            k0 = float(oisum['tot'].idxmax())
            ce_map = {t: m for (t, side), m in chain.items() if side == 'CE'}
            pe_map = {t: m for (t, side), m in chain.items() if side == 'PE'}
            spot = {}
            for t in sorted(ce_map):
                c_ = ce_map[t].get(k0)
                p_ = pe_map.get(t, {}).get(k0)
                if c_ and p_ and c_ > 0 and p_ > 0:
                    spot[t] = k0 + c_ - p_
            if len(spot) >= 100:
                rec['trades'] = bounce_trades(spot, ce_map, LOT_S, str(day) == str(exp))
            out_f.write(json.dumps(rec) + '\n')
            out_f.flush()
    out_f.close()


def agg(prog, tag):
    rows = []
    for l in open(prog):
        r = json.loads(l)
        for t in r.get('trades', []):
            rows.append({'date': r.get('date', ''), **t})
    df = pd.DataFrame(rows)
    res = {}
    if df.empty:
        return res
    for hold in HOLDS:
        g = df[df['hold'] == hold]
        gk, gn = g[g['king']], g[~g['king']]
        days = g['date'].nunique()
        res[f'{tag}|h{hold}'] = {
            'n': int(len(g)), 'net': round(float(g['pnl'].sum()), 0),
            'mean': round(float(g['pnl'].mean()), 1),
            'win%': round(float((g['pnl'] > 0).mean() * 100), 1),
            'days': int(days),
            'per_day': round(float(g['pnl'].sum() / max(days, 1)), 1),
            'king_net': round(float(gk['pnl'].sum()), 0), 'nonking_net': round(float(gn['pnl'].sum()), 0),
        }
    return res


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if which in ('a', 'all'):
        part_a()
        print('PART A (dhan) done', flush=True)
    if which in ('b', 'all'):
        part_b()
        print('PART B (stocks) done', flush=True)
    if which == 'all':
        res = {}
        res.update(agg(PROG_A, 'DHAN-NIFTY'))
        res.update(agg(PROG_B, 'HF-STOCKS'))
        with open(os.path.join(OUTD, 'exp473_results.json'), 'w') as fo:
            json.dump(res, fo, indent=1)
        for k2, v in res.items():
            print(k2, v, flush=True)


if __name__ == '__main__':
    main()
