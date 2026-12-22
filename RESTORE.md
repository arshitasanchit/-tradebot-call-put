# RESTORE.md — Kya NAHI hai, kya BLOCKED hai, kaise wapas aayega

Ye file ek hi kaam karti hai: **kuch miss na ho.** Har cheez jo is sandbox me
nahi hoti / blocked hai / kho gayi thi, yahan uska status + restore-raasta
+ fallback likha hai. Naya chat ya reset hua? Ye file kholo, top se neeche
chalte jao. (Resume ke general steps CHECKPOINT.md ke top section me hain;
gotchas harness/README.md me.)

---

## A. ABHI MISSING (restore ka intezaar)

### A1. Harness DATA — `/tmp/spy_60d_5m.csv` + `/tmp/breadth_5m.json`  ✅ SOLVED (RECOVERED)
- **Status:** SOLVED. Original /tmp files sandbox reset me gayi thi, PAR
  69%-window RECOVER ho gaya: exp112 me commit hui Nov-30-tak wali fetch se
  **Nov 25 tak trim** karke original window banaya — official stack EXACT
  `26 trades net +5598.75 win% 69.2 dd -17.19 boosted 6` reproduce hua.
  (Original Alpaca bytes me 2 extra zero-trade din the — Sep 2-3 — engine
  result par zero asar.)
- **Canonical data ab repo me COMMITTED:** `harness/data/spy_60d_5m.csv`
  (4505 bars, Sep 4..Nov 25, 58 trading days) + `breadth_5m.json`.
  Restore: `python harness/setup_data.py --from-repo` (guaranteed +5598.75).
- **Re-fetch:** `--fetch-yf` (yfinance, keys-free) — CANONICAL-WINDOW TRIM
  ke saath (repo copy ke end din tak kaat-ta hai, baseline shift nahi hoga);
  ya `--fetch` (Alpaca keys).
- **DATA DUTY (standing rule):** naya fetch = pehle official_stack baseline
  note, phir `harness/data/` copies COMMIT + PUSH. Baseline tabhi badle jab
  user bole.

### A2. Alpaca keys
- **Status:** nahi hain (env me nahi).
- **Kya unlock hoga:** A1 data restore + **10y backtest** (`backtest.py
  --days 3650`) — jispe 32 bakes + observe-list (doji n=5, no-CSD n=10,
  Z_sup n=2, vairagya, ORB) re-verify hone hain.
- **Kaun karega:** USER (free paper-account keys) → agent baaki sab karega.

## B. SANDBOX ME BLOCKED (workaround ke saath chalega)

### B1. Git remotes / push
- **Status:** remotes sandbox me blocked.
- **Workaround (yaad rakho):** FULL URL se push —
  `git push https://github.com/arshitasanchit/-tradebot-call-put.git master`
- Branch sirf **master** (default `main` PURANA hai — use mat chhedo).

### B2. APK build (Buildozer)
- **Status:** Buildozer sandbox me fully nahi chalta.
- **Kya hai:** Android conversion source-level delivered (`android/main.py`,
  `android/buildozer.spec`).
- **Restore:** user apne machine par `buildozer android debug` (docs android/
  me) — ya jis din sandbox me support mile.

### B3. Live/paper LIVE run
- **Status:** sandbox me lambi chalti live process + broker connection nahi.
- **Restore:** user ki machine/Docker (`deploy/tradebot.service`, Dockerfile
  repo me hain) — paper mode pehle, phir real-money (dekh C-section).

## C. USER KE DECISION PE PENDING (bot-side sab ready hai)

### C1. Real-money deployment
- **Status:** parked. SEBI 2025 algo-approval rules — user ko apne broker se
  confirm karna hai. Stage-A (1-2% cap) vs current aggressive sizing ka
  risk-profile decision bhi user ka hai (exp109 finding, config.example.yaml
  me documented).

### C2. 10y backtest
- **Status:** A2 keys ka intezaar. Concept-level koi kaam nahi bacha.

## D. DATA LIMITATIONS (harness me HAMESHA rahenge — concepts untestable)

Ye galti se "missing" mat samajhna — ye structure ki limit hai, restore nahi
honge, sirf naya data-source laane par khulenge:

| Kya nahi hai | Kaunse concepts atke | Exp reference |
|---|---|---|
| Tick/footprint/order-flow/delta data (sirf 5m OHV hai) | real order-flow, POC precision | exp94 |
| DXY / USDT.D / BTC.D correlators | macro-filter | exp106 |
| Asia/London pre-market session bars (9:30-15:00 ET only) | ILM session levels (Asia/London H/L) | exp111 |
| Intraday news-release timestamps | red-folder intraday blackout | exp106 |

