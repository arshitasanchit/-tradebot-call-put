# BOT 2 HUNT LOG (India platform — alag diary, Bot 1 se independent)

## exp427: KNOWLEDGE-CORPUS ROUND (Part A corpus-mine + Part B conditional pockets) — SAB DEAD
- Part A (corpus census): YT transcripts me India tinka HAI — nifty x2,632, intraday x480, expiry x392, bank nifty x288, option buying x88, vwap x85, straddle x66 (1,672 files ka 67MB corpus = future mining fodder). Books me India mentions mostly charting books me (~150 max).
- Part B (13 conditional pockets, Nifty+BankNifty 12y 5m, RSI2<10 base signal, causal next-bar-open entry, 5bps cost): SAB net −4.7..−5.5 bps, gross sirf +0.0..+0.3 bps. Best pocket (flat_open +0.27 gross) bhi cost-se 18x niche. tod/vol-regime/gap/hold1-3-6/SHORT/combo — koi pocket cost-floor (+3bps dono eras) ke paas bhi NAHI.
- VERDICT: exp425 ka wr-tilt MICROSCOPIC hai (mean +0.15 bps) — conditional space bhi scan hua, kuch nahi nikla. **INDIA PRICE-SPACE ab TERMINAL-documented** (exp424 scan + exp425 10y scan + exp426 port + exp427 conditionals = 4 rounds, sab dead).
- Agla unlock SIRF data-class ya naya architecture: (1) India options-premium history (NSE/kaggle), (2) option-buying specific strategies corpus-mine (YT me 88 option-buying mentions — deep mine pending), (3) user idea.
- Files: bot2/harness/exp427_bot2_knowledge_round.py + bot2/harness/data/exp427_bot2_knowledge_round.json. Bot 1 baseline UNTOUCHED.

## exp428: INDIA OPTIONS 10y+ DATA UNLOCK (jugaad rounds, Bot-1 style)
- exp428: GitHub dig → AmaanSk01 repo → Drive link → BANKNIFTY 2023 1-min premiums (720MB, 10.27M rows) unlocked; 12 monthly gz (82MB) committed + RESTORE.md H-ledger.
- exp428b: NSE bhavcopy archives KEYLESS probe → 200 OK dono formats (old 2015-2024, UDiFF 2024+). Downloader exp428b_nse_bhavcopy.py (resume-safe, 4 parallel workers, per-worker manifest). Resume-check bug khud pakda (file-existence → manifest) before damage.
- RESULT: **NIFTY+BANKNIFTY EOD options 2015-01 → 2026-12 = 12 saal, 2,248 din, ~9.82M contract-day rows, 126MB** — ALL committed + pushed. Source NSE-permanent = kabhi nahi marega.
- VERDICT: Bot 2 ka data-backend ab Bot 1-level: price 12y (1-min) + options EOD 12y + options 1-min (2023). Premium-level backtesting UNLOCKED.
- Files: bot2/harness/exp428b_nse_bhavcopy.py + data/india_eod_options/ + data/india_options_2023/. Bot 1 UNTOUCHED.
