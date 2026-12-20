#!/usr/bin/env python3
"""exp461 — BUYER/SELLER PROXY: futures OI+price quadrant at trade entry.
Pre-registered (2026-12-19):
  State at entry (30-min window, thresholds price ±0.1%, OI ±0.1%):
    price_up+OI_up=LONG_BUILD | price_up+OI_down=SHORT_COVER
    price_down+OI_up=SHORT_BUILD | price_down+OI_down=LONG_UNWIND | else NEUTRAL
  Step 1 (this script, descriptive): annotate every breakout-max3 and swing-SW05
  trade entry with futures state + volume-ratio, then rs-by-state.
  Step 2 (only if a state shows big negative): engine-level veto sim (exp462).
No lookahead: state computed from futures data <= entry time only.
"""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd

KAG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'kaggle_2020_2024')
OUTD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
P_THR, OI_THR = 0.001, 0.001
WIN = 30


def fut_path(inst, date):
    d = pd.Timestamp(date)
    sub = 'nifty' if inst == 'NIFTY' else 'banknifty'
    pat = os.path.join(KAG, f'{sub}_data', f'{sub}_fut', str(d.year), str(d.month), f'{sub}_fut_{d.day:02d}_{d.month:02d}_{d.year}.csv')
    return pat if os.path.exists(pat) else None


def minutes(h):
    return int(h[:2]) * 60 + int(h[3:5])


def state_at(fut, et):
    t = minutes(et)
    t30 = t - WIN
    rows = fut[(fut['tmin'] >= t30) & (fut['tmin'] <= t)]
    if len(rows) < 5:
        return 'nodata', None, None
    p_now = rows.iloc[-1]['close']
    p_old = rows.iloc[0]['close']
    oi_now = rows.iloc[-1]['oi']
    oi_old = rows.iloc[0]['oi']
    if not p_old or not oi_old:
        return 'nodata', None, None
    pc = p_now / p_old - 1
    oc = oi_now / oi_old - 1
    vol5 = fut[(fut['tmin'] > t - 5) & (fut['tmin'] <= t)]['volume'].sum()
    if pc > P_THR and oc > OI_THR:
        st = 'LONG_BUILD'
    elif pc > P_THR and oc < -OI_THR:
        st = 'SHORT_COVER'
    elif pc < -P_THR and oc > OI_THR:
        st = 'SHORT_BUILD'
    elif pc < -P_THR and oc < -OI_THR:
        st = 'LONG_UNWIND'
    else:
        st = 'NEUTRAL'
    return st, round(pc * 100, 3), (round(oc * 100, 2), vol5)


def main():
    # simpler: process per-day
    trades = []
    for src, name, keep in [('exp450_trades.jsonl', 'breakout_max3', None), ('exp456_trades.jsonl', 'swing_sw05', 'BASE')]:
        rows = [json.loads(l) for l in open(os.path.join(OUTD, src))]
        if keep:
            rows = [r for r in rows if r['exp'] == keep]
        by_day = {}
        for r in rows:
            by_day.setdefault(r['key'], []).append(r)
        for k, ts in by_day.items():
            if name == 'breakout_max3':
                ts.sort(key=lambda x: x['et'])
                ts = ts[:3]
            inst, date = k.split('|')
            fp = fut_path(inst, date)
            fut = None
            if fp:
                try:
                    df = pd.read_csv(fp, usecols=['time', 'close', 'oi', 'volume'])
                    df['hm'] = df['time'].astype(str).str.slice(0, 5)
                    df['tmin'] = df['hm'].map(minutes)
                    fut = df.drop_duplicates('hm').reset_index(drop=True)
                except Exception:
                    fut = None
            for t in ts:
                if fut is None:
                    st, pc, extra = 'nodata', None, None
                else:
                    st, pc, extra = state_at(fut, t['et'])
                trades.append({'sys': name, 'key': k, 'date': date, 'inst': inst,
                               'side': t['side'], 'et': t['et'], 'rs': float(t['rs']),
                               'state': st, 'pc': pc, 'oc': extra[0] if extra else None,
                               'vol5': int(extra[1]) if extra else None})
    with open(os.path.join(OUTD, 'exp461_trades.jsonl'), 'w') as f:
        for t in trades:
            f.write(json.dumps(t, ensure_ascii=False) + '\n')

    df = pd.DataFrame(trades)
    res = {}
    for name, sub in df.groupby('sys'):
        ok = sub[sub['state'] != 'nodata']
        res[name] = {
            'n': len(sub), 'n_nodata': int((sub['state'] == 'nodata').sum()),
            'by_state': {st: {'n': int(len(g)), 'total': round(g['rs'].sum(), 0),
                              'mean': round(g['rs'].mean(), 1)}
                         for st, g in ok.groupby('state')},
        }
        # side x state (veto candidates: CE in SHORT_BUILD, PE in LONG_BUILD)
        res[name]['side_x_state'] = {f'{r.side}|{r.state}': {'n': 1, 'total': round(r.rs, 0)}
                                     for r in [ok.groupby(['side', 'state'])['rs'].agg(['count', 'sum'])] } if False else None
        sx = ok.groupby(['side', 'state'])['rs'].agg(['count', 'sum', 'mean']).round(1)
        res[name]['side_x_state'] = {f'{a}|{b}': {'n': int(v['count']), 'total': round(v['sum'], 0), 'mean': round(v['mean'], 1)}
                                     for (a, b), v in sx.iterrows()}
    with open(os.path.join(OUTD, 'exp461_results.json'), 'w') as f:
        json.dump(res, f, indent=1)
    for name, r in res.items():
        print(f"\n=== {name} (n={r['n']}, nodata={r['n_nodata']}) ===")
        for st, v in sorted(r['by_state'].items(), key=lambda kv: kv[1]['total']):
            print(f" {st:12s} n={v['n']:>4} total={v['total']:>10} mean={v['mean']:>7}")
        print(' side|state (fight-states):')
        for k, v in sorted(r['side_x_state'].items(), key=lambda kv: kv[1]['total']):
            if k.split('|')[1] in ('SHORT_BUILD', 'LONG_BUILD'):
                print(f"  {k:24s} n={v['n']:>4} total={v['total']:>10} mean={v['mean']:>7}")


if __name__ == '__main__':
    main()