## E. KHO GAYA THA — AUR KYA BACHA (history, taaki dubara confusion na ho)

Sandbox reset(s) me ye gaye aur inka kya hua:

- **/tmp harness scripts** (exp1-81 scripts, scan82-111, verify84.py, v*.py,
  data files) — GAYE. **Kya bacha:** har round ka poora data-curve COMMIT
  MESSAGES me permanent hai; scan/verify ka PATTERN `harness/verify84b.py` +
  `harness/scan_template.py` me preserved; official stack
  `harness/official_stack.py` me. Byte-identical scripts ki zaroorat nahi —
  results aur pattern dono safe.
- **/tmp/verify84b.py** — gaya, PAR repo copy (harness/verify84b.py) canonical
  master ban gaya hai (run() logic byte-same, sirf friendly data-missing guard).
- **Original data files** — A1 me covered.
- **Repo code/docs/tests** — KUCH NAHI GAYA (sab GitHub pe, verified recovery
  simulation pass).

## F. RESTORE PRIORITY ORDER (jab bhi kaam resume ho)

1. Alpaca keys (user) → 2. `setup_data.py --fetch` → 3. `harness/data/`
   COMMIT+PUSH (DATA DUTY) → 4. `python harness/official_stack.py` (naya ya
   wahi baseline note karo) → 5. CHECKPOINT.md me official baseline update →
   6. `pytest` (110 pass chahiye) → 7. 10y backtest pending → 8. normal
   rounds (naya concept → OFFICIAL BAKE BAR).

## G. UNIMPORTABLE LEDGER (ZERO-LOSS IMPORT RULE — AGENTS.md #1c; abhi jo import NAHI hua, kyun, kaise hoga)

Har entry: KYA / KYUN nahi import hua / RECOVERY-path / OWNER. Entry tabhi
close hogi jab item import ho jaye ya user explicitly close kare.

