import json, glob, csv
from collections import defaultdict

# bar-level: volume, range, body + day running vol
bars = {}
day_vol = defaultdict(lambda: [0.0, 0])  # cum vol, bar count
day_barlist = defaultdict(list)
for f in sorted(glob.glob('/tmp/era163_*.csv')):
    with open(f) as fh:
        for row in csv.DictReader(fh):
            ts = row['timestamp']; d = ts[:10]
            o, h, l, c, v = float(row['open']), float(row['high']), float(row['low']), float(row['close']), float(row['volume'])
            bars[ts[:16]] = (o, h, l, c, v)
            dv = day_vol[d]; dv[0] += v; dv[1] += 1
            day_barlist[d].append((ts, v))
print('bars:', len(bars))

eng_cells = set()
for f in sorted(glob.glob('/tmp/exp189/e239b_base_meta_*.json')):
    for t in json.load(open(f))['trade_log']:
        eng_cells.add((t['ts'], t['side']))

andha = []
for f in sorted(glob.glob('/tmp/exp228/andha_*.json')):
    andha += json.load(open(f))['trades']

missed_W, missed_L = [], []
for t in andha:
    d = t['entry_ts'][:10]; s = t['side']
    if (d, s) in eng_cells: continue
    k = t['entry_ts'][:16]
    if k not in bars: continue
    o, h, l, c, v = bars[k]
    t['_vol'] = v
    t['_rng'] = (h - l) / o * 100 if o else 0
    t['_body'] = abs(c - o) / o * 100 if o else 0
    dv, dn = day_vol[d]
    t['_dvolavg'] = dv / dn if dn else 0
    # prev-3 bars avg volume (exclude entry bar)
    tlist = day_barlist[d]
    idx = None
    for i, (ts, _) in enumerate(tlist):
        if ts[:16] == k: idx = i; break
    if idx and idx >= 4:
        pv = sum(x[1] for x in tlist[idx-3:idx]) / 3
        t['_vrel'] = v / pv if pv else 1.0
    else:
        t['_vrel'] = None
    (missed_W if t['pnl'] > 0 else missed_L).append(t)

def prof(trs, name):
    n = len(trs)
    v = sum(t['_vol'] for t in trs)/n
    vr = [t['_vrel'] for t in trs if t['_vrel']]
    vra = sum(vr)/len(vr)
    spike = sum(1 for x in vr if x >= 1.5)/len(vr)*100
    rng = sum(t['_rng'] for t in trs)/n
    body = sum(t['_body'] for t in trs)/n
    dva = sum(t['_dvolavg'] for t in trs)/n
    print(f'{name}: n={n} | entry-vol {v:,.0f} | vol/prev3 {vra:.2f}x | spike(>=1.5x) {spike:.1f}% | bar-range {rng:.4f}% | body {body:.4f}% | day-avg-vol {dva:,.0f}')

prof(missed_W, 'MISSED-WINNERS')
prof(missed_L, 'MISSED-LOSERS ')

# high-volume-entry filter test (vol spike pe entry)
for F in (1.5, 2.0, 3.0):
    fw = [t for t in missed_W if t['_vrel'] and t['_vrel'] >= F]
    fl = [t for t in missed_L if t['_vrel'] and t['_vrel'] >= F]
    net = sum(t['pnl'] for t in fw) + sum(t['pnl'] for t in fl)
    print(f'vol-spike>={F}x entries: nW={len(fw)} nL={len(fl)} net {net:.2f}')
