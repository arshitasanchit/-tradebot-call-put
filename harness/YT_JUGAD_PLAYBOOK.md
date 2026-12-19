# YT-JUGAD PLAYBOOK — "YouTube ka Chuma" (A-to-Z, har micro-step)

> Purpose: 124-channel YouTube sweep — video list + transcript corpus nikalna, bina login,
> bina API key, bina browser. New session me zero se reproduce karne ka full runbook.
> Scripts: `harness/yt_handles_docx.py`, `harness/yt_innertube_list.py`, `harness/yt_transcript_delta.py`

## STEP 0 — Environment Check (naye session me pehla kaam)
- `python3 harness/bootstrap.py` — repo data /tmp me restore
- Check /tmp khali-haziri: `mkdir -p /tmp/yt_sweep/transcripts`
- Kon sa route zinda hai, 30-sec test (Step 5 ka chhota version pehle chalao):
  - Direct YouTube HTML + innertube = PRIMARY (fastest, IP-block rare)
  - Invidious `yt.chocolatemoo53.com` = FALLBACK (captions ke liye abhi bhi zaroori)
  - `invidious.nerdvpn.de`, `inv.nadeko.net`, `yewtu.be`, `invidious.tiekoetter.com` = usually 403 from sandbox IP
  - Direct YouTube **timedtext/player captions** = LOGIN-GATED (mat try, time waste)

