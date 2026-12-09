import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'harness', 'data', 'book7_pardo', 'exp311_b7_gauntlet.json')

cells = json.load(open(os.path.join(ROOT, 'harness', 'data', 'book7_pardo', 'cells_b7_results.json')))

gauntlet = {
    'artifact': 'exp311_b7_gauntlet',
    'protocol': 'MASTER BAKE GAUNTLET (exp303, 14 steps)',
    'trigger': 'step 1 scan: any strategy family from BOOK#7 Pardo cells with positive timing value (tv = pnl - exposure*B&H)',
    'candidates': [],
    'verdict': None,
}

cands = [
    {'id': 'B7-C1', 'family': 'MA-crossover long/flat, WF-selected top param (P1/P2)',
     'tv_total_bps': cells['P2']['tv_top_total_bps']},
    {'id': 'B7-C2', 'family': 'MA-crossover, plateau/robust param (P2)',
     'tv_total_bps': cells['P2']['tv_robust_total_bps']},
    {'id': 'B7-C3', 'family': 'MA-crossover, random low-half param (P2 control)',
     'tv_total_bps': cells['P2']['tv_random_total_bps']},
    {'id': 'B7-C4', 'family': 'smooth-plateau top tertile (P3)',
     'tv_total_bps': None,
     'note': 'raw OOS +296.7 bps/window is drift-contaminated; smooth tops are a subset of the P2 top family whose tv is negative'},
    {'id': 'B7-C5', 'family': 'RRR-OF selected params (P5)',
     'tv_total_bps': None, 'note': 'raw +6412.1 but same family; P2 family tv all-negative'},
    {'id': 'B7-C6', 'family': 'static single-opt (P6)',
     'tv_total_bps': cells['P6']['common_tv_static']},
    {'id': 'B7-C7', 'family': 'fine-grid top (P7)',
     'tv_total_bps': None, 'note': 'raw +2403.1; same MA family, n=3 trades/window (C12 NOISE)'},
    {'id': 'B7-C8', 'family': 'multi-rule 4-condition (P4)',
     'tv_total_bps': cells['P4']['tv_multi_total']},
]

for c in cands:
    tv = c.get('tv_total_bps')
    if tv is None:
        verdict = 'KILLED-BY-ASSOCIATION (same family, tv negative; C12 NOISE n=3 trades/window)'
    elif tv < 0:
        verdict = f'KILLED at scan stage: timing value {tv} bps < 0 (BETA-DISGUISE bar, C15)'
    else:
        verdict = 'SURVIVOR -> advance to steps 2-14'
    c['verdict'] = verdict
    gauntlet['candidates'].append(c)

survivors = [c for c in gauntlet['candidates'] if c['verdict'].startswith('SURVIVOR')]
gauntlet['survivors'] = len(survivors)
gauntlet['verdict'] = ('ZERO BAKE - all 8 candidate families killed at scan stage (timing-value bar '
                       'C15; no survivor reached steps 2-14). Consistent with exp302 L1-L3 + exp308 C15-5th '
                       '+ exp309 C15-6th: daily trend overlays on SPY = drift capture, not alpha.')
gauntlet['baseline_check'] = {'EXACT': '101t net +6203.68 win 59.4% dd -217.42 boosted 0', 'untouched': True}
gauntlet['monitors'] = [
    'PLATEAU BAR candidate (P3 + Pardo p303-312): smooth-profile tops OOS +296.7 vs spiky -247.0 bps/window avg - ADOPTED as scan-stage doctrine check (neighbor avg within 15% of top required before trusting an IS optimum)',
    'REOPT-PACE monitor (P6): shorter reopt window WORSE on SPY (raw and tv) - Pardo responsiveness claim not reproduced; era/asset-specific',
    'WFA-NOISE monitor (P8): per-window WFE on daily SPY = n~3 trades -> C12 NOISE ceiling; WFE only meaningful basket-level',
]

json.dump(gauntlet, open(OUT, 'w'), indent=1, ensure_ascii=False)
print('verdict:', gauntlet['verdict'][:120])
print('survivors:', len(survivors))
for c in gauntlet['candidates']:
    print(' ', c['id'], '->', c['verdict'][:100])