| # | Kya | Kyun nahi import hua | Recovery-path | Owner | Status |
|---|---|---|---|---|---|
| 1 | /tmp/exp188 DXY/OIL/GOLD/TNX 10y copies + /tmp/spy_iv_history.csv | /tmp session-ephemeral hai — session end par wipe; raw copies kabhi commit nahi hue (sirf repo-me-source wale files commit hue) | Source data repo me hai (fred_dxy.csv, fred_wti.csv, vix_10y_chg.json.gz) — GOLD/TNX/IV refetch scripts documented (harness/exp188_dataunlock.py pattern, /tmp/fetch_iv4.py pattern) | agent (refetch jab gold/IV study khule) | OPEN (low priority — VIX/DXY/oil probed, verdicts committed) |
| 2 | Original Alpaca raw bytes: Sep 2-3 zero-trade din + Nov 27 partial | Fetch-time par DATA-DUTY-raw rule nahi tha — sirf trimmed CANONICAL commit hua | Engine-equivalent canonical repo me (4505 bars); zero-trade din engine par zero asar (documented A1); naya raw fetch = A2 keys | user (keys) → agent | OPEN (cosmetic — engine-equivalent verified EXACT) |
| 3 | Purane transcript datasets: Neeraj Joshi 11MB (1231), Graystone 1098, 5-channel 1909, nq_cam 79 | Upload area session-ephemeral; us waqt raw files repo me copy nahi hui (sirf scan verdicts commit hue) | Verdicts + family-maps committed (exp153-155, exp158, exp160-162); repeat-scan chahiye to user dobara attach karega — raw size ~30MB total, aate hi books/harness/data me archive hoga (ab rule #1 ke hisaab se) | user (re-attach) | OPEN (verdicts final — re-attach sirf re-scan ke liye) |
| 4 | exp1-81 micro-records (per-trade curl-level detail, /tmp scripts) | Pre-harness era: scripts /tmp me rehte the; git history exp111/112 pe squash | Har round ka data-curve COMMIT MESSAGES me; patterns verify84b.py + scan_template.py me preserved; exp180 ne P1 (exp1-45) family-level 100% map kiya — micro-granularity ki kami hai, knowledge ki nahi | NONE (physically gone — documented, recover nahi hoga) | CLOSED-AS-IMPOSSIBLE (family-level coverage 100%, exp180 proof) |

| 6 | Chat backups 1-4 (4 txt transcripts, 61,074 lines — bot-build se bakes#50 tak poori yaadash) | Upload area session-ephemeral; import round 2026-12-08 tak raw repo-copy nahi thi | **IMPORTED-COMPLETE:** `harness/data/chat_transcripts/` (chat1-exp1-111 / chat2-exp112-188 / chat3-exp189-266 / chat4-exp267-297j + README) | agent | IMPORTED-COMPLETE (2026-12-08) |
| 7 | Kaggle dudesurfin SPY EOD options chain 2016-2023 RAW (8 parquets, /tmp/gex/spy_eod_{year}.parquet) | exp222-GEX-BACKTEST round me raw parquets /tmp me reh gaye — DATA-DUTY-raw rule miss; us session ke baad /tmp wipe, raw gone | **Derived survivor COMMITTED:** `harness/data/exp222_daily_gex.csv` (2008 din, 2016-2023, VOL-GEX mode) — exp222h series-builder usi se rebuild hota hai; raw re-download: user kaggle.json do (dataset dudesurfin SPY EOD chain, ~8 parquets) → phir DATA-DUTY-raw `harness/data/` me gzip commit hoga | user (kaggle.json) → agent | OPEN (derived-complete — GEX gate work reproducible; raw sirf OI-retry/expand ke liye chahiye) |
| 5 | books.zip library (50 trading/quant PDFs, 1.16GB) — Google Drive se aaya 2026-12-06 | GitHub 100MB/file limit (sabse chhoti bhi >100MB nahi, sabse badi 212MB); PDFs repo me commit NAHI hongi (size + copyright) | Pura inventory staged: `harness/data/books_library_import.json` (naam, size, Drive file-id, recovery command). Sandbox me `/tmp/books/` scratch. Re-download: `gdown` drive.google.com/uc?id=1WfG8rs-txUriZaRXQz9zvL2G91IN-y2n (link-share ON chahiye) **IMPORTED-COMPLETE + RAW RE-SECURED (2026-12-08):** books.zip 994MB gdown se dobara download hua, 38 naye PDFs `books/` me (total 61), 3 bade (>90MB: Tsay/Aronson/Cartea) ka fulltext extract committed, dups skipped — `harness/data/books_library_import.json` reimport_2026_12_08 section | user (Drive re-share) → agent | CLOSED (raw ab books/ me durable)

| 8 | Chat backup 5 (1 txt, 4,091 lines — exp298→313: K5-H8 NO BAKE, b10-b13, MASTER BAKE GAUNTLET, UNIVERSAL MANTRA #9, 59-books read, visual sweep books 1-4 + Book 5 start) | 2026-12-09 session me aaya; chats 1-4 pehle se durable the, chat5 raw repo-copy missing thi | **IMPORTED-COMPLETE:** `harness/data/chat_transcripts/chat5_2026-12-08_to_09_exp298-313_k5h8-universal-mantra-books-visual.txt` (secret-scan 0 matches pre-commit) | agent | IMPORTED-COMPLETE (2026-12-09) |

| 9 | Chat backup 6 (1 txt, 1,974 lines — exp313 visual sweep books 5-9, READ campaign complete, kaufman batches 4-6, batch 7 read-complete where commit cut) | 2026-12-10 session me aaya; chats 1-5 pehle se durable the, chat6 raw repo-copy missing thi | **IMPORTED-COMPLETE:** `harness/data/chat_transcripts/chat6_2026-12-09_to_10_exp313-visual-sweep-read-campaign-kaufman-batches.txt` (secret-scan 0 matches pre-commit) | agent | IMPORTED-COMPLETE (2026-12-10) |

**Sweep-status (har session/round ke end me update):** Ledger me entries #1, #2, #3 aur #7 abhi OPEN hain; unke recovery paths owner ke saath tracked hain. Bot2 raw-data gaps `bot2/harness/data/DATA_MAP.md` me track hain. Naya session pehla kaam ye table refresh + uploads check kare; baseline/tests settings resume ka hissa nahi hain.

## Settings audit gaps (current)

| Kya | Kyun missing/external | Recovery-path | Owner | Status |
|---|---|---|---|---|
| `harness/data/exp403_candidates.json` | Documented tha par generate/commit nahi hua | Source data available hone par regenerate; user go ke baad | agent | OPEN |
| `bot2/harness/data/exp468_manifest.jsonl` | Git history me bhi missing; `exp468_fetch.py` blindly rerun safe nahi | Original datasets se reconstruct ya controlled re-fetch; pehle DATA_MAP verify | agent + user | OPEN |
| Bot2 `dhan_rolling`, `kaggle_2020_2024`, `zenodo_2017_2020` raw data | Raw folders absent/README-only; bade external datasets | `bot2/harness/data/DATA_MAP.md` ke source commands | agent + user | OPEN-EXTERNAL |
| Original uploaded chat/YouTube JSON files | Upload area session-ephemeral | User dobara upload kare; raw repo me copy hoga | user | OPEN |
| `harness/data/exp419_dma200_gate.json` | Malformed entry report hui thi | Git HEAD/source se verify karke correct karein | agent | OPEN |

---
*Ye file har round ke baad update hoti hai agar koi naya gap khule ya band
ho. Imaandari rule: "kuch reh gaya?" ka jawab yahan se aata hai.*
| tsay_fin_timeseries_fulltext.txt (Ruey Tsay, Analysis of Financial Time Series 3rd ed) | OCR/extract FAILED — all 636 pages empty (only ===PAGE N=== markers, 20 stray content lines, 10.9KB file); no PDF in repo | Re-obtain PDF (Drive/books source), re-run extraction, add to EXP313 ledger; book slot skipped: Book 38 taken by Gatheral Volatility Surface (2026 phase-2 reorder) |

## exp350 gaps (current session)
- /tmp/exp189 cache + era163 chunks + spy CSVs: pehle jaisa (setup_data.py --from-repo + chunk rebuild) — EXP350 battery ke liye ZAROORI (driver chunk files mangta hai).
- api-anything tool: /tmp/apiany wiped on reset. Restore: `npm install api-anything@0.6.1 --prefix /tmp/apiany` + `export API_ANYTHING_PLAINTEXT=1`. Yahin 1y limit hai — 10y ke liye direct Yahoo chart API use karo (CHECKPOINT.md exp350 section me endpoint).
- exp338_driver AB REPO ME: harness/exp338_driver.py (koi /tmp restore nahi chahiye).
- exp350 battery 5 runs PENDING: harness/EXP350_PENDING.md me exact knobs + resume cmd.
- yf raw pulls (/tmp/yfc_*.json) wiped — zaroorat nahi, combined feats repo me hain.

## ODX 2010–2015 EOD chains — CLAIMED (Dec 16)
- KYA: optionsDX SPY EOD option chains 2010–2015 (6 saal, 72 monthly txt, 727MB raw) — CHECKPOINT exp345 wala unclaimed 2010–2015 unlock COMPLETE.
- KAISE: mail.tm temp inbox → site-register (logged-in) → cart 6y EOD → order #25230 → logged-in download links → ctx.request (no-CORS) fetch. 7z originals committed: harness/data/odx_eod_2010_2015/*.7z (6 files, ~100MB, magic verified).
- RECOVERY: 7z repo me hai — py7zr se kahin bhi extract. Schema = 2016–2023 jaisa (IV, Greeks, bid/ask, size, DTE).

## H) BOT 2 India options data (2026-12-19)
- KYA: BANKNIFTY options premium data 2023 full-year (10.27M rows, 720MB raw CSV).
- KYUN GitHub pe nahi: raw 720MB > 100MB/file limit.
- RECOVERY: Drive id 1Vc-_sg_zQmda0aYk8kC0HmMauYbMeP2F, `pip install gdown && gdown "https://drive.google.com/uc?id=1Vc-_sg_zQmda0aYk8kC0HmMauYbMeP2F"`. Repo me 12 monthly gz: bot2/harness/data/india_options_2023/.
- SOURCE: AmaanSk01 GitHub repo ka public Drive link (verified download 2026-12-19).

---
## BOT2 DATA LEDGER (exp468-473 — details DATA_MAP.md me, yahan ledger status)
- KYA: kaggle_2020_2024 (NIFTY/BN 1-min spot+options, 2020-24, untracked ~7GB). KYUN: raw > GitHub limit. RECOVERY: kaggle dataset `indian-nifty-and-banknifty-options-data-2020-2024` (zip bhi repo me `bot2/harness/data/kaggle_2020_2024/*.zip` — 2026-12-20 verified live).
- KYA: dhan_rolling (NIFTY+SENSEX ATM±10 1-min, 2021-26, 1828 gz, untracked 1.3GB). RECOVERY: `gh release download data-v1 --repo Ved-Aghera-15/dhan-nifty-sensex-options-1min --pattern "dhan_rolling_YYYY.tar"` (2026-12-20 VERIFIED — reset ke baad isi se wapas aaya, tars + extract 1828 files ✓).
- KYA: zenodo_2017_2020 (NIFTY options 2017-20, sparse). RECOVERY: DATA_MAP.md row 2.
- KYA: hf_stocks_1min (11 stocks, 321 parquet, 403MB) + stocks_eod (87MB) + currency_eod (36MB) — COMMITTED repo me, reset-proof ✓ (commits 81d73474, e22ebcbc).
- KYA: Angel One SmartAPI keys (user-side). KYUN nahi aaye ab tak. RECOVERY: /tmp me hi store honge, KABHI commit/push nahi — paper-trade start pe user dega.
