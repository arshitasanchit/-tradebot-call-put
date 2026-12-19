import os, sys, json, time, datetime, re
REPO='/workspace/github__arshitasanchit__-tradebot-call-put'
VAULT=os.path.join(REPO,'harness','data','yt_transcripts')
WORK=os.path.join(REPO,'bot2','harness','yt_chuma')
ERR=os.path.join(WORK,'errorbox.jsonl')
DONEF=os.path.join(WORK,'fetch_done.json')
PRIOR=re.compile(r'option|expiry|nifty|bank ?nifty|straddle|strangle|premium|theta|f&o|open interest|chain|call|put|scalp|intraday|gap',re.I)
def log_err(kind,vid,detail):
    with open(ERR,'a') as f:
        f.write(json.dumps({'ts':datetime.datetime.now(datetime.UTC).isoformat(),'kind':kind,'vid':vid,'detail':str(detail)[:200]})+'\n')
def main(max_n,gap):
    from youtube_transcript_api import YouTubeTranscriptApi
    api=YouTubeTranscriptApi()
    vault={f[:-4] for f in os.listdir(VAULT) if f.endswith('.txt')}
    done=set()
    if os.path.exists(DONEF): done=set(json.load(open(DONEF)))
    cands=[]
    seen=set()
    for line in open(os.path.join(WORK,'videos_all.jsonl')):
        e=json.loads(line)
        vid=e['id']
        if vid in vault or vid in done or vid in seen: continue
        seen.add(vid)
        try: dur=int(e.get('dur') or 0)
        except: dur=0
        full = dur>=240
        pri=(2 if PRIOR.search(e['title']) else 0)+(1 if full else 0)
        cands.append((-pri, vid, e['ch'], e['title'], full))
    cands.sort()
    print('candidates',len(cands),'max',max_n,'gap',gap,flush=True)
    okc=failc=0
    for _,vid,ch,title,full in cands[:max_n]:
        try:
            tr=api.fetch(vid)
            txt=' '.join(s.text for s in tr.snippets)
            with open(os.path.join(VAULT,vid+'.txt'),'w') as f:
                f.write(f'{title} | {ch}\n'+txt)
            okc+=1; done.add(vid)
            json.dump(sorted(done),open(DONEF,'w'))
            print(f'OK {vid} {len(txt)}ch full={full} {ch}: {title[:50]}',flush=True)
        except Exception as e:
            m=str(e)
            kind='TranscriptsDisabled' if 'disabled' in m.lower() else ('NotFound' if 'could not be found' in m.lower() or '404' in m else ('Block' if 'blocked' in m.lower() or 'confirm' in m.lower() or 'too many requests' in m.lower() else 'Other'))
            log_err(kind,vid,m[:150]); failc+=1; done.add(vid)
            json.dump(sorted(done),open(DONEF,'w'))
            print(f'FAIL {vid} {kind} {ch}: {title[:40]}',flush=True)
            if kind=='Block':
                print('BLOCKED — cooldown 1800s',flush=True); time.sleep(1800)
        time.sleep(gap)
    print(f'FETCH BATCH DONE ok={okc} fail={failc}',flush=True)
if __name__=='__main__':
    main(int(sys.argv[1]), float(sys.argv[2]))
