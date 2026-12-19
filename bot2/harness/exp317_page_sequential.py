"""exp317 v2 — ALL-PAGE SEQUENTIAL BAKE (user order: sab 36,708 pages, har ek line,
har element (written/formula/graph/diagram/image-caption), author-standalone,
ek-ek cheez single-variable, improve -> bake; koi page nahi chhodna).

Har page: fulltext text -> HAR seekh line -> classify:
  ENGINE-TESTABLE (single knob) -> screen (override-cache: identical rule 1 baar test,
  evidence sab pages ka) | DOCTRINE | NO-ENGINE-ABLE
Resume-safe: /tmp/exp317_queue.json (sab pages) + /tmp/exp317_results.json + /tmp/exp317_ovcache.json
"""
import os, sys, re, json, glob

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE_F = '/tmp/exp317_queue.json'
RES_F = os.environ.get('EXP317_RES_F', os.path.join(REPO, 'harness/data/exp317_page_sequential/results_live.json'))
OVC_F = '/tmp/exp317_ovcache.json'

KEY = {
 'loss_kam': re.compile(r"\b(avoid|never|do not|don't|risk|wrong|mistake|trap|danger|warning|caution|fail|loss|losing|beware|pitfall)\b", re.I),
 'protect': re.compile(r"\b(protect|hedge|limit|cap|guard|stop|safety|worst[- ]case|drawdown)\b", re.I),
 'direction': re.compile(r"\b(focus|watch|monitor|prefer|should|better|best|key|important|note|signal|trend|regime)\b", re.I),
 'seekh_formula': re.compile(r"(=|formula|equation|model|sigma|delta|gamma|vega|theta|vol)", re.I),
}
CAPTION = re.compile(r"^(figure|table|exhibit|chapter|stylized|source|note:|\d+\.\d+\s)", re.I)
MODAL = re.compile(r"\b(should|never|always|avoid|must|use|using|better|prefer|do not|don't|when|if|because|increases|decreases|underestimates|overestimates|biased|risk|risky|loss|win|profit|protect|stop|hedge|size|sizing|entry|exit)\b", re.I)
KNOB_MAP = [
 (re.compile(r"\bvix\b.*\b(percentile|regime|high|spike)\b|\bpercentile\b.*\bvix\b", re.I), 'vix_percentile_gate', {'al_mid_pctl': 75.0, 'al_mid_mult': 1.25}),
 (re.compile(r"\bsize\b.*\b(volatility|vix|vol)\b|\bvol.*\bsizing\b", re.I), 'vol_target_sizing', {'vts_ref': 16.0, 'vts_k': 0.25, 'vts_cap': 1.5}),
 (re.compile(r"\b(after|post)\b.*\bloss(es)?\b|\blost\b", re.I), 'after_loss_mult', {'risk': {'after_loss_mult': 1.25}}),
 (re.compile(r"\bstop\b.*\bloss\b|\bstop[- ]loss\b", re.I), 'stop_loss_pct', {'fx': {'stop_loss_pct': 24.0}}),
 (re.compile(r"\btrend\b.*\bfilter\b|\badx\b", re.I), 'adx_trend_filter', {'risk': {'adx_lo_th': 22.0}}),
 (re.compile(r"\b(profit|target)\b.*\b(take|target)\b|\btake[- ]profit\b", re.I), 'tp_pct', {'fx': {'tp_pct': 8.0}}),
 (re.compile(r"\bvolume\b.*\b(confirm|account|filter)\b", re.I), 'volume_filter', {'fx': {'min_truth_score': 4}}),
 (re.compile(r"\bdrawdown\b.*\b(size|reduce|cut)\b|\breduce\b.*\bsize\b", re.I), 'dd_size_ladder', {'k2_ladder': True}),
 (re.compile(r"\brange\b.*\b(high|expansion|volatility)\b|\bhigh[- ]vol\b.*\brange\b", re.I), 'high_vol_range', {'fx': {'high_vol_range_pct': 0.009}}),
 (re.compile(r"\brsi\b", re.I), 'rsi_bands', {'fx': {'rsi_block_hi': 70.0, 'rsi_block_lo': 30.0}}),
]

def load_fulltext(book_stem):
    for c in [f'{REPO}/books/{book_stem}_fulltext.txt'] + glob.glob(f'{REPO}/books/{book_stem}*_fulltext.txt'):
        if os.path.exists(c):
            marker, part = ('--- PAGE ', '---') if 'trading_in_the_zone' in book_stem else ('===PAGE ', '===')
            pages = {}
            for b in open(c, encoding='utf-8', errors='ignore').read().split(marker)[1:]:
                n, _, t = b.partition(part)
                try: pages[int(n.strip())] = t
                except ValueError: pass
            return pages
    return {}

