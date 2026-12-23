import json

P = 'harness/data/book7_pardo/pagemap_book7_pardo.json'
pm = json.load(open(P))

TESTED = {}
for p in (314, 315, 316, 318, 327, 331, 332, 343, 345):
    TESTED[p] = 'TESTED (P1 WFA/WFE)'
for p in (282, 283, 285, 286, 303, 305, 306, 307, 312):
    TESTED[p] = 'TESTED (P2 opt-curve)'
for p in (300, 301, 302, 308, 309, 310):
    TESTED[p] = 'TESTED (P3 plateau/spike)'
for p in (383, 384, 385, 386):
    TESTED[p] = 'TESTED (P4 DOF)'
for p in (271, 272, 273, 274, 277, 280, 359):
    TESTED[p] = 'TESTED (P5 objective function)'
for p in (203, 321, 322, 323, 336, 337):
    TESTED[p] = 'TESTED (P6 reopt pace)'
for p in (289, 290, 291, 292, 293, 389, 390, 391):
    TESTED[p] = 'TESTED (P7 scan granularity)'
for p in (183, 184, 185, 186, 187, 188, 388):
    TESTED[p] = 'TESTED (P8 standard error)'

changed = 0
for e in pm['entries']:
    if e['page'] in TESTED:
        e['bake_status'] = TESTED[e['page']]
        changed += 1

counts = {}
tc = {}
for e in pm['entries']:
    base = e['bake_status'].split(' ')[0]
    counts[base] = counts.get(base, 0) + 1
    tc[e['torch']] = tc.get(e['torch'], 0) + 1
pm['counters'] = {'bake_status': counts, 'torch': tc}
pm['tested_note'] = ('TESTED pages mapped to cells P1-P9 (harness/exp311_b7_cells.py); '
                     'verdicts in cells_b7_results.json + exp311_b7_gauntlet.json (ZERO BAKE).')

json.dump(pm, open(P, 'w'), indent=1, ensure_ascii=False)
print('TESTED tags:', changed, '| counters:', counts, '| torch:', tc)