## STEP 1 — handles.json (channel list nikalna)
- Input: user ka `.docx` (upload:// resource → pehle `materialize_resource`, phir sandbox path)
- Command: `python3 harness/yt_handles_docx.py <docx-path> /tmp/yt_sweep/handles.json`
- Micro-steps:
  1. `zipfile.ZipFile(docx)` kholo
  2. `word/document.xml` read karo (utf8, errors=ignore)
  3. Regex: `https://(?:www\.)?youtube\.com/@[A-Za-z0-9_.\-]+`
  4. `dict.fromkeys` se dedupe (order preserved)
  5. JSON save — **CHECKPOINT 1**
- Expected: 123 handles (1 duplicate tha docx me)

## STEP 2 — resolve (handle → UCID)
- Har `@handle` ke liye UCID chahiye. 2 routes, pehla try karo:
  - **ROUTE A (best):** channel page HTML fetch:
    `GET https://www.youtube.com/@<handle>` (UA: Mozilla/5.0 Windows)
    Regex: `"channelId":"(UC[\w-]{22})"` ya `"externalId":"(UC[\w-]{22})"`
  - **ROUTE B (fallback):** Invidious `GET https://yt.chocolatemoo53.com/api/v1/resolveurl?url=<handle-url>` → `{"ucid": ...}`
- Micro-steps:
  1. Har handle pe try A, fail → B, fail → `null` record karo
  2. Result `/tmp/yt_sweep/resolved.json` me **har ek ke baad** save (CHECKPOINT 2, resume-safe)
  3. 404 = channel YouTube pe deleted/renamed — aage possible nahi (2 aise mile: gettogetherfinance, SwingTraderAtul)
- Gotcha: Invidious resolveurl heavy load pe hang → timeout 20s + 2 retries + 0.3s sleep

## STEP 3 — Full video listing (innertube browse) — THE BIG JUGAD
- KEY FACT: `POST https://www.youtube.com/youtubei/v1/browse?prettyPrint=false`
  bina API key chalega. Public key optional (`?key=AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8`).
- Payload:
```json
{"context":{"client":{"clientName":"WEB","clientVersion":"2.20240701.00.00","hl":"en"}},
 "browseId":"<UCID>","params":"<TAB_PARAMS>"}
```
- TAB_PARAMS (URL-encoded params):
  - videos: `EgZ2aWRlb3PyBgQKAjoA`
  - shorts: `EgZzaG9ydHPyBgUKA5oB`
  - streams (live): `EgdzdHJlYW1z8gYECgJ6AA%3D%3D`
- Continuation: response JSON me regex `"continuationCommand":{"token":"([\w=-]+)"}` →
  agle request me `{"continuation": token}` (params hata do), tab tak jab token na mile
  ya naye items na aayein.
- Parse (NAAYA YouTube UI shape — micro-step mat miss):
  - Naya shape: `lockupViewModel` → `contentId` (videoId),
    title: `metadata.lockupMetadataViewModel.title.content`,
    length: `contentImage.thumbnailViewModel.overlays[].thumbnailBadgeViewModel.text` ("12:20" format)
  - Purana shape: `videoRenderer`/`gridVideoRenderer` → videoId/title.runs/lengthText
  - Dono handle karo — channels mixed shapes bhejte hain
- Micro-steps:
  1. 3 tabs per channel (videos + shorts + streams) full pagination
  2. videoId se dedupe (`dict` union)
  3. Har channel ke baad `chanvideos_innertube.json` save (CHECKPOINT 3)
  4. 3 workers parallel (zyada = throttle); per page ~0.3s sleep
  5. Command: `nohup python3 -u harness/yt_innertube_list.py > /tmp/yt_innertube.log 2>&1 &`
- Expected: ~116 channels ≈ 90 seconds total (!!). Invidious se YAHIN mat lena — deep pages pe ghante lagte hain.
- Gotchas:
  - `df["date"].values` tz-aware → UTC numpy me badal jaata hai; groupby keys tz-aware —
    index dict dtype-mismatch de deta tha (0 trades bug). Groupby ke `g.index.values` hi use karo
  - Response me `videosCountText` hota hai (declared count) — AUDIT ke liye save kar lo

## STEP 4 — UNION (merge sab sources)
- 3 sources merge: purana partial + full-pagination + innertube, videoId-keyed dict union
- Output: `/tmp/yt_sweep/chanvideos_UNION.json`
- Micro-step: har source ke items `{"videoId","title","len"}` normalize karo pehle

## STEP 5 — AUDIT (kuch chhuta to nahi — YE STEP KABHI SKIP MAT KARNA)
- Har channel ka YouTube-declared count vs humara count:
  1. Plain browse (no params) → response me regex `"videosCountText":{..."content":"N videos"`
  2. Rule: `ours < declared*0.9` → SHORTFALL → us channel ko dobara list karo
- Resolve-fails ko HTML route (Step 2 Route A) se dobara try karo — 7 me se 5 recover hue the
- Expected: ZERO shortfall

## STEP 6 — Transcripts (captions nikalna)
- PRIMARY route: Invidious captions (YouTube direct captions login-gated hain, mat try):
  1. `GET https://yt.chocolatemoo53.com/api/v1/captions/<VIDEO_ID>` → `captions[]`
  2. Track choose: `languageCode.startswith("en")` pehla, warna `captions[0]`
  3. Caption URL: `/` se shuru ho to host prefix lagao, `&fmt=vtt` append
  4. GET with UA → vtt text
- VTT parse micro-steps:
  1. Skip lines with `-->`, `WEBVTT`, `Kind:`, `Language:`, blank
  2. Strip tags: `re.sub(r"<[^>]+>", "", ln)`
  3. Consecutive duplicate lines drop (auto-captions 3x roll karti hain)
  4. Acceptance: `len(lines) > 5` (chhote shorts ke liye; lambi videos ke liye >20 bhi use kiya tha)
  5. File save: `<videoId>.txt`, first line = title, baaki = transcript
- Parallel: 14 threads, har fail par 1.5s backoff, progress log har 500
- **RETRY PASS ZAROORI HAI**: pehli baar ~50% fail aata hai (transient throttling).
  Dobara queue banao (missing only) — 2nd pass ne +6,043 transcripts recover kiye!
- True floor: jo dono passes pe fail, unpe captions exist nahi karti (sample fallback-host verify 0/8).
  ~12% videos = dead end, STT ke bina impossible.

## STEP 7 — Corpus storage + GitHub push (a-to-z backup)
- Raw corpus /tmp me hai (wipe ho jayega) → repo me gzip tarballs:
  1. Sorted file list 3 parts me todo (~5,400 each)
  2. `tar czf yt_corpus_pN.tar.gz -T list_pN.txt` (list file me paths `transcripts/<id>.txt`)
  3. **Size limit**: har tar < 100MB GitHub hard limit (x64 xz sandbox me nahi hai, gzip use karo)
  4. Repo path: `harness/data/yt_corpus/`
- HUNT_LOG.md me exp entry (numbers: channels/videos/transcripts/fails)
- Commit: sirf task files `git add` by path, phir push master

## STEP 8 — Mining + Testing (corpus se strategy nikaalna)
- Vocab scan: ~40 regex families (vwap, cpr, order_block, orb, engulfing, fib, ...)
  har transcript pe → counts + sample videoIds (`hits.json`)
- Translate mechanical families → testable rules → `harness/exp398_ytsweep.py` pattern:
  - Rig: 1-day lag, 1bp cost, train 70% / OOS 30%, beat bar OOS Sharpe > 1.67
  - SPY 30y daily + SPX 99y daily + SPY 5m 10y (intraday families)
- MAHA-SEEKH rule: khud ka test code lookahead check karo (`c[i+1]` type bugs = fake Sharpe)

## Known FAILURES (inhe dobara try karne ka time waste mat karo)
| Route | Status |
|---|---|
| YouTube timedtext / player captions (WEB/ANDROID/IOS/TV clients) | LOGIN-GATED / 400 — dead |
| Invidious deep pagination (100+ pages/channel) | hours slow — innertube use karo |
| Alternate Invidious instances from sandbox | 403 banned |
| youtube-transcript-api pip package | IP blocked |
| Browser/proxy route (chromium via proxy) | ERR_TUNNEL_CONNECTION_FAILED — dead |
| Piped instances | dead |

## Resume commands (naya session, /tmp wiped)
```bash
cd /workspace/github__arshitasanchit__-tradebot-call-put && python3 harness/bootstrap.py
mkdir -p /tmp/yt_sweep/transcripts
# handles.json -> resolved.json -> listing -> union -> transcripts (steps 1-6 upar)
# checkpoints ka pattern: har micro-batch ke baad JSON save, script re-run pe "have" set se skip
```

## 2026-12-19 UPDATE — aaj ka route status (exp441c round)
| Route | Pehle | Aaj |
|---|---|---|
| yt-dlp flat-playlist listing (@handle/videos+shorts+streams) | — | **WORKS ✅** (browse endpoint bot-wall ke bahar; innertube search/browse shape badal gaya, aaj khaali) |
| youtube-transcript-api | IP blocked | **WORKS after 60s+ cooldown + control-test ✅** (dQw4w9WgXcQ PASS) — slow route, 1/60s |
| yt.chocolatemoo53.com captions (14-thread bulk) | PRIMARY | **DEAD (403)** — instance ne sandbox IP ban kiya |
| innertube search/browse (old script) | 90s/116 channels | shape changed — videoIds khaali, resolve_url fail |
| yt-dlp watch-page player API / subtitles | login-gated | ab bhi login-gated |
| obscura 0.2.9 (stealth) | shell-only | consent-wall pe atka, data nahi |
| curl channel page | channelId regex | consent/0-bytes |
New scripts: bot2/harness/yt_chuma/{yt_lists.py,yt_lists2.py,yt_fetch.py,videos_all.jsonl,fetch_done.json,errorbox.jsonl} — checkpoint/resume pattern wahi (have-set skip).
Batch policy: priority = options/expiry titles + full-videos (>=4min) pehle; 60s gap start, block hone pe 600s cooldown.
