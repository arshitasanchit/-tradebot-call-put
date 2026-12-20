#!/usr/bin/env python3
"""exp474 — WORST-DAY THAPPAD CONTROL (user order: "-9-12k wala thappad na ho").
Non-king days, breakout max-3 + dip-bounce h15 combined, timeline merge (entry times).
Variants (pre-registered): BASE | day-stop -3k/-5k (after cum PnL < -X skip rest of day)
| DIPCAP3 (max 3 dip trades/day) | STOP5+DIPCAP3.
Success bar: worst-day thappad clearly smaller, net/per-din zyada nahi kata (thoda katna
chalega agar tail kaafi gire). Sizing mechanic — 16 filters fail hoke bhi ye alag hai:
ye signal-filter nahi, position-control hai. Honest: multiple-testing risk.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
HOLD = 15


def tmin(h):
    return int(h[:2]) * 60 + int(h[3:5])


import re
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}')


def load_bounce(prog, inst=None):
    rows = []
    for l in open(prog):
        r = json.loads(l)
        if inst and r.get('inst') != inst:
            continue
        for t in r.get('trades', []):
            if t.get('hold') != HOLD:
                continue
            d = str(r.get('date') or (r.get('key', '|').split('|')[-1]))
            if not DATE_RE.match(d):
                continue
            rows.append((d, tmin(t['t0']), t['pnl']))
    return rows


def load_brk(inst):
    rows = []
    for l in open(os.path.join(OUTD, 'exp462_trades.jsonl')):
        r = json.loads(l)
        if r['sys'] == 'BRK-ALL' and r['inst'] == inst and r.get('n', 9) <= 3 and DATE_RE.match(str(r.get('date',''))):
            rows.append((r['date'], tmin(r['et']), r['rs']))
    return rows


def load_dhan_brk():
    rows = []
    for l in open(os.path.join(OUTD, 'exp466b_dhan.jsonl')):
        r = json.loads(l)
        if r['cfg'] == 'BASE' and DATE_RE.match(str(r.get('date',''))):
            rows.append((r['date'], 630, r['rs']))  # disclosed: dhan breakout daily-agg, approx 10:30
    return rows


def simulate(tl, stop=None, dipcap=None):
    """tl: list of (date, t, pnl, is_dip) sorted by t. Returns day PnL dict."""
    days = {}
    count = {}
    by_day = {}
    for d, t, p, dip in tl:
        by_day.setdefault(d, []).append((t, p, dip))
    for d, evs in by_day.items():
        evs.sort()
        cum = 0.0
        n_dip = 0
        halted = False
        for t, p, dip in evs:
            if halted:
                continue
            if dip and dipcap is not None and n_dip >= dipcap:
                continue
            if dip:
                n_dip += 1
            if stop is not None and cum <= -stop:
                halted = True
                continue
            cum += p
        days[d] = cum
    return pd.Series(days).sort_index()


def streak_max(s):
    best = cur = 0
    for v in s:
        cur = cur + 1 if v < 0 else 0
        best = max(best, cur)
    return best


def report(tag, tl, king_fn):
    tl = [x for x in tl if not king_fn(x[0][:10])]
    print(f'--- {tag} (non-king) ---', flush=True)
    for name, kw in (('BASE', {}), ('STOP-3k', {'stop': 3000}), ('STOP-5k', {'stop': 5000}),
                     ('DIPCAP3', {'dipcap': 3}), ('STOP5+DIPCAP3', {'stop': 5000, 'dipcap': 3})):
        s = simulate(tl, **kw)
        print(f"{name}: net {s.sum():,.0f} | {s.mean():,.0f}/din | loss-din {(s<0).mean()*100:.1f}% | "
              f"worst {s.min():,.0f} | streak {streak_max(s)} | {len(s)} din", flush=True)
        yield tag, name, dict(net=round(s.sum()), per_din=round(s.mean()),
                              loss_pct=round((s < 0).mean() * 100, 1),
                              worst=round(s.min()), streak=streak_max(s), days=len(s))


def main():
    res = []
    kd_n = lambda d: V.king_day('NIFTY', d)
    kd_bn = lambda d: V.king_day('BANKNIFTY', d)
    bn = [(d, t, p, False) for d, t, p in load_brk('BANKNIFTY')] + \
         [(d, t, p, True) for d, t, p in load_bounce(os.path.join(OUTD, 'exp472_progress.jsonl'), 'BANKNIFTY')]
    res += list(report('KAG-BN', bn, kd_bn))
    dn_brk = [(d, t, p, False) for d, t, p in load_dhan_brk()] + \
             [(d, t, p, True) for d, t, p in load_bounce(os.path.join(OUTD, 'exp473_dhan_progress.jsonl'))]
    res += list(report('DHAN-NIFTY', dn_brk, kd_n))
    st = [(d, t, p, True) for d, t, p in load_bounce(os.path.join(OUTD, 'exp473_stocks_progress.jsonl'))]
    res += list(report('HF-STOCKS(dip-only)', st, lambda d: False))
    with open(os.path.join(OUTD, 'exp474_results.json'), 'w') as f:
        json.dump(res, f, indent=1)


if __name__ == '__main__':
    main()
