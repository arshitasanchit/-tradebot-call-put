"""Extract per-page fulltext for every library PDF missing a fulltext (exp313
read-only sweep part 1). Scan-detection: books with <30% non-empty pages or
<1000 total chars are flagged scans in the summary JSON. Parallel over books.
"""
import os
import sys
import json
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'exp313_extract_report.json')

HAVE = set()
for f in os.listdir(HERE):
    if f.endswith('_fulltext.txt'):
        HAVE.add(f[:-len('_fulltext.txt')] + '.pdf')

SKIP_DUP_MD5 = {}  # filled by caller if needed

def extract(name):
    src = os.path.join(HERE, name)
    stem = os.path.splitext(name)[0]
    dst = os.path.join(HERE, stem + '_fulltext.txt')
    if os.path.exists(dst):
        return (name, 'already', 0, 0, 0)
    try:
        import pypdf
        r = pypdf.PdfReader(src)
        n = len(r.pages)
        parts = []
        nonempty = 0
        chars = 0
        for i in range(n):
            try:
                t = r.pages[i].extract_text() or ''
            except Exception:
                t = ''
            t = t.strip()
            if t:
                nonempty += 1
                chars += len(t)
            parts.append(f"===PAGE {i+1}===\n{t}")
        with open(dst, 'w') as f:
            f.write("\n\n".join(parts) + "\n")
        return (name, 'ok', n, nonempty, chars)
    except Exception as ex:
        return (name, f'ERR {str(ex)[:80]}', 0, 0, 0)

if __name__ == '__main__':
    todo = [f for f in sorted(os.listdir(HERE))
            if f.endswith('.pdf') and f not in HAVE and f != 'tsam_unknown.pdf']
    print(f'{len(todo)} PDFs to extract')
    with Pool(4) as p:
        res = p.map(extract, todo)
    report = []
    for name, st, n, ne, ch in res:
        kind = 'SCAN?' if (st == 'ok' and (ne < max(1, 0.3 * n) or ch < 1000)) else 'text'
        report.append({'file': name, 'status': st, 'pages': n, 'nonempty': ne,
                       'chars': ch, 'kind': kind})
        print(name, st, n, ne, ch, kind)
    json.dump(report, open(OUT, 'w'), indent=1)
    print('report ->', OUT)
