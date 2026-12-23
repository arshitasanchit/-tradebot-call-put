import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp308_b15_cells import (load_daily, ma_cum, stdev, max_dd,
                              assert_distinct, sanity_synth, BASELINE)

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   'harness', 'data', 'book7_pardo', 'cells_b7_results.json')
res = {}

dates, OHLC = load_daily()
C = [b[3] for b in OHLC]
N = len(C)
RET = [0.0] + [C[i] / C[i - 1] - 1 for i in range(1, N)]

FAST = [5, 10, 15, 20, 25, 30, 40, 50]
SLOW = [50, 75, 100, 125, 150, 175, 200]
GRID = [(f, s) for f in FAST for s in SLOW if f < s]

_pos_cache = {}
def positions(f, s):
    if (f, s) in _pos_cache:
        return _pos_cache[(f, s)]
    pos = [0] * N
    for i in range(1, N):
        fa = ma_cum(C, f, i)
        sa = ma_cum(C, s, i)
        pos[i] = 1 if (fa is not None and sa is not None and fa > sa) else 0
    _pos_cache[(f, s)] = pos
    return pos

def seg_pnl(f, s, a, b):
    pos = positions(f, s)
    tot = 0.0
    eq = [0.0]
    for i in range(a + 1, b):
        tot += pos[i - 1] * RET[i]
        eq.append(tot)
    return tot * 1e4, eq

def seg_trades(f, s, a, b):
    pos = positions(f, s)
    n = 0
    prev = 0
    for i in range(a, b):
        if pos[i] != prev:
            n += 1
            prev = pos[i]
    return n

def ddf(eq):
    return max_dd([e for e in eq]) if eq else 0.0

IDX = {d: i for i, d in enumerate(dates)}

def bh_pnl(a, b):
    return sum(RET[i] for i in range(a + 1, b)) * 1e4

def exposure(f, s, a, b):
    pos = positions(f, s)
    return sum(pos[i - 1] for i in range(a + 1, b)) / max(1, (b - a - 1))

# ---------------- P0: C9 synthetic sanity + C1 cross-impl ----------------
p0 = {}
p0['c9_synth'] = sanity_synth()
ma_a = [ma_cum(C, 60, i) for i in range(300, N)]
run = sum(C[300 - 59:301])
ma_b = [run / 60.0]
for i in range(301, N):
    run += C[i] - C[i - 60]
    ma_b.append(run / 60.0)
mism = sum(1 for x, y in zip(ma_a, ma_b) if abs(x - y) > 1e-9)
p0['c1_cross_impl'] = {'method': 'MA60 rolling-window vs incremental-sum',
                       'mismatches': f'{mism}/{len(ma_a)}',
                       'verdict': 'PASS' if mism == 0 else 'FAIL'}
res['P0'] = p0

# ---------------- P1: Walk-Forward Analysis / WFE (CH11) ----------------
IS_LEN, OOS_LEN = 504, 126
wfe_list, rows = [], []
i0 = 0
wf_no = 0
while i0 + IS_LEN + OOS_LEN <= N:
    a, b, c = i0, i0 + IS_LEN, i0 + IS_LEN + OOS_LEN
    best, best_p = None, None
    for (f, s) in GRID:
        pnl, _ = seg_pnl(f, s, a, b)
        if best is None or pnl > best:
            best, best_p = pnl, (f, s)
    oos, oos_eq = seg_pnl(best_p[0], best_p[1], b, c)
    is_ann = best * (252.0 / IS_LEN)
    oos_ann = oos * (252.0 / OOS_LEN)
    wfe = (oos_ann / is_ann * 100.0) if is_ann > 0 else None
    wfe_list.append(wfe)
    rows.append({'wf': wf_no, 'oos_start': dates[b], 'oos_end': dates[c - 1],
                 'is_best': list(best_p), 'is_pnl': round(best, 1), 'oos_pnl': round(oos, 1),
                 'is_ann': round(is_ann, 1), 'oos_ann': round(oos_ann, 1),
                 'wfe_pct': None if wfe is None else round(wfe, 1),
                 'oos_trades': seg_trades(best_p[0], best_p[1], b, c)})
    i0 += OOS_LEN
    wf_no += 1
