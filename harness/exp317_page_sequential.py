"""exp317 — PAGE-BY-PAGE SEQUENTIAL BAKE (user order: har page author-standalone,
ek-ek cheez single-variable test, improve -> bake, ek ke baad ek).

Queue: 96 books x bake-able pages (book order, page order). Har page:
  1. fulltext se page ka text -> seekh sentences (tag-keyword lines, max 3)
  2. classify: ENGINE-TESTABLE (single override knob) / DOCTRINE / NO-ENGINE-ABLE
  3. ENGINE-TESTABLE -> single-variable screen (official 60d, run_local)
     beat base (net AND dd) -> 10y candidate queue; else NO-BAKE (cause)
Resume-safe: /tmp/exp317_queue.json + /tmp/exp317_results.json
"""
import os, sys, re, json, glob

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE_F = '/tmp/exp317_queue.json'
RES_F = '/tmp/exp317_results.json'

KEY = {
 'loss_kam': re.compile(r"\b(avoid|never|do not|don't|risk|wrong|mistake|trap|danger|warning|caution|fail|loss|losing|beware|pitfall)\b", re.I),
 'protect': re.compile(r"\b(protect|hedge|limit|cap|guard|stop|safety|worst[- ]case|drawdown)\b", re.I),
 'direction': re.compile(r"\b(focus|watch|monitor|prefer|should|better|best|key|important|note|signal|trend|regime)\b", re.I),
 'seekh_formula': re.compile(r"(=|formula|equation|model|sigma|delta|gamma|vega|theta|vol)", re.I),
}
# keyword -> single-variable override knob (engine-testable seekh families)
KNOB_MAP = [
 (re.compile(r"\bvix\b.*\b(percentile|regime|high|spike)\b|\bpercentile\b.*\bvix\b", re.I), 'vix_percentile_gate', {'al_mid_pctl': 75.0, 'al_mid_mult': 1.25}),
 (re.compile(r"\bsize\b.*\b(volatility|vix|vol)\b|\bvol.*\bsizing\b", re.I), 'vol_target_sizing', {'vts_ref': 16.0, 'vts_k': 0.25, 'vts_cap': 1.5}),
 (re.compile(r"\b(after|post)\b.*\bloss(es)?\b|\blost\b", re.I), 'after_loss_mult', {'risk': {'after_loss_mult': 1.25}}),
 (re.compile(r"\bstop\b.*\bloss\b|\bstop[- ]loss\b", re.I), 'stop_loss_pct', {'fx': {'stop_loss_pct': 24.0}}),
 (re.compile(r"\btrend\b.*\bfilter\b|\badx\b", re.I), 'adx_trend_filter', {'risk': {'adx_lo_th': 22.0}}),
 (re.compile(r"\b(profit|target)\b.*\b(take|target)\b|\btake[- ]profit\b", re.I), 'tp_pct', {'fx': {'tp_pct': 8.0}}),
]

def load_page_text(book_stem, page):
    ftf = None
    for c in [f'{REPO}/books/{book_stem}_fulltext.txt'] + glob.glob(f'{REPO}/books/{book_stem}*_fulltext.txt'):
        if os.path.exists(c): ftf = c; break
    if not ftf: return ''
    marker = '--- PAGE ' if 'trading_in_the_zone' in book_stem else '===PAGE '
    part = '---' if marker == '--- PAGE ' else '==='
    txt = open(ftf, encoding='utf-8', errors='ignore').read()
    for b in txt.split(marker)[1:]:
        n, _, t = b.partition(part)
        try:
            if int(n.strip()) == page: return t
        except ValueError: pass
    return ''

CAPTION = re.compile(r"^(figure|table|exhibit|chapter|stylized|source|note:|\d+\.\d+\s)", re.I)
MODAL = re.compile(r"\b(should|never|always|avoid|must|use|using|better|prefer|do not|don't|when|if|because|increases|decreases|underestimates|overestimates|biased)\b", re.I)

def seekh_sentences(text, tags, maxs=3):
    out = []
    for ln in text.split('\n'):
        ln = ln.strip()
        if len(ln) < 40 or len(ln) > 400: continue
        if CAPTION.match(ln): continue
        if not MODAL.search(ln): continue  # seekh = prescriptive/descriptive prose, captions nahi
        hits = [c for c, rx in KEY.items() if rx.search(ln)]
        if hits and any(h in tags for h in hits):
            out.append(ln)
        if len(out) >= maxs: break
    return out

def classify(sents):
    for s in sents:
        for rx, name, over in KNOB_MAP:
            if rx.search(s): return ('ENGINE-TESTABLE', name, over, s)
    if sents: return ('DOCTRINE', None, None, sents[0])
    return ('NO-ENGINE-ABLE', None, None, '')

def build_queue():
    q = []
    for f in sorted(glob.glob(f'{REPO}/books/exp315_element_registry_*.json')):
        stem = os.path.basename(f).replace('exp315_element_registry_', '').replace('.json', '')
        if stem.startswith('book2f_'): continue  # dups: skip in unique-book queue
        r = json.load(open(f))
        for p in r['pages']:
            tags = [x for x in (p.get('torch_tags') or []) if x in KEY]
            if not tags: continue
            q.append({'book': stem, 'page': p['p'], 'tags': tags})
    return q

def main():
    q = json.load(open(QUEUE_F)) if os.path.exists(QUEUE_F) else build_queue()
    json.dump(q, open(QUEUE_F, 'w'))
    res = json.load(open(RES_F)) if os.path.exists(RES_F) else {'processed': [], 'counter': Counter0()}
    done = {(x['book'], x['page']) for x in res['processed']}
    sys.path.insert(0, os.path.join(REPO, 'harness'))
    from exp189_batch import run_local
    BASE = {'trades': 101, 'net': 6203.68, 'dd': -217.42}
    budget = int(os.environ.get('EXP317_BUDGET', '10'))
    n = 0
    for e in q:
        if (e['book'], e['page']) in done: continue
        if n >= budget: break
        text = load_page_text(e['book'], e['page'])
        sents = seekh_sentences(text, e['tags'])
        cls, name, over, evid = classify(sents)
        out = {'book': e['book'], 'page': e['page'], 'tags': e['tags'],
               'class': cls, 'seekh': evid[:300]}
        if cls == 'ENGINE-TESTABLE':
            r = run_local(f"e317_{e['book'][:12]}_p{e['page']}", over)
            beat = r['net'] > BASE['net'] and r['dd'] >= BASE['dd']
            out.update({'knob': name, 'override': over, 'net': r['net'], 'dd': r['dd'],
                        'win': r['win'], 'verdict': 'CANDIDATE->10y' if beat else 'NO-BAKE (no beat)'})
        elif cls == 'DOCTRINE':
            out['verdict'] = 'DOCTRINE-RECORDED (no single-variable engine form)'
        else:
            out['verdict'] = 'NO-ENGINE-ABLE (page prose, no mappable rule)'
        res['processed'].append(out)
        json.dump(res, open(RES_F, 'w'), indent=1)
        n += 1
        print(f"[{e['book'][:24]} p{e['page']}] {cls}" + (f" {name} net {out.get('net')}" if 'net' in out else ''), flush=True)
    return res

def Counter0(): return 0

if __name__ == '__main__':
    r = main()
    p = r['processed']
    print(f"TOTAL processed: {len(p)}")
