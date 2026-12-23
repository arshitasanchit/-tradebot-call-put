#!/usr/bin/env python3
"""exp467 — SENSEX non-king test (user order: har expiry pe system test karo jiska data hai).
Data: dhan rolling SENSEX 2021-11→2026-04 (914 files, 2 din/file). Only instrument with
option-premium data besides NIFTY/BN. MCX/currency/stock-options = NO data (confirmed scan).
SENSEX king-day (DATA-VERIFIED, premium-collapse probe): Fri <=2024 | Tue 2025 | Thu >=2025-09.
Lot: 20 if >=2024-12-01 else 10 (exp438 convention).
Runs: unlimited breakout anatomy (cap 15, exp462 engine) + exp464 entry-time veto configs
(max-3: BASE/V-TREND/V-PREM/V-COMBO) in ONE pass. Chunk-rule: day-isolated progress jsonl.
"""
import os, sys, json, glob, gzip
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import exp466 as E
import exp466b as EB
import pandas as pd

OUTD = V.OUTD
ROLL = os.path.join(OUTD, 'dhan_rolling', 'rolling')


def sensex_king(date):
    """Data-verified SENSEX weekly expiry weekday (exp467 premium probe)."""
    d = pd.Timestamp(date)
    if date >= '2025-09-01':
        return d.day_of_week == 3
    if d.year == 2025:
        return d.day_of_week == 1
    return d.day_of_week == 4


def sensex_lot(date):
    return 20 if date >= '2024-12-01' else 10


def iter_days():
    """Yield (date, spot, ce, pe) for non-king SENSEX days with data."""
    prog = os.path.join(OUTD, 'exp467_progress.jsonl')
    done = set()
    if os.path.exists(prog):
        for line in open(prog):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    for f in sorted(glob.glob(os.path.join(ROLL, 'SENSEX_*.json.gz'))):
        try:
            day = json.load(gzip.open(f))
        except Exception:
            continue
        rows_ce, rows_pe, spotv = [], [], []
        for key, s in day['series'].items():
            side = 'CE' if key.endswith('_CALL') else ('PE' if key.endswith('_PUT') else None)
            if side is None:
                continue
            t = pd.DatetimeIndex(pd.to_datetime(pd.to_datetime(s['timestamp'], unit='s', utc=True).tz_convert('Asia/Kolkata')))
            for i in range(min(len(t), len(s['close']))):
                st = s['strike'][i] if i < len(s['strike']) else None
                c = s['close'][i]
                if st is None or c is None:
                    continue
                (rows_ce if side == 'CE' else rows_pe).append(
                    (t[i].strftime('%Y-%m-%d'), t[i].strftime('%H:%M'), float(st), float(c)))
                if s.get('spot') and i < len(s['spot']) and s['spot'][i] is not None:
                    spotv.append((t[i].strftime('%Y-%m-%d'), t[i].strftime('%H:%M'), float(s['spot'][i])))
        for date in sorted({r[0] for r in spotv}):
            if sensex_king(date):
                continue
            ce, pe = {}, {}
            for d_, h, st, c in rows_ce:
                if d_ == date:
                    ce.setdefault(h, {})[st] = c
            for d_, h, st, c in rows_pe:
                if d_ == date:
                    pe.setdefault(h, {})[st] = c
            spot = {h: v for d_, h, v in spotv if d_ == date}
            if len(spot) < 100 or not ce:
                continue
            yield date, spot, ce, pe


def main():
    prog = os.path.join(OUTD, 'exp467_progress.jsonl')
    done = set()
    if os.path.exists(prog):
        for line in open(prog):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    tfa = open(os.path.join(OUTD, 'exp467_trades.jsonl'), 'a')
    tfv = open(os.path.join(OUTD, 'exp467_vetoes.jsonl'), 'a')
    nday = 0
    for date, spot, ce, pe in iter_days():
        key = f'SENSEX|{date}'
        if key in done:
            continue
        hms = sorted(spot)
        ce_st = sorted(ce.get('09:20') or ce[min(ce)])
        spot0920 = spot.get('09:20', spot.get(hms[0]))
        lot = sensex_lot(date)
        before = lambda t: next((h for h in reversed(hms) if h <= t), None)

        def prem_get(side, K, t, _ce=ce, _pe=pe):
            mp = _ce if side == 'CE' else _pe
            v = mp.get(t, {}).get(K)
            if v is not None:
                return v
            tm = E.minutes(t)
            for back in range(1, 6):
                hh, mm = divmod(tm - back, 60)
                v = mp.get(f'{hh:02d}:{mm:02d}', {}).get(K)
                if v is not None:
                    return v
            return None

        # unlimited anatomy (cap 15)
        tr = E.breakout(spot, hms, ce, pe, lot, ce_st, before,
                        lambda s_, K_, t_, _pg=prem_get: _pg(s_, K_, t_))
        mv = E.day_move(spot)
        for t_ in tr:
            t_['date'] = date
            t_['inst'] = 'SENSEX'
            t_['src'] = 'DHAN'
            t_['day_move'] = round(mv, 5) if mv is not None else None
            tfa.write(json.dumps(t_, ensure_ascii=False) + '\n')
        # max-3 + entry-time vetoes
        for name, vet in (('BASE', set()), ('V-TREND', {'trend'}), ('V-PREM', {'prem'}), ('V-COMBO', {'trend', 'prem'})):
            trv = EB.breakout_veto(spot, hms, lot, ce_st, before, prem_get, spot0920, vet)
            tfv.write(json.dumps({'key': key, 'date': date, 'cfg': name,
                                  'rs': round(sum(t['rs'] for t in trv), 2)}) + '\n')
        with open(prog, 'a') as pf:
            pf.write(json.dumps({'key': key, 'status': 'ok', 'n': len(tr)}) + '\n')
        nday += 1
    tfa.close()
    tfv.close()
    print(f'SENSEX done, +{nday} non-king days', flush=True)

    # analyze
    trades = [json.loads(l) for l in open(os.path.join(OUTD, 'exp467_trades.jsonl'))]
    an = E.analyze(trades, 'SENSEX_nonking_2021-26', sum(1 for line in open(prog)))
    rows = [json.loads(l) for l in open(os.path.join(OUTD, 'exp467_vetoes.jsonl'))]
    df = pd.DataFrame(rows)
    days = df['date'].nunique()
    an['veto_tests_per_day'] = {c: round(g['rs'].sum() / days, 0) for c, g in df.groupby('cfg')}
    with open(os.path.join(OUTD, 'exp467_results.json'), 'w') as fh:
        json.dump(an, fh, indent=1, default=float)
    print(json.dumps(an, indent=1, default=float)[:2500], flush=True)


if __name__ == '__main__':
    main()
