#!/usr/bin/env python3
"""exp441d_yt_mine.py — mine the 22,844-transcript vault (exp441c) for options/expiry knowledge.
Same pipeline as exp441b: keyword score -> rule-sentence extraction -> concepts digest.
Resume-safe: if output JSONs exist, skip. Outputs (all committed to repo):
  bot2/harness/data/exp441d_index.json      (per-channel stats + top-500 scored transcripts)
  bot2/harness/data/exp441d_rules.json      (top rule-sentences from high scorers)
  bot2/harness/data/exp441d_digest.md       (human-readable digest)
"""
import os, re, json, collections

REPO = '/workspace/github__arshitasanchit__-tradebot-call-put'
VAULT = os.path.join(REPO, 'harness', 'data', 'yt_transcripts')
UNION = os.path.join(REPO, 'bot2', 'harness', 'yt_chuma', 'videos_union.json')
OUT_INDEX = os.path.join(REPO, 'bot2', 'harness', 'data', 'exp441d_index.json')
OUT_RULES = os.path.join(REPO, 'bot2', 'harness', 'data', 'exp441d_rules.json')
OUT_DIGEST = os.path.join(REPO, 'bot2', 'harness', 'data', 'exp441d_digest.md')

SCORE_TERMS = {
    'expiry': 3, 'expir': 3, 'theta': 2, 'decay': 2, 'straddle': 3, 'strangle': 3,
    'premium': 2, 'open interest': 3, 'oi': 1, 'option chain': 3, 'chain': 1,
    'nifty': 1, 'bank nifty': 2, 'banknifty': 2, 'sensex': 2, 'strike': 2,
    'atm': 2, 'itm': 2, 'otm': 3, 'intraday': 1, 'gap down': 3, 'gap-up': 2,
    'gap up': 2, 'hedg': 2, 'spread': 2, 'buyback': 2, 'gamma': 2, 'vega': 2,
    'iv crush': 4, 'implied volatility': 3, 'stoploss': 2, 'stop loss': 2,
    'time value': 3, 'weekly option': 4, 'lot size': 3, 'sl ': 1, 'entry': 1,
    'exit': 1, 'trailing': 2, 'delta': 2, 'pop': 1, 'win rate': 2,
}
RULE_PAT = re.compile(
    r'(?:entry|exit|stop ?loss|target|strike|otm|itm|atm|expiry|gap|open interest|oi|theta|decay|'
    r'trailing|hedge|lot|iv|premium|9:1[5-9]|9:2\d|3:0\d|3:1\d|1[0-5]\s*(?:min|minute)|per ?cent|%)',
    re.I)
SENT_SPLIT = re.compile(r'(?<=[.!?।])\s+|\n+')
MIN_WORDS = 60

def load_union():
    try:
        u = json.load(open(UNION))
        if isinstance(u, list):
            return {x['id']: x for x in u if isinstance(x, dict) and 'id' in x}
        return {k: v for k, v in u.items()}
    except Exception:
        return {}

def score_text(t):
    tl = t.lower()
    hits = {}
    for term, w in SCORE_TERMS.items():
        n = tl.count(term)
        if n:
            hits[term] = n
    score = sum(w * n for term, n in hits.items()) / max(len(t.split()) / 1000.0, 0.5)
    return round(score, 1), hits

def extract_rules(t, maxs=40):
    out = []
    for s in SENT_SPLIT.split(t):
        s = s.strip()
        if 40 < len(s) < 400 and RULE_PAT.search(s):
            wl = s.lower()
            if any(k in wl for k in ('option', 'expiry', 'premium', 'strike', 'straddle',
                                     'strangle', 'chain', 'otm', 'itm', 'nifty', 'bank',
                                     'theta', 'sensex', 'trade', 'market')):
                out.append(s)
        if len(out) >= maxs:
            break
    return out

def main():
    if os.path.exists(OUT_INDEX) and os.path.exists(OUT_RULES):
        print('already done'); return
    meta = load_union()
    files = sorted(f for f in os.listdir(VAULT) if f.endswith('.txt'))
    per_chan = collections.Counter()
    scored = []
    rule_rows = []
    total_words = 0
    for i, fn in enumerate(files):
        vid = fn[:-4]
        path = os.path.join(VAULT, fn)
        try:
            with open(path, encoding='utf-8', errors='ignore') as fh:
                t = fh.read()
        except OSError:
            continue
        w = len(t.split())
        total_words += w
        m = meta.get(vid, {})
        chan = m.get('ch') or m.get('channel') or m.get('channel_name') or m.get('uploader') or 'unknown'
        title = m.get('title') or ''
        per_chan[chan] += 1
        if w < MIN_WORDS:
            continue
        sc, hits = score_text(t)
        scored.append({'id': vid, 'chan': chan, 'title': title[:90], 'words': w,
                       'score': sc, 'top': sorted(hits.items(), key=lambda x: -x[1])[:5]})
        if sc >= 40 and len(rule_rows) < 3000:
            for s in extract_rules(t):
                rule_rows.append({'id': vid, 'chan': chan, 'title': title[:70], 'rule': s})
        if i % 2000 == 0:
            print(f'{i}/{len(files)}')
    scored.sort(key=lambda x: -x['score'])
    ch_stats = [{'chan': c, 'files': n} for c, n in per_chan.most_common()]
    json.dump({'total_files': len(files), 'total_words': total_words,
               'channels': ch_stats, 'top500': scored[:500]},
              open(OUT_INDEX, 'w'), ensure_ascii=False, indent=1)
    json.dump(rule_rows[:3000], open(OUT_RULES, 'w'), ensure_ascii=False, indent=1)
    with open(OUT_DIGEST, 'w') as fh:
        fh.write('# exp441d — YouTube vault mining digest (22,844 transcripts)\n\n')
        fh.write(f'- files: {len(files)} | total words: {total_words:,}\n')
        fh.write(f'- channels: {len(ch_stats)} | rule-sentences: {len(rule_rows)}\n\n')
        fh.write('## Top 25 highest options-density transcripts\n\n')
        fh.write('| # | channel | title | words | score |\n|---|---|---|---|---|\n')
        for i, r in enumerate(scored[:25], 1):
            fh.write(f"| {i} | {r['chan']} | {r['title']} | {r['words']:,} | {r['score']} |\n")
    print('DONE', len(files), len(rule_rows))

if __name__ == '__main__':
    main()
