import json, glob
from collections import defaultdict

# --- andha: 23,442 trades, entry_ts UTC, side, pnl ---
andha = []
for f in sorted(glob.glob('/tmp/exp228/andha_*.json')):
    andha += json.load(open(f))['trades']
print('andha total:', len(andha))

# --- engine: e239b_base_meta trade_log (EXACT base 522t +18,112.26) ---
eng = []
for f in sorted(glob.glob('/tmp/exp189/e239b_base_meta_*.json')):
    eng += json.load(open(f))['trade_log']
print('engine total:', len(eng), 'net:', round(sum(t['pnl'] for t in eng),2))

# engine day+side cells
eng_cells = {}
for t in eng:
    eng_cells[(t['ts'], t['side'])] = t['pnl']

# andha aggregation by (date, side)
andh_day = defaultdict(lambda: [0, 0.0, 0, 0.0])  # nW, grossW, nL, grossL
for t in andha:
    d = t['entry_ts'][:10]; s = t['side']
    c = andh_day[(d, s)]
    if t['pnl'] > 0: c[0] += 1; c[1] += t['pnl']
    else: c[2] += 1; c[3] += t['pnl']

# andha winners split: in-engine-cell vs outside
w_in_n = w_in_g = w_out_n = w_out_g = 0
l_out_g = 0.0
days_eng = set(d for d, s in eng_cells)
for (d, s), (nw, gw, nl, gl) in andh_day.items():
    if (d, s) in eng_cells:
        w_in_n += nw; w_in_g += gw
    else:
        w_out_n += nw; w_out_g += gw
    l_out_g += gl
print()
print('=== ANDHA winners: engine-cell ke andar vs bahar (day+side) ===')
print('in-cell  :', w_in_n, 'winners  gross', round(w_in_g, 2))
print('outside  :', w_out_n, 'winners  gross', round(w_out_g, 2))
print('andha total gross W:', round(w_in_g + w_out_g, 2))

# days engine flat (no trade at all) — andha kya kamaya wahan
flat_nw = flat_gw = 0
flat_nl = flat_gl = 0.0
for (d, s), (nw, gw, nl, gl) in andh_day.items():
    if d not in days_eng:
        flat_nw += nw; flat_gw += gw; flat_nl += nl; flat_gl += gl
print()
print('=== ENGINE-FLAT days (koi trade hi nahi): andha ka result ===')
print('winners:', flat_nw, 'gross', round(flat_gw, 2), '| losers:', flat_nl, 'gross', round(flat_gl, 2), '| net', round(flat_gw + flat_gl, 2))

# engine-booked days par andha ka net — kya engine ka chuna hua cell best tha?
same_nw = same_gw = same_nl = same_gl = 0.0
for (d, s), (nw, gw, nl, gl) in andh_day.items():
    if (d, s) in eng_cells:
        same_nw += nw; same_gw += gw; same_nl += nl; same_gl += gl
print()
print('=== ENGINE-BOOKED cells par andha (sab trades us din+side) ===')
print('winners:', same_nw, round(same_gw, 2), '| losers:', same_nl, round(same_gl, 2), '| net', round(same_gw + same_gl, 2))
print('engine ka wahan net:', round(sum(eng_cells.values()), 2))

# top andha winners outside engine cells — engine ne kya chhoda
outside_wins = []
for t in andha:
    d = t['entry_ts'][:10]; s = t['side']
    if t['pnl'] > 0 and (d, s) not in eng_cells:
        outside_wins.append((t['pnl'], d, s, t['entry_ts'][11:16], t['bars']))
outside_wins.sort(reverse=True)
print()
print('=== TOP-15 andha winners jo engine ne BOOK NAHI kiye (day+side cell outside) ===')
for p, d, s, hm, b in outside_wins[:15]:
    print(f'{d} {s.upper():4s} entry {hm}UTC +{p:.2f} ({b} bars)')
tot = sum(x[0] for x in outside_wins)
print('outside-winners total gross:', round(tot, 2))

# engine trade ke din same-side andha net vs engine pnl — engine ne better pakda ya worse?
better = worse = same = 0
diff_sum = 0.0
for (d, s), ep in eng_cells.items():
    an = andh_day.get((d, s))
    if not an: continue
    anet = an[1] + an[3]
    diff_sum += ep - anet
    if ep > anet: better += 1
    elif ep < anet: worse += 1
    else: same += 1
print()
print('=== ENGINE vs ANDHA same-cell (din+side): kiski exit better ===')
print('engine better:', better, '| andha better:', worse, '| tie:', same, '| total engine-edge:', round(diff_sum, 2))