wfes = [w for w in wfe_list if w is not None]
oos_pos = sum(1 for r in rows if r['oos_pnl'] > 0)
pre = [r for r in rows if r['oos_start'] < '2022']
post = [r for r in rows if r['oos_start'] >= '2022']
res['P1'] = {
    'claim': 'Pardo CH11: WFA sequential IS-optimize/OOS-trade; WFE (OOS/IS annualized) measures robustness; sound strategies keep substantial WFE',
    'method': 'MA-crossover long/flat grid (8x7 fast<slow), IS 504d / OOS 126d rolling, C10-correct pos[i-1]*ret[i]',
    'n_windows': len(rows),
    'wfe_median_pct': round(sorted(wfes)[len(wfes) // 2], 1) if wfes else None,
    'wfe_min': round(min(wfes), 1) if wfes else None,
    'wfe_max': round(max(wfes), 1) if wfes else None,
    'wfe_none_windows': sum(1 for w in wfe_list if w is None),
    'oos_positive_windows': f'{oos_pos}/{len(rows)}',
    'pre2022_oos_pos': f"{sum(1 for r in pre if r['oos_pnl'] > 0)}/{len(pre)}",
    'post2022_oos_pos': f"{sum(1 for r in post if r['oos_pnl'] > 0)}/{len(post)}",
    'total_oos_pnl_bps': round(sum(r['oos_pnl'] for r in rows), 1),
    'rows': rows,
}

# ---------------- P2: IS-top vs robust vs random OOS (CH10/CH13) ----------------
p2_windows = []
for r in res['P1']['rows']:
    b = IDX[r['oos_start']]
    a = b - IS_LEN
    c = b + OOS_LEN
    prof = {}
    for (f, s) in GRID:
        pnl, _ = seg_pnl(f, s, a, b)
        prof[(f, s)] = pnl
    ranked = sorted(prof.items(), key=lambda kv: -kv[1])
    top_p = ranked[0][0]
    top_decile = [p for p, _ in ranked[:max(1, len(ranked) // 10)]]
    robust_p = top_decile[len(top_decile) // 2]
    rand_pool = [p for p, _ in ranked[len(ranked) // 2:]]
    rand_p = rand_pool[len(rand_pool) // 2]
    oos_top, _ = seg_pnl(top_p[0], top_p[1], b, c)
    oos_rob, _ = seg_pnl(robust_p[0], robust_p[1], b, c)
    oos_rand, _ = seg_pnl(rand_p[0], rand_p[1], b, c)
    p2_windows.append({'oos_start': r['oos_start'], 'is_top': list(top_p),
                       'is_robust': list(robust_p), 'is_random': list(rand_p),
                       'oos_top': round(oos_top, 1), 'oos_robust': round(oos_rob, 1),
                       'oos_random': round(oos_rand, 1)})
tot_top = sum(w['oos_top'] for w in p2_windows)
tot_rob = sum(w['oos_robust'] for w in p2_windows)
tot_rand = sum(w['oos_random'] for w in p2_windows)
for w in p2_windows:
    b = IDX[w['oos_start']]
    c = b + OOS_LEN
    bh = bh_pnl(b, c)
    for cls in ('top', 'robust', 'random'):
        p = tuple(w[f'is_{cls}'])
        expo = exposure(p[0], p[1], b, c)
        w[f'expo_{cls}'] = round(expo, 3)
        w[f'tv_{cls}'] = round(w[f'oos_{cls}'] - expo * bh, 1)
tv_top = sum(w['tv_top'] for w in p2_windows)
tv_rob = sum(w['tv_robust'] for w in p2_windows)
tv_rand = sum(w['tv_random'] for w in p2_windows)
res['P2'] = {
    'claim': 'Pardo CH10/13: IS-optimized top parameter underperforms out-of-sample vs robust/plateau selection; optimization does not maximize real-time profit',
    'oos_top_total_bps': round(tot_top, 1), 'oos_robust_total_bps': round(tot_rob, 1),
    'oos_random_total_bps': round(tot_rand, 1),
    'tv_top_total_bps': round(tv_top, 1), 'tv_robust_total_bps': round(tv_rob, 1),
    'tv_random_total_bps': round(tv_rand, 1),
    'exposure_note': 'raw OOS totals are drift-contaminated (long/flat on SPY); tv = oos - exposure*B&H per window (C15 lens)',
    'top_gt_robust_windows': sum(1 for w in p2_windows if w['oos_top'] > w['oos_robust']),
    'n': len(p2_windows), 'windows': p2_windows,
}

# ---------------- P3: spiky vs plateau neighbor check (CH10 p300-312) ----------------
p3_windows = []
for r in res['P1']['rows']:
    b = IDX[r['oos_start']]
    a = b - IS_LEN
    c = b + OOS_LEN
    prof = {p: seg_pnl(p[0], p[1], a, b)[0] for p in GRID}
    ranked = sorted(prof.items(), key=lambda kv: -kv[1])
    top_p = ranked[0][0]
    nbrs = []
    for df, ds in [(5, 0), (-5, 0), (0, 25), (0, -25)]:
        q = (top_p[0] + df, top_p[1] + ds)
        if q in prof:
            nbrs.append(prof[q])
    nbr_avg = sum(nbrs) / len(nbrs) if nbrs else 0.0
    top_v = prof[top_p]
    oos, _ = seg_pnl(top_p[0], top_p[1], b, c)
    p3_windows.append({'oos_start': r['oos_start'], 'top': list(top_p),
                       'is_top': round(top_v, 1), 'nbr_avg': round(nbr_avg, 1),
                       'spike_ratio': round(top_v - nbr_avg, 1), 'oos': round(oos, 1)})
sp = [w for w in p3_windows if w['is_top'] > 0]
spikes = sorted(sp, key=lambda w: w['spike_ratio'])
k = max(1, len(spikes) // 3)
lo = spikes[:k]
hi = spikes[-k:]
res['P3'] = {
    'claim': 'Pardo CH10: spiky profiles (top far above neighbors) = statistical artifacts; plateau tops transfer OOS, spikes do not',
    'method': 'per WF window: IS-top vs avg of available grid neighbors; tertile split by spike size; compare OOS',
    'smooth_top3_oos_avg': round(sum(w['oos'] for w in hi) / len(hi), 1),
    'spiky_bot3_oos_avg': round(sum(w['oos'] for w in lo) / len(lo), 1),
    'smooth_oos_positive': f"{sum(1 for w in hi if w['oos'] > 0)}/{len(hi)}",
    'spiky_oos_positive': f"{sum(1 for w in lo if w['oos'] > 0)}/{len(lo)}",
    'n_positive_is_windows': len(sp),
    'windows': p3_windows,
}

# ---------------- P4: degrees-of-freedom burden (CH13 p383-386) ----------------
def multi_rule_pos():
    pos = [0] * N
    trend = positions(20, 100)
    for i in range(1, N):
        ma_f = ma_cum(C, 10, i)
        ma_s = ma_cum(C, 30, i)
        cond = (ma_f is not None and ma_s is not None and ma_f > ma_s
                and C[i] > ma_f and trend[i] == 1 and RET[i] > 0)
        pos[i] = 1 if cond else 0
    return pos

MP = multi_rule_pos()
p4_rows = []
i0 = 0
while i0 + IS_LEN + OOS_LEN <= N:
    a, b, c = i0, i0 + IS_LEN, i0 + IS_LEN + OOS_LEN
    best, best_p = None, None
    for (f, s) in GRID:
        pnl, _ = seg_pnl(f, s, a, b)
        if best is None or pnl > best:
            best, best_p = pnl, (f, s)
    oos_simple, _ = seg_pnl(best_p[0], best_p[1], b, c)
    tot = 0.0
    for i in range(b + 1, c):
        tot += MP[i - 1] * RET[i]
    multi_bps = tot * 1e4
    bh = bh_pnl(b, c)
    expo_s = exposure(best_p[0], best_p[1], b, c)
    expo_m = sum(MP[i - 1] for i in range(b + 1, c)) / max(1, (c - b - 1))
    p4_rows.append({'oos_start': dates[b], 'simple_is': round(best, 1),
                    'simple_oos': round(oos_simple, 1), 'multi_oos': round(multi_bps, 1),
                    'expo_simple': round(expo_s, 3), 'expo_multi': round(expo_m, 3),
                    'tv_simple': round(oos_simple - expo_s * bh, 1),
                    'tv_multi': round(multi_bps - expo_m * bh, 1)})
    i0 += OOS_LEN
wfe_s = [r['simple_oos'] / r['simple_is'] * 100 for r in p4_rows if r['simple_is'] > 0]
res['P4'] = {
    'claim': 'Pardo CH13: rules/conditions consume degrees of freedom; multi-rule strategies burden the sample and degrade OOS vs simple ones',
    'simple_params': 2, 'multi_rule_conditions': 4,
    'simple_oos_total': round(sum(r['simple_oos'] for r in p4_rows), 1),
    'multi_oos_total': round(sum(r['multi_oos'] for r in p4_rows), 1),
    'tv_simple_total': round(sum(r['tv_simple'] for r in p4_rows), 1),
    'tv_multi_total': round(sum(r['tv_multi'] for r in p4_rows), 1),
    'tv_note': 'C15 lens: raw totals drift-contaminated; tv = oos - exposure*B&H',
    'simple_wfe_median_pct': round(sorted(wfe_s)[len(wfe_s) // 2], 1) if wfe_s else None,
    'rows': p4_rows,
}

# ---------------- P5: objective function net vs RRR (CH9/CH12) ----------------
p5_rows = []
i0 = 0
while i0 + IS_LEN + OOS_LEN <= N:
    a, b, c = i0, i0 + IS_LEN, i0 + IS_LEN + OOS_LEN
    best_net, best_net_p = None, None
    best_rrr, best_rrr_p = None, None
    for (f, s) in GRID:
        pnl, eq = seg_pnl(f, s, a, b)
        dd = ddf(eq)
        rrr = pnl / abs(dd) if dd < 0 else (1e9 if pnl > 0 else 0)
        if best_net is None or pnl > best_net:
            best_net, best_net_p = pnl, (f, s)
        if best_rrr is None or rrr > best_rrr:
            best_rrr, best_rrr_p = rrr, (f, s)
    oos_net, eq_net = seg_pnl(best_net_p[0], best_net_p[1], b, c)
    oos_rrr, eq_rrr = seg_pnl(best_rrr_p[0], best_rrr_p[1], b, c)
    p5_rows.append({'oos_start': dates[b], 'net_of': list(best_net_p), 'rrr_of': list(best_rrr_p),
                    'oos_net_of': round(oos_net, 1), 'oos_rrr_of': round(oos_rrr, 1),
                    'dd_net_of': round(ddf(eq_net), 1), 'dd_rrr_of': round(ddf(eq_rrr), 1)})
    i0 += OOS_LEN
res['P5'] = {
    'claim': 'Pardo: net profit is inadequate as an objective function; risk-adjusted OF (return/retracement) selects sturdier parameter sets',
    'of_net_oos_total': round(sum(r['oos_net_of'] for r in p5_rows), 1),
    'of_rrr_oos_total': round(sum(r['oos_rrr_of'] for r in p5_rows), 1),
    'of_net_oos_dd_sum': round(sum(r['dd_net_of'] for r in p5_rows), 1),
    'of_rrr_oos_dd_sum': round(sum(r['dd_rrr_of'] for r in p5_rows), 1),
    'same_pick_windows': sum(1 for r in p5_rows if r['net_of'] == r['rrr_of']),
    'n': len(p5_rows), 'rows': p5_rows,
}

# ---------------- P6: reoptimization pace (CH6 p203, CH11) ----------------
def wfa_run(is_len, oos_len, reopt):
    tot = 0.0
    wins = 0
    n = 0
    i0 = 0
    cur_p = None
    wr = []
    while i0 + is_len + oos_len <= N:
        a, b, c = i0, i0 + is_len, i0 + is_len + oos_len
        if reopt or cur_p is None:
            best, cur_p = None, None
            for (f, s) in GRID:
                pnl, _ = seg_pnl(f, s, a, b)
                if best is None or pnl > best:
                    best, cur_p = pnl, (f, s)
        pnl, _ = seg_pnl(cur_p[0], cur_p[1], b, c)
        bh = bh_pnl(b, c)
        expo = exposure(cur_p[0], cur_p[1], b, c)
        wr.append({'start': dates[b], 'pnl': round(pnl, 1), 'tv': round(pnl - expo * bh, 1)})
        tot += pnl
        wins += 1 if pnl > 0 else 0
        n += 1
        if not reopt and cur_p is not None:
            b2 = i0 + oos_len
            while b2 + oos_len <= N:
                pnl2, _ = seg_pnl(cur_p[0], cur_p[1], b2, b2 + oos_len)
                bh2 = bh_pnl(b2, b2 + oos_len)
                expo2 = exposure(cur_p[0], cur_p[1], b2, b2 + oos_len)
                wr.append({'start': dates[b2], 'pnl': round(pnl2, 1),
                           'tv': round(pnl2 - expo2 * bh2, 1)})
                tot += pnl2
                wins += 1 if pnl2 > 0 else 0
                n += 1
                b2 += oos_len
            break
        i0 += oos_len
    return {'total_oos': round(tot, 1), 'windows': n, 'positive': wins, 'rows': wr}

r6 = wfa_run(504, 126, True)
r6b = wfa_run(504, 252, True)
r6c = wfa_run(1008, 252, True)
r6d = wfa_run(504, 126, False)
common = min(r6['windows'], r6d['windows'])
tv6 = sum(w['tv'] for w in r6['rows'][:common])
tv6d = sum(w['tv'] for w in r6d['rows'][:common])
raw6 = sum(w['pnl'] for w in r6['rows'][:common])
raw6d = sum(w['pnl'] for w in r6d['rows'][:common])

res['P6'] = {
    'claim': 'Pardo: shorter optimization window = more responsive/more fragile; frequent reoptimization adapts the strategy',
    'reopt_6m_IS504': {k: v for k, v in r6.items() if k != 'rows'},
    'reopt_1y_IS504_OOS252': {k: v for k, v in r6b.items() if k != 'rows'},
    'reopt_2y_IS1008_OOS252': {k: v for k, v in r6c.items() if k != 'rows'},
    'static_once_IS504_no_reopt': {k: v for k, v in r6d.items() if k != 'rows'},
    'common_windows': common,
    'common_raw_6m': round(raw6, 1), 'common_raw_static': round(raw6d, 1),
    'common_tv_6m': round(tv6, 1), 'common_tv_static': round(tv6d, 1),
    'tv_note': 'like-for-like on first common windows; tv = pnl - exposure*B&H (C15 lens)',
    'rows_static': r6d['rows'],
}

# ---------------- P7: scan granularity coarse vs fine (CH13 p389-391) ----------------
FINE_F = list(range(5, 51))
FINE_S = list(range(50, 201, 2))
FINE = [(f, s) for f in FINE_F for s in FINE_S if f < s]
p7_rows = []
i0 = 0
while i0 + IS_LEN + OOS_LEN <= N:
    a, b, c = i0, i0 + IS_LEN, i0 + IS_LEN + OOS_LEN
    bc, bp = None, None
    for (f, s) in GRID:
        pnl, _ = seg_pnl(f, s, a, b)
        if bc is None or pnl > bc:
            bc, bp = pnl, (f, s)
    bf, fp = None, None
    for (f, s) in FINE:
        pnl, _ = seg_pnl(f, s, a, b)
        if bf is None or pnl > bf:
            bf, fp = pnl, (f, s)
    oos_c, _ = seg_pnl(bp[0], bp[1], b, c)
    oos_f, _ = seg_pnl(fp[0], fp[1], b, c)
    p7_rows.append({'oos_start': dates[b], 'coarse': list(bp), 'fine': list(fp),
                    'is_coarse': round(bc, 1), 'is_fine': round(bf, 1),
                    'oos_coarse': round(oos_c, 1), 'oos_fine': round(oos_f, 1)})
    i0 += OOS_LEN
res['P7'] = {
    'claim': 'Pardo: overly fine scan steps chase noise and produce spurious optima; coarse steps are appropriate',
    'coarse_grid_n': len(GRID), 'fine_grid_n': len(FINE),
    'fine_wins_IS': f"{sum(1 for r in p7_rows if r['is_fine'] > r['is_coarse'])}/{len(p7_rows)}",
    'oos_coarse_total': round(sum(r['oos_coarse'] for r in p7_rows), 1),
    'oos_fine_total': round(sum(r['oos_fine'] for r in p7_rows), 1),
    'rows': p7_rows,
}

# ---------------- P8: trade-count / standard error (CH6 p183-186, CH13 p388) ----------------
p8_rows = []
for r in res['P1']['rows']:
    nt = r['oos_trades']
    se = 100.0 / (nt ** 0.5) if nt > 0 else None
    p8_rows.append({'oos_start': r['oos_start'], 'n_trades': nt,
                    'se_pct': None if se is None else round(se, 1), 'oos': r['oos_pnl']})
lo_n = [r for r in p8_rows if r['n_trades'] < 30]
hi_n = [r for r in p8_rows if r['n_trades'] >= 30]
res['P8'] = {
    'claim': 'Pardo: small samples carry large standard error (SE=1/sqrt(n)); low-trade OOS windows are unreliable',
    'windows_n_lt30': len(lo_n), 'windows_n_ge30': len(hi_n),
    'lt30_oos_positive': f"{sum(1 for r in lo_n if r['oos'] > 0)}/{len(lo_n)}" if lo_n else 'n/a',
    'ge30_oos_positive': f"{sum(1 for r in hi_n if r['oos'] > 0)}/{len(hi_n)}" if hi_n else 'n/a',
    'median_trades': sorted(r['n_trades'] for r in p8_rows)[len(p8_rows) // 2],
    'rows': p8_rows,
}

# ---------------- P9: data census (C10-aligned) ----------------
viol = sum(1 for b in OHLC if not (b[2] <= min(b[0], b[3]) and b[1] >= max(b[0], b[3]) and b[2] > 0))
import datetime as _dt
big_gaps = 0
prev = None
for d in dates:
    if prev is not None:
        dd = (_dt.date.fromisoformat(d) - _dt.date.fromisoformat(prev)).days
        if dd > 6:
            big_gaps += 1
    prev = d
moves4 = sum(1 for i in range(1, N) if abs(RET[i]) > 0.04)
res['P9'] = {'days': N, 'first': dates[0], 'last': dates[-1],
             'ohlc_violations': viol, 'gaps_gt6d': big_gaps, 'moves_gt4pct': moves4,
             'verdict': 'DATA CLEAN' if viol == 0 else 'DATA ISSUES'}

assert_distinct('P2 totals', [tot_top, tot_rob, tot_rand], ['top', 'robust', 'random'])
assert_distinct('P5 OF oos', [res['P5']['of_net_oos_total'], res['P5']['of_rrr_oos_total']], ['net', 'rrr'])
assert_distinct('P7 oos', [res['P7']['oos_coarse_total'], res['P7']['oos_fine_total']], ['coarse', 'fine'])

for k, v in res.items():
    out = {kk: vv for kk, vv in v.items() if kk != 'rows'} if isinstance(v, dict) else v
    print(k, '->', json.dumps(out, ensure_ascii=False)[:420])
json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
print('saved', OUT)