def seekh_lines(text):
    out = []
    for ln in text.split('\n'):
        ln = ln.strip()
        if len(ln) < 40 or len(ln) > 400: continue
        if CAPTION.match(ln): continue
        if not MODAL.search(ln): continue
        out.append(ln)
    return out[:8]

def classify_line(ln):
    for rx, name, over in KNOB_MAP:
        if rx.search(ln): return ('ENGINE-TESTABLE', name, over)
    return ('DOCTRINE', None, None)

def build_queue():
    q = []
    for f in sorted(glob.glob(f'{REPO}/books/exp315_element_registry_*.json')):
        stem = os.path.basename(f).replace('exp315_element_registry_', '').replace('.json', '')
        r = json.load(open(f))
        for p in r['pages']:
            q.append({'book': stem, 'page': p['p'], 'fig_ocr': p.get('fig_ocr', ''),
                      'structures': p.get('structures', []) or [], 'raster': p.get('raster', 0)})
    return q

def ovcache():
    return json.load(open(OVC_F)) if os.path.exists(OVC_F) else {}

def atomic_dump(res):
    tmp = RES_F + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(res, f, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, RES_F)

def main():
    q = json.load(open(QUEUE_F)) if os.path.exists(QUEUE_F) else build_queue()
    json.dump(q, open(QUEUE_F, 'w'))
    try:
        res = json.load(open(RES_F))
    except Exception as ex:
        raise SystemExit(f'ABORT: results file corrupt/unreadable, refusing to restart from empty: {ex}')
    done = {(x['book'], x['page']) for x in res['processed']}
    ovc = ovcache()
    sys.path.insert(0, os.path.join(REPO, 'harness'))
    from exp189_batch import run_local
    BASE = {'net': 6203.68, 'dd': -217.42}
    budget = int(os.environ.get('EXP317_BUDGET', '12'))
    budget = float('inf') if budget <= 0 else budget
    ft_cache = {}
    n = 0
    stack = res.get('stack', [])          # baked overrides (compounding)
    baseline = res.get('baseline', {'net': 6203.68, 'dd': -217.42})
    bakes = res.get('bakes', [])
    for e in q:
        if (e['book'], e['page']) in done: continue
        if n >= budget: break
        if e['book'] not in ft_cache: ft_cache[e['book']] = load_fulltext(e['book'])
        text = ft_cache[e['book']].get(e['page'], '')
        fig_text = e.get('fig_ocr') or ''
        lines = seekh_lines(text) + seekh_lines(fig_text)
        entry = {'book': e['book'], 'page': e['page'], 'n_seekh_lines': len(lines),
                 'elements': {'written_lines': len(seekh_lines(text)),
                              'figure_ocr_lines': len(seekh_lines(fig_text)),
                              'structures': e.get('structures', []), 'raster_imgs': e.get('raster', 0)},
                 'lines': []}
        if not text.strip() and not fig_text.strip():
            entry['lines'].append({'line': None, 'class': 'BLANK/NA-TEXT'})
        else:
            for ln in lines:
                cls, name, over = classify_line(ln)
                item = {'line': ln[:220], 'class': cls}
                if cls == 'ENGINE-TESTABLE':
                    merged = {}
                    for s in stack: merged.update(s)
                    merged.update(over)
                    r = run_local(f"e317_{e['book'][:10]}_{e['page']}_{name}", merged)
                    if not r or r.get('net') is None:
                        item.update({'knob': name, 'verdict': 'ENGINE-FAIL (skipped, no bake)'})
                        entry['lines'].append(item)
                        continue
                    beat = r['net'] > baseline['net'] and r['dd'] >= baseline['dd']
                    item.update({'knob': name, 'net': r['net'], 'dd': r['dd'], 'win': r['win'],
                                 'stack_size': len(stack),
                                 'verdict': ('BAKED (new baseline)' if beat else 'NO-BAKE')})
                    if beat:
                        stack.append(over)
                        baseline = {'net': r['net'], 'dd': r['dd']}
                        bakes.append({'book': e['book'], 'page': e['page'], 'knob': name,
                                      'override': over, 'net': r['net'], 'dd': r['dd']})
                item['line'] = ln[:220]
                entry['lines'].append(item)
        res['processed'].append(entry)
        res['stack'] = stack; res['baseline'] = baseline; res['bakes'] = bakes
        atomic_dump(res)
        n += 1
    print(f"baseline now: {baseline} | bakes: {len(bakes)} | stack: {len(stack)}")
    return res, n

if __name__ == '__main__':
    res, n = main()
    print(f"processed this batch: {n}, total: {len(res['processed'])}")
