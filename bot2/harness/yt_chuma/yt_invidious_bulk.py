#!/usr/bin/env python3
"""yt_invidious_bulk.py — 14-thread parallel transcript miner via Invidious (YT_JUGAD_PLAYBOOK route).
2026-12-19: chocolatemoo WORKS with browser UA (plain curl = 403 — ye hi bug tha).
Resume-safe: vault files + progress.jsonl skip. Backoff on 403/429. Retry pass = re-run same command.
"""
import os, sys, json, time, re, ssl, random, threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

REPO = '/workspace/github__arshitasanchit__-tradebot-call-put'
VAULT = os.path.join(REPO, 'harness', 'data', 'yt_transcripts')
UNION = os.path.join(REPO, 'bot2', 'harness', 'yt_chuma', 'videos_union.json')
PROG = os.path.join(REPO, 'bot2', 'harness', 'yt_chuma', 'inv_progress.jsonl')
HOSTS = ["yt.chocolatemoo53.com", "invidious.nerdvpn.de", "inv.nadeko.net", "invidious.tiekoetter.com"]
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
PRIOR = re.compile(r'option|expiry|nifty|bank ?nifty|straddle|strangle|premium|theta|f&o|open interest|chain|scalp|intraday|gap', re.I)

lock = threading.Lock()

def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout, context=CTX).read()

def fetch_transcript(vid):
    last = None
    for h in HOSTS:
        try:
            j = json.loads(get(f"https://{h}/api/v1/captions/{vid}"))
            caps = j.get('captions', [])
            if not caps:
                return None, 'nocaps', h
            en = [c for c in caps if str(c.get('languageCode', '')).startswith('en')] or \
                 [c for c in caps if str(c.get('languageCode', '')).startswith('hi')] or caps[:1]
            u = en[0]['url']
            if u.startswith('/'):
                u = f"https://{h}{u}"
            if 'fmt=' not in u:
                u += '&fmt=vtt'
            data = get(u, 30).decode('utf-8', 'ignore')
            lines, prev = [], None
            for ln in data.splitlines():
                if '-->' in ln or ln.strip() in ('', 'WEBVTT') or ln.startswith(('Kind:', 'Language:', 'NOTE')):
                    continue
                ln = re.sub(r'<[^>]+>', '', ln).strip()
                if ln and ln != prev:
                    lines.append(ln)
                prev = ln
            txt = ' '.join(lines)
            txt = txt.replace('&#39;', "'").replace('&amp;', '&').replace('&gt;&gt;', '>>').replace('&quot;', '"')
            if len(txt) < 40:
                return None, 'short', h
            return txt, 'ok', h
        except Exception as e:
            last = f"{h}:{str(e)[:80]}"
            time.sleep(0.5)
    return None, f'fail:{last}', None

def worker(r):
    vid = r['id']
    txt, status, host = fetch_transcript(vid)
    if txt:
        with open(os.path.join(VAULT, vid + '.txt'), 'w') as f:
            f.write(f"{r['title']} | {r['ch']}\n{txt}")
    with lock:
        with open(PROG, 'a') as f:
            f.write(json.dumps({'id': vid, 's': status, 'h': host}) + '\n')
    if status in ('fail:yt.chocolatemoo53.com:HTTP Error 403',) or '429' in (status or ''):
        time.sleep(random.uniform(5, 15))
    return vid, status

def main(max_n, threads):
    rows = json.load(open(UNION))
    vault = {f[:-4] for f in os.listdir(VAULT) if f.endswith('.txt')}
    prog_ids = set()
    if os.path.exists(PROG):
        for line in open(PROG):
            try:
                prog_ids.add(json.loads(line)['id'])
            except Exception:
                pass
    todo = []
    for r in rows:
        if r['id'] in vault or r['id'] in prog_ids:
            continue
        try:
            dur = int(r.get('dur') or 0)
        except Exception:
            dur = 0
        pri = (2 if PRIOR.search(r['title']) else 0) + (1 if dur >= 240 else 0)
        todo.append((-pri, r['id'], r))
    todo.sort(key=lambda x: x[0])
    todo = [r for _, _, r in todo[:max_n]]
    print(f'todo={len(todo)} vault={len(vault)} prog={len(prog_ids)} threads={threads}', flush=True)
    ok = nocaps = fail = 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=threads) as ex:
        futs = [ex.submit(worker, r) for r in todo]
        for i, fut in enumerate(as_completed(futs)):
            vid, status = fut.result()
            if status == 'ok':
                ok += 1
            elif status in ('nocaps', 'short'):
                nocaps += 1
            else:
                fail += 1
            n = i + 1
            if n % 50 == 0:
                rate = n / (time.time() - t0)
                print(f'progress {n}/{len(todo)} ok={ok} nocaps={nocaps} fail={fail} rate={rate:.1f}/s', flush=True)
    print(f'BATCH DONE ok={ok} nocaps={nocaps} fail={fail}', flush=True)

if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3000, int(sys.argv[2]) if len(sys.argv) > 2 else 14)
