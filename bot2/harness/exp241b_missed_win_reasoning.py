import json, glob, csv
from collections import defaultdict

# day-level context from era163 chunks (UTC csv): date -> day_ret%, day_range%
day_ctx = {}
for f in sorted(glob.glob('/tmp/era163_*.csv')):
    days = defaultdict(lambda: [None, None, None, None])  # o,h,l,c
    with open(f) as fh:
        for row in csv.DictReader(fh):
            d = row['timestamp'][:10]
            o = days[d]
            c_ = float(row['close']); 
            if o[0] is None: o[0] = c_
            o[1] = c_ if o[1] is None else max(o[1], c_)
            o[2] = c_ if o[2] is None else min(o[2], c_)
            o[3] = c_
    for d, (op, hi, lo, cl) in days.items():
        if op:
            day_ctx[d] = ((cl/op - 1) * 100.0, (hi/op - 1) * 100.0 - min((lo/op - 1) * 100.0, 0))
print('day_ctx days:', len(day_ctx))

# engine cells
eng_cells = set()
for f in sorted(glob.glob('/tmp/exp189/e239b_base_meta_*.json')):
    for t in json.load(open(f))['trade_log']:
        eng_cells.add((t['ts'], t['side']))

# andha trades
andha = []
for f in sorted(glob.glob('/tmp/exp228/andha_*.json')):
    andha += json.load(open(f))['trades']

missed_W, missed_L = [], []
for t in andha:
    d = t['entry_ts'][:10]; s = t['side']
    if (d, s) in eng_cells: continue
    if d not in day_ctx: continue
    t['_dret'] = day_ctx[d][0]
    (missed_W if t['pnl'] > 0 else missed_L).append(t)
print('missed winners:', len(missed_W), '| missed losers:', len(missed_L))

def prof(trs, name):
    n = len(trs)
    if not n: return
    # alignment: PUT wins jab din girta hai, CALL jab udta hai
    align = sum(1 for t in trs if (t['side'] == 'put' and t['_dret'] < 0) or (t['side'] == 'call' and t['_dret'] > 0))
    big = sum(1 for t in trs if abs(t['_dret']) >= 1.0)
    bars18 = sum(1 for t in trs if t['bars'] >= 18)
    todm = sum(t['tod'] for t in trs) / n
    micro = sum(1 for t in trs if abs(t['pnl']) <= 2)
    print(f'{name}: n={n} | day-direction-align {align/n*100:.1f}% | big-move-day(|ret|>=1%) {big/n*100:.1f}% | 18+bars {bars18/n*100:.1f}% | avg-entry-min {todm:.0f} | micro(|pnl|<=2) {micro/n*100:.1f}%')

prof(missed_W, 'MISSED-WINNERS')
prof(missed_L, 'MISSED-LOSERS ')

# hour-of-day buckets UTC
def hours(trs):
    h = defaultdict(lambda: [0, 0])
    for t in trs:
        b = h[t['entry_ts'][11:13]]
        b[0] += 1
        b[1] += t['pnl']
    return h
hw, hl = hours(missed_W), hours(missed_L)
print()
print('hour(UTC) | W n / L n | W gross / L gross')
for hh in sorted(set(hw) | set(hl)):
    w, l = hw.get(hh, [0,0]), hl.get(hh, [0,0])
    print(f'{hh}h | {w[0]:4d} / {l[0]:4d} | {w[1]:9.2f} / {l[1]:9.2f}')

# top missed-win days by gross — kya wahi engine-crisis days hain?
byday = defaultdict(float)
for t in missed_W: byday[t['entry_ts'][:10]] += t['pnl']
top = sorted(byday.items(), key=lambda x: -x[1])[:8]
print()
print('top missed-win days (gross):', [(d, round(g,1)) for d, g in top])
