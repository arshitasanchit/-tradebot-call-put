# YOUTUBE CHUMA — FRESH CHAT PROMPT (is file ka content copy-paste karo)

## PROMPT (new chat me ye bhejo):

Bhai, tradebot repo me "YouTube Chuma" system chalana hai — exp441c me 33 channels se 22,844/24,223 transcripts (94.3%) nikale the, SAME process repeat karna hai (naye channels ya pending videos ke liye). Kuch naya mat banao, existing system chalao:

1. Repo clone: `gh repo clone arshitasanchit/-tradebot-call-put /workspace/github__arshitasanchit__-tradebot-call-put -- --depth 1`
2. PEHLE padho (ise order me): `harness/YT_JUGAD_PLAYBOOK.md` (gulam system + route-status table), `skills/youtube/policy.md` (18 anti-blocking rules — burst mat karo, 1 video at a time nahi, ye multi-threaded resume-safe system hai), `bot2/harness/yt_chuma/FRESH_CHAT_PROMPT.md` (ye file hi).
3. Tools kaha hai (sab `bot2/harness/yt_chuma/` me):
   - `yt_lists2.py` = channel listing (yt-dlp flat-playlist, videos+shorts+streams tabs) → `videos_all.jsonl`. yt-dlp LISTING works bot-wall ke bahar (watch-page login-gated hai, use mat karo).
   - `videos_union.json` = 24,223 deduped video IDs (33 channels + 2 standalone: p4BVd0ip_VA, ef63ihSDyeo). Naye channels ke liye isi me add karo.
   - `yt_invidious_bulk.py` = **THE MINER** — multi-thread transcript fetcher. Ye hi chalana.
   - `inv_progress.jsonl` = status ledger (resume-safe), `errorbox.jsonl` = block log, `manifest.json` = channel metadata.
4. MINER KA SACH (jugaad ka core):
   - Route: Invidious reverse-API `https://yt.chocolatemoo53.com/api/v1/captions/<VIDEO_ID>` — **browser User-Agent header ZAROORI** (plain curl = 403; UA ke bina sab fail hota hai — ye hi bug tha).
   - SSL unverified context chahiye (sandbox proxy self-signed cert; curl me `-k`).
   - HOSTS fallback order script me already hai: chocolatemoo53 → invidious.nerdvpn.de → inv.nadeko.net → invidious.tiekoetter.com (baaki sab instances dead/403).
   - Chalana: `python3 bot2/harness/yt_chuma/yt_invidious_bulk.py` (nohup se background me, 14→7 threads). Resume-safe hai — dobara chalao to jo done hai skip hoga. Fail entries ka retry pass = progress file se 'fail' strip karke same command dobara.
5. Vault: `harness/data/yt_transcripts/` (23,343 .txt files, ek video = ek file `<videoID>.txt`).
6. Expected floor: ~9-12% videos genuinely no-captions hote hai (nocaps/dead/short) — wo accept karo, STT nahi karna.
7. Batch commits karo (bade push me timeout nahi), HUNT_LOG.md + STATE.json update har round, push `main` + `main:master`. SACH-only reporting.
8. Rules: secrets kabhi commit nahi, 2 standalone video IDs bhi union me rakho, dead handles (ruchirguptatradingandinvesting, Trademintt) skip.
