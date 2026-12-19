"""yt_bulk_user.py — USER-SIDE bulk transcript miner (residential/Colab IP pe chalega, bulk OK).

Kaise (2 tareeke):
1. Google Colab (free, recommended): Runtime > Change runtime > CPU. Upload ye file +
   videos_union.json, phir:  !python yt_bulk_user.py --json videos_union.json --out transcripts
2. Apne PC pe: python3 yt_bulk_user.py --json videos_union.json --out transcripts

Output: transcripts/<videoId>.txt (vault format: pehli line "title | channel", baaki transcript)
        + bulk_fails.json (jo captions nahi dete — ~10-12% expected)
Wapas kaise: transcripts folder ko zip karke is chat me upload kar do — main vault me ingest karunga.
"""
import os, sys, json, time, re, zipfile, random
from concurrent.futures import ThreadPoolExecutor, as_completed

ARGS = sys.argv[1:]
def arg(flag, default=None):
    return ARGS[ARGS.index(flag)+1] if flag in ARGS else default
JSON_IN = arg('--json', 'videos_union.json')
OUT = arg('--out', 'transcripts')
THREADS = int(arg('--threads', '8'))
MAX = int(arg('--max', '1000000'))

os.makedirs(OUT, exist_ok=True)
rows = json.load(open(JSON_IN))
have = {f[:-4] for f in os.listdir(OUT) if f.endswith('.txt')}
todo = [r for r in rows if r['id'] not in have][:MAX]
print(f'total={len(rows)} have={len(have)} todo={len(todo)}', flush=True)

from youtube_transcript_api import YouTubeTranscriptApi
import youtube_transcript_api as _yta

_state = {'blocked_until': 0}
_lock_typed = False

def fetch_one(api, r):
    while True:
        wait = _state['blocked_until'] - time.time()
        if wait > 0:
            time.sleep(min(wait, 30))
            continue
        try:
            tr = api.fetch(r['id'])
            txt = ' '.join(s.text for s in tr.snippets)
            with open(os.path.join(OUT, r['id'] + '.txt'), 'w') as f:
                f.write(f"{r['title']} | {r['ch']}\n{txt}")
            return True
        except Exception as e:
            m = str(e).lower()
            if 'blocked' in m or 'confirm' in m or 'too many requests' in m:
                _state['blocked_until'] = time.time() + 120
                time.sleep(120)
                continue
            return False

ok = fail = 0
fails = []
api = YouTubeTranscriptApi()
with ThreadPoolExecutor(max_workers=THREADS) as ex:
    futs = {ex.submit(fetch_one, api, r): r for r in todo}
    for i, fut in enumerate(as_completed(futs)):
        r = futs[fut]
        if fut.result():
            ok += 1
        else:
            fail += 1
            fails.append(r)
        if (ok + fail) % 100 == 0:
            print(f'progress {ok+fail}/{len(todo)} ok={ok} fail={fail}', flush=True)

json.dump(fails, open('bulk_fails.json', 'w'), ensure_ascii=False)
print(f'DONE ok={ok} fail={fail} (fails saved to bulk_fails.json)', flush=True)
print('RETRY PASS: phir se same command chalao — sirf fails retry honge (playbook: 2nd pass ~50% recover)', flush=True)
