#!/usr/bin/env python3
"""exp463 — PART-A/PART-B cause anatomy on NON-KING days (user order: exp450 ka mirror).
Source: exp462 BRK-ALL trades (unlimited both-side, all days), non-king subset.
Causes (pre-registered, same buckets as exp450):
  C1 entry-time A1-A4 | C2 trade-number 1/2/3/4+ | C3 trend vs chop
  C4 gap up/down/flat | C5 premium cheap/mid/rich
Per PART (A=CE, B=PE): win-cause + loss-cause (total & mean & count).
day_type/gap recomputed from spot files (no lookahead — day fields used for
description only, same as exp450).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD


def spot_stats(inst, dates):
    out = {}
    for date in dates:
        sp = V.spot_file(inst, date)
        if not sp:
            continue
        try:
            df = pd.read_csv(sp, usecols=['close'])
            out[date] = float(df['close'].iloc[-1]) / float(df['close'].iloc[0]) - 1
        except Exception:
            pass
    return out


def main():
    rows = [json.loads(l) for l in open(os.path.join(OUTD, 'exp462_trades.jsonl'))]
    b = [r for r in rows if r['sys'] == 'BRK-ALL' and not V.king_day(r['inst'], r['date'])]
    for r in b:
        r['part'] = 'A' if r['side'] == 'CE' else 'B'
    insts = sorted({r['inst'] for r in b})
    moves = {}
    for inst in insts:
        moves[inst] = spot_stats(inst, sorted({r['date'] for r in b if r['inst'] == inst}))

    def t_b(et):
        m = int(et[:2]) * 60 + int(et[3:5])
        return 'A1_0950-1030' if m < 630 else ('A2_1030-1130' if m < 690 else ('A3_1130-1300' if m < 780 else 'A4_1300-1430'))

    for r in b:
        r['t_b'] = t_b(r['et'])
        r['n_b'] = '1' if r['n'] == 1 else ('2' if r['n'] == 2 else ('3' if r['n'] == 3 else '4+'))
        dm = moves[r['inst']].get(r['date'])
        r['day_type'] = ('trend' if dm is not None and abs(dm) > 0.005 else 'chop') if dm is not None else '?'
        r['prem_b'] = 'cheap' if r['ep'] <= 50 else ('mid' if r['ep'] <= 150 else 'rich')

    df = pd.DataFrame(b)
    res = {'n': len(df), 'total': round(df['rs'].sum(), 0)}
    for part in ('A', 'B'):
        sub = df[df['part'] == part]
        wins = sub[sub['rs'] > 0]
        losses = sub[sub['rs'] < 0]
        p = {'n': len(sub), 'total': round(sub['rs'].sum(), 0),
             'mean': round(sub['rs'].mean(), 1),
             'win_trades': len(wins), 'win_total': round(wins['rs'].sum(), 0),
             'loss_trades': len(losses), 'loss_total': round(losses['rs'].sum(), 0)}
        for field in ('t_b', 'n_b', 'day_type', 'prem_b'):
            p['c_' + field] = {}
            for v, g in sub.groupby(field):
                p['c_' + field][str(v)] = {
                    'n': len(g), 'total': round(g['rs'].sum(), 0),
                    'mean': round(g['rs'].mean(), 1),
                    'win_mean': round(g[g['rs'] > 0]['rs'].mean(), 1) if (g['rs'] > 0).any() else None,
                    'loss_mean': round(g[g['rs'] < 0]['rs'].mean(), 1) if (g['rs'] < 0).any() else None}
        res['PART-' + part] = p
    with open(os.path.join(OUTD, 'exp463_results.json'), 'w') as f:
        json.dump(res, f, indent=1)

    for part in ('A', 'B'):
        p = res['PART-' + part]
        print(f"\n=== PART-{part} ({'CALLS' if part=='A' else 'PUTS'}) n={p['n']} total={p['total']} mean={p['mean']} ===")
        print(f" wins: {p['win_trades']} trades +{p['win_total']} | losses: {p['loss_trades']} {p['loss_total']}")
        for field in ('t_b', 'n_b', 'day_type', 'prem_b'):
            print(f" {field}:")
            for v, c in sorted(p['c_' + field].items(), key=lambda kv: -kv[1]['total']):
                print(f"   {v:14s} n={c['n']:>5} total={c['total']:>10} mean={c['mean']:>7} win={c['win_mean']} loss={c['loss_mean']}")


if __name__ == '__main__':
    main()
