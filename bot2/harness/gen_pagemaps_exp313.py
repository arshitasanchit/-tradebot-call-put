import json
import re
import sys
import os

CONFIG_DIR = 'harness/exp313_configs'

TORCH_PROTECT = re.compile(
    r'fail|false|danger|caution|warning|trap|overfit|over-fit|risk|loss|wrong|'
    r'mislead|bias|artifact|unreliab|pitfall|avoid|never|does not|don\'t|'
    r'lag|noise|random|unrealistic|optimistic|distort|inflat|whipsaw|delusion|'
    r'devastating|toxic|grievous|deception|deceptive|error|bug|slippage|'
    r'survivorship|look-ahead|borrow|delist|asynchron|hard-to', re.I)
TORCH_LOSSKAM = re.compile(
    r'fewer trad|less trad|reduce|smaller|cut |lower|improve|better perform|'
    r'protect|stop|exit|sizing|save|shrink|minimi[sz]|drawdown|capital|leverage|kelly|buffer', re.I)
TORCH_DIRECTION = re.compile(
    r'trend|signal|entry|exit|buy|sell|long|short|direction|forecast|'
    r'predict|method|system|strategy|optimi[sz]|walk-forward|robust|test|'
    r'measure|profile|window|parameter|search|objective|mean rever|cointegr|'
    r'momentum|stationar|hedge|carry|portfolio|diversif', re.I)


def classify_torch(text):
    if TORCH_LOSSKAM.search(text):
        return 'loss-kam'
    if TORCH_PROTECT.search(text):
        return 'protect'
    if TORCH_DIRECTION.search(text):
        return 'direction'
    return 'none'


def distill(kya):
    t = kya.strip()
    parts = re.split(r'\s*;\s*', t)
    first = parts[0].strip()
    if len(first) < 25 and len(parts) > 1:
        first = (first + ' - ' + parts[1].strip()).strip()
    if len(first) > 150:
        first = first[:147].rstrip() + '...'
    return first


def role_of(key):
    k = key.lower()
    if k == 'glossary':
        return 'glossary'
    if k == 'index':
        return 'index'
    if k in ('ack', 'publishing', 'about', 'ack2'):
        return 'meta'
    if k.startswith('front') or k.startswith('part') or 'open' in k or k in ('toc',):
        return 'front'
    if k in ('appendix', 'appendices', 'appendix2', 'notes', 'footnotes'):
        return 'appendix'
    return 'content'


def build(cfg):
    stem = cfg['stem']
    raw = open(f'books/{stem}_fulltext.txt', encoding='utf-8', errors='replace').read()
    D = {}
    for chunk in raw.split('===PAGE ')[1:]:
        h, _, body = chunk.partition('===')
        try:
            D[int(h)] = body
        except ValueError:
            pass

    def head(p, n=110):
        return ' '.join(D.get(p, '').split())[:n]

    def blank(p):
        return len(' '.join(D.get(p, '').split())) < 5

    CHAPTERS = {k: tuple(v) for k, v in cfg['chapters'].items()}
    pages_total = cfg['pages_total']
    covered = [p for rng in CHAPTERS.values() for p in range(rng[0], rng[1] + 1)]
    assert len(covered) == pages_total and sorted(covered) == list(range(1, pages_total + 1)), \
        f"{cfg['artifact']}: chapter map must tile 1..{pages_total} exactly"

    def chapter_of(p):
        for name, (a, b) in CHAPTERS.items():
            if a <= p <= b:
                return name
        return '?'

    CUR = {int(k): tuple(v) for k, v in cfg.get('cur', {}).items()}
    for k, v in CUR.items():
        assert len(v) == 3 and all(isinstance(x, str) for x in v), f'{cfg["artifact"]}: CUR[{k}] not 3 strings'

    entries = []
    for p in range(1, pages_total + 1):
        ch = chapter_of(p)
        role = role_of(ch)
        if blank(p):
            entries.append({'page': p, 'kya': 'Blank page.', 'seekh': 'No content.',
                            'bake_status': 'DATA-NA', 'torch': 'none'})
            continue
        if role == 'glossary':
            entries.append({'page': p, 'kya': 'Glossary of terms.', 'seekh': 'Definitions only.',
                            'bake_status': 'DATA-NA', 'torch': 'none'})
            continue
        if role == 'index':
            entries.append({'page': p, 'kya': 'Back-of-book index.', 'seekh': 'Navigation only.',
                            'bake_status': 'NO-BAKE', 'torch': 'none'})
            continue
        if role == 'meta':
            entries.append({'page': p, 'kya': 'Acknowledgements / about / publishing.', 'seekh': 'Context only.',
                            'bake_status': 'DATA-NA', 'torch': 'none'})
            continue
        if role == 'appendix' and p not in CUR:
            entries.append({'page': p, 'kya': 'Appendix tables: ' + head(p, 100), 'seekh': 'Reference tables only.',
                            'bake_status': 'NO-BAKE', 'torch': 'none'})
            continue
        if p in CUR:
            kya, seekh, torch = CUR[p]
            if not seekh:
                seekh = distill(kya)
            if torch not in ('loss-kam', 'protect', 'direction', 'none'):
                torch = 'direction'
        elif role == 'front':
            h = head(p)
            kya = 'Front matter/divider: ' + h[:100]
            seekh = 'Context only.'
            torch = 'none'
        else:
            h = head(p)
            kya = h
            seekh = distill(h)
            torch = classify_torch(h)
        entries.append({'page': p, 'kya': kya, 'seekh': seekh, 'bake_status': 'NO-BAKE', 'torch': torch})

    pm = {
        'artifact': cfg['artifact'],
        'book': cfg['book'],
        'created': cfg['created'],
        'exp': 'exp313 (read-only sweep; cells/gauntlet/ILAAJ deferred to baking round)',
        'pages_total': pages_total,
        'chapter_map': {k: f'p{v[0]}-{v[1]}' for k, v in CHAPTERS.items()},
        'entries': entries,
        'note': cfg.get('note', ''),
    }
    counts, tc = {}, {}
    for e in entries:
        counts[e['bake_status']] = counts.get(e['bake_status'], 0) + 1
        tc[e['torch']] = tc.get(e['torch'], 0) + 1
    pm['counters'] = {'bake_status': counts, 'torch': tc}
    pm['zero_miss_check'] = {
        'total': len(entries),
        'contiguous': [e['page'] for e in entries] == list(range(1, pages_total + 1)),
        'all_have_seekh': all(e.get('seekh') for e in entries),
        'all_have_torch': all(e.get('torch') in ('loss-kam', 'protect', 'direction', 'none') for e in entries),
    }
    outdir = cfg['outdir']
    os.makedirs(outdir, exist_ok=True)
    out = f'{outdir}/{cfg["artifact"]}.json'
    json.dump(pm, open(out, 'w'), indent=1, ensure_ascii=False)
    print(f"{cfg['artifact']}: {len(entries)} entries | contiguous={pm['zero_miss_check']['contiguous']} | torch={tc}")


def main():
    only = sys.argv[1:] if len(sys.argv) > 1 else None
    for fn in sorted(os.listdir(CONFIG_DIR)):
        if not fn.endswith('.json') or (only and not any(o in fn for o in only)):
            continue
        cfg = json.load(open(f'{CONFIG_DIR}/{fn}'))
        build(cfg)


if __name__ == '__main__':
    main()
