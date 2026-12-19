import json
import re

TORCH_PROTECT = re.compile(
    r'fail|false|danger|caution|warning|trap|overfit|over-fit|risk|loss|wrong|'
    r'mislead|bias|artifact|unreliab|deceiv|pitfall|avoid|never|does not|don\'t|'
    r'lag|noise|random|unrealistic|optimistic|distort|inflat|whipsaw', re.I)
TORCH_LOSSKAM = re.compile(
    r'fewer trad|less trad|reduce|smaller|cut |lower|improve|better perform|'
    r'protect|stop|exit|sizing|save|shrink|minimi[sz]', re.I)
TORCH_DIRECTION = re.compile(
    r'trend|signal|entry|exit rule|buy|sell|long|short|direction|forecast|'
    r'predict|method|system|indicator|momentum|cycle|pattern|slope|rank|'
    r'normalize|measure|filter|confirm', re.I)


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
    t = re.sub(r'^CH\d+\s+[^:]*?(opener|open)\s*:\s*', '', t, flags=re.I)
    t = re.sub(r'^CH\d+\s+[^:]*?:\s*', '', t, flags=re.I)
    parts = re.split(r'\s*;\s*', t)
    first = parts[0].strip()
    if len(first) < 25 and len(parts) > 1:
        first = (first + ' - ' + parts[1].strip()).strip()
    if len(first) > 160:
        first = first[:157].rstrip() + '...'
    return first


total_added_seekh = 0
total_added_torch = 0
report = {}

for b in ['b3', 'b4', 'b7', 'b8']:
    path = f'harness/data/book5_kaufman/pagemap_{b}.json'
    d = json.load(open(path))
    entries = d if isinstance(d, list) else d['entries']
    added_seekh = 0
    added_torch = 0
    for e in entries:
        if not e.get('seekh'):
            e['seekh'] = distill(e['kya'])
            added_seekh += 1
        if not e.get('torch'):
            e['torch'] = classify_torch(e['kya'] + ' ' + e.get('seekh', ''))
            added_torch += 1
    zmc = {
        'total': len(entries),
        'all_have_seekh': all(e.get('seekh') for e in entries),
        'all_have_torch': all(e.get('torch') in ('loss-kam', 'protect', 'direction', 'none') for e in entries),
        'seekh_backfill': f'{added_seekh} added',
        'torch_backfill': f'{added_torch} added',
    }
    if isinstance(d, list):
        pass
    else:
        old = d.get('zero_miss_check')
        if isinstance(old, dict):
            old.update(zmc)
        else:
            d['zero_miss_check'] = zmc
        d['seekh_torch_backfill_note'] = ('seekh distilled from existing kya (old 1561-page PDF pagination; '
                                          'content-based, not re-mapped) + UNIVERSAL MANTRA TORCH tags retro-applied')
    json.dump(d, open(path, 'w'), indent=1, ensure_ascii=False)
    torch_counts = {}
    for e in entries:
        torch_counts[e['torch']] = torch_counts.get(e['torch'], 0) + 1
    report[b] = {'entries': len(entries), 'seekh_added': added_seekh,
                 'torch_added': added_torch, 'torch_counts': torch_counts}
    total_added_seekh += added_seekh
    total_added_torch += added_torch

print(json.dumps(report, indent=1))
print('TOTAL seekh added:', total_added_seekh, '| torch added:', total_added_torch)
