#!/usr/bin/env python3
"""exp441e_deep_study.py — student-mode full read of all 23,343 transcripts.
Every file read 100%, every sentence scanned, tagged by topic, scored by
signal-density (topic + numbers + times + conditions + buy/sell commands).
Outputs:
  bot2/harness/data/exp441e_video_stats.jsonl  (per-video tag profile, all files)
  /tmp/exp441e_items.jsonl                     (all knowledge sentences, scratch)
  bot2/harness/data/exp441e_topics/<topic>.md  (top 2,500 sentences per topic)
Resume-safe: stats JSONL ids are skipped on re-run.
"""
import os, re, json, heapq, collections

REPO = '/workspace/github__arshitasanchit__-tradebot-call-put'
VAULT = os.path.join(REPO, 'harness', 'data', 'yt_transcripts')
UNION = os.path.join(REPO, 'bot2', 'harness', 'yt_chuma', 'videos_union.json')
STATS = os.path.join(REPO, 'bot2', 'harness', 'data', 'exp441e_video_stats.jsonl')
ITEMS = '/tmp/exp441e_items.jsonl'
TDIR = os.path.join(REPO, 'bot2', 'harness', 'data', 'exp441e_topics')

TAGS = {
    'expiry': r'expir|weekly option|monthly option',
    'theta_decay': r'\btheta\b|decay|time value|premium khayega|premium girta',
    'straddle': r'straddle|strangle',
    'oi_chain': r'open interest|\boi\b|option chain|call writing|put writing|build ?up|short buildup',
    'gap': r'gap ?down|gap ?up|gap open',
    'strike': r'\batm\b|\botm\b|\bitm\b|strike (price|selection|select)|strike chun|kaunsa strike',
    'risk': r'stop ?loss|\bsl\b|risk management|hedge|hedging|drawdown|max loss',
    'timing': r'9:1[5-9]|9:2\d|9:3\d|3:0\d|3:1\d|3:2\d|3:30|morning session|last hour|first (15|30) min',
    'spread': r'spread|ratio spread|iron (condor|fly)|butterfly|condor|vertical|calendar',
    'event': r'\biv\b crush|implied volatility|event|budget|results|RBI|fed|election',
    'psycho': r'psychology|patience|discipline|revenge|fear|greed|overtrade',
    'momentum': r'momentum|breakout|scalp|vwap|candle|price action|support|resistance',
}
TAG_RE = {t: re.compile(p, re.I) for t, p in TAGS.items()}
NUM_RE = re.compile(r'\d')
TIME_RE = re.compile(r'\b\d{1,2}[:.]\d{2}\b|\b(?:9|10|11|12|1|2|3)\s*(?:am|pm|baje)\b', re.I)
COND_RE = re.compile(r'\bif\b|\bwhen\b|\bjab\b|\bagar\b|\buntil\b|\bbefore\b|\bafter\b|\bthen\b', re.I)
IMP_RE = re.compile(r'\bbuy\b|\bsell\b|\benter\b|\bexit\b|\bavoid\b|\bnever\b|\balways\b|\bshort\b|\blong\b|\bkabhi\b|\bhamesha\b', re.I)
SENT_SPLIT = re.compile(r'(?<=[.!?।])\s+|\n+')

def load_meta():
    try:
        u = json.load(open(UNION))
        return {x['id']: x for x in u if isinstance(x, dict) and 'id' in x}
    except Exception:
        return {}

def main():
    meta = load_meta()
    done = set()
    if os.path.exists(STATS):
        with open(STATS) as fh:
            for line in fh:
                try:
                    done.add(json.loads(line)['id'])
                except Exception:
                    pass
    files = sorted(f for f in os.listdir(VAULT) if f.endswith('.txt'))
    todo = [f for f in files if f[:-4] not in done]
    print(f'total={len(files)} done={len(done)} todo={len(todo)}', flush=True)

    top = {t: [] for t in TAGS}
    stats_fh = open(STATS, 'a')
    items_fh = open(ITEMS, 'a')

    for i, fn in enumerate(todo):
        vid = fn[:-4]
        path = os.path.join(VAULT, fn)
        try:
            with open(path, encoding='utf-8', errors='ignore') as fh:
                text = fh.read()
        except OSError:
            continue
        m = meta.get(vid, {})
        chan = m.get('ch', 'unknown')
        words = len(text.split())
        tagcount = collections.Counter()
        best = collections.defaultdict(list)
        for s in SENT_SPLIT.split(text):
            s = s.strip()
            if not (30 < len(s) < 400):
                continue
            tags = [t for t, rx in TAG_RE.items() if rx.search(s)]
            if not tags:
                continue
            for t in tags:
                tagcount[t] += 1
            score = 3 * len(tags)
            if IMP_RE.search(s): score += 2
            if COND_RE.search(s): score += 2
            if TIME_RE.search(s): score += 2
            if NUM_RE.search(s): score += 1
            entry = (score, s, vid, chan)
            for t in tags:
                h = top[t]
                if len(h) < 2500:
                    heapq.heappush(h, (score, entry))
                elif score > h[0][0]:
                    heapq.heapreplace(h, (score, entry))
                if len(best[t]) < 15:
                    best[t].append((score, s))
        rec = {'id': vid, 'ch': chan, 'w': words,
               'tags': {t: n for t, n in tagcount.most_common()}}
        stats_fh.write(json.dumps(rec, ensure_ascii=False) + '\n')
        seen = set()
        for t, lst in best.items():
            for sc, s in sorted(lst, key=lambda x: -x[0])[:8]:
                if s[:80] in seen:
                    continue
                seen.add(s[:80])
                items_fh.write(json.dumps({'t': t, 'sc': sc, 'id': vid,
                                           'ch': chan, 's': s}, ensure_ascii=False) + '\n')
        if i % 2000 == 0:
            print(f'{i}/{len(todo)}', flush=True)
    stats_fh.close()
    items_fh.close()

    os.makedirs(TDIR, exist_ok=True)
    total_items = 0
    for t, h in top.items():
        rows = [e for _, e in sorted(h, key=lambda x: -x[0])]
        with open(os.path.join(TDIR, f'{t}.md'), 'w') as fh:
            fh.write(f'# exp441e topic study: {t} — top {len(rows)} knowledge sentences\n\n')
            for sc, s, vid, chan in rows:
                fh.write(f'- [{sc}] ({chan}|{vid}) {s}\n')
        total_items += len(rows)
        print(t, len(rows), flush=True)
    print(f'AGG_DONE total_top_items={total_items}', flush=True)

if __name__ == '__main__':
    main()
