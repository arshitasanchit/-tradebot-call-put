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

## exp429: PEHLA PREMIUM-LEVEL BACKTEST (BANKNIFTY 2023 1-min real premiums) — NO SMOKING GUN
- MAHA-SEEKH #23 (self-caught): strike-unfiltered iloc bug — entry/exit `iloc[0]` saare strikes me se pehla row utha raha tha (file-order dependent, ATM nahi) → T3 wr 100% + T1 +118%/day IMPOSSIBLE = SACH-alarm se pakda. Fix: sab ATM-filtered. Fake result repo me NAHI gaya.
- Results (245 din, lot=15, full 2023 India costs: brokerage Rs20/leg + exch 0.05% + STT-sell 0.0625% + GST, ~Rs55/leg round trip):
  - T1 ATM straddle LONG 09:20→15:25: avg −Rs204/din, wr 30.6% (theta kha gaya)
  - T2 ATM straddle SHORT: avg +Rs204/din, wr 69.4% — par left-tail −Rs12,130/din vs max +Rs5,030 = classic negative skew; margin ~Rs1.2-1.5L/lot
  - T3 dip-buy ATM CE (Bot 1 dip DNA real premiums pe): avg +Rs123, wr 40.6% — marginal
  - T4 gap-down ≥0.3% ATM PE: avg +Rs115, wr 37.7% — marginal
- VERDICT: **NO SMOKING GUN** — T2 positive par (a) 1 saal ka data (2023 bull-bias), (b) tail-risk −12k/din, (c) margin Rs1.2L+ = ₹5-7k capital se IMPOSSIBLE, (d) Bot 1 ka edge naked-shorting nahi tha. T3/T4 positive-marginal, n≈133/77, un-tradable sizes.
- ₹5-7k REALITY: ATM straddle buy ~Rs8-15k capital; short straddle margin ~Rs1.2L+ — dono is capital se out of reach. Ye structural Sach hai, signal nahi.
- Multiple-testing note: 4 pre-registered tests, scan-only, 1-year data.
- Files: bot2/harness/exp429_premium_backtest.py + exp429_premium_backtest.json. Bot 1 UNTOUCHED.

## exp430: 12y EOD VERIFY (straddle family, 2015-2026, 2,459 overnight days) — 2023 PATTERN CONFIRMED
- E1 short ATM straddle (overnight, front-month): avg +Rs187/din, wr 68.2%, total +Rs4.6L/12y-1lot — par min −Rs41,405/din, p5 −Rs4,466 (negative skew, gap-risk).
- E2 long: mirror loss. E3 short OTM±200 strangle: +Rs200/din, wr 71.4%, min −Rs39,983, p5 −Rs3,849.
- E4 expiry-split: n=2 anomaly (front-month detection quirk) — INCONCLUSIVE, data-quirk noted.
- VERDICT: India me vol-risk-premium SHORT-side me hai (12y confirm), par (a) overnight gap-risk structural (SPY IC-intraday rule ke jaisa lesson), (b) margin Rs1.2L+ = small-capital impossible. Ye India ka "reality" hai — theta sellers jeette hain, buyers harte hain (12y, dono era).
- MAHA-SEEKH: pkill self-kill repeat (#20) — bracket-trick se avoid; O(n²) day-scan → groupby fix (load discipline).
- Files: exp430_eod12y_verify.py + exp430_eod12y_verify.json.

## exp431: CHHOTE-CAPITAL (₹5-7k) BUY-SIDE STRUCTURES (2023 1-min) + YT OPTIONS MINE
- S1 bull-call spread daily: −Rs103/din, wr 41.6% (theta+costs jeet gaye) DEAD.
- S2 bear-put spread gap-down din: **+Rs98/din avg, wr 44.2%, n=77, max loss −Rs2,174, max win +Rs3,148** — debit-only (~Rs2-4k capital) = AFFORDABLE. Mild positive, 1-saal caveat, n<50% wr.
- S3 OTM dip-buy: n=0 (script wiring miss — honest note, next round fix).
- S4 expiry-day straddle buy: −Rs84/din DEAD.
- YT corpus mine (India options tinka, aligned with scans): gap-down x89 (31 files), expiry-day x56 (24), hedge x148 (50) — community bhi gap-down + expiry + hedge pe hai.
- VERDICT: Sirf S2 candidate bacha — "gap-down din bear-put spread" (intraday 09:20→15:25). 12y intraday data nahi hai islie intraday-level verify IMPOSSIBLE; EOD-proxy verify next round. Multiple-testing note.
- Files: exp431_smallcap_structures.py + exp431_smallcap_structures.json + exp431_yt_options_mine.json.

## exp432: S2 VERIFY (12y EOD proxy, 450 gap-down din) + S3 FIX — OPTIONS MAP COMPLETE
- V1 ATM PE overnight after gap-down: +Rs104/din avg, wr 38.2% (n=450) — tail fat dono taraf (−16k/+37k, 1-lot ATM).
- **V1b put SPREAD (ATM buy/−300 sell) overnight: +Rs62/din avg, wr 44.3%, min −Rs1,942, max +Rs3,371, p5 −Rs1,453 — 12y total +Rs27.9k/1lot, debit-only = AFFORDABLE. S2 ka 2023 profile (+Rs98/din, −2,174/+3,148) se consistent.**
- V1c ATM CE control: −Rs238/din — direction control PASS (gap-down ke baad puts>calls, 12y).
- S3 (fix + rerun): dip-day +300 CE buy, n=124, +Rs110/din, wr 31.5%, max loss −Rs1,135 — mild positive, small max-loss (cheap leg). exp431 n=0 wiring-miss ab FIXED.
- OPTIONS MAP FINAL (Bot 2, 4 rounds exp429-432): theta-sellers jeette (12y, margin-heavy) | buy-side mostly dead | AFFORDABLE CANDIDATES: (1) gap-down bear-put spread [S2/V1b, dono timeframe positive], (2) dip-day OTM CE buy [S3/T3 family, cheap-loss-cap]. Ye CANDIDATES hain, proven bot NAHI — multiple-testing (~18 structures tested), 1-min premium data sirf 2023 ka.
- NEXT (user-side haath): live-paper (Angel One/broker), ya aur intraday premium years ka data-hunt. Options price-space ka honest exploration COMPLETE.
- Files: exp432_s2_verify.py + exp432_s2_verify.json; exp431 rerun updated.

## exp433: EXPIRY-DAY DEEP RESEARCH (₹500-budget angle) — EXPIRY-DAY SPECIAL HAI, par n=12
- Detection: BANKNIFTY 2023 = monthly, mahine ka last Wednesday (dataset me expiry col nahi tha — calendar-se derive).
- Results (2023 1-min, 09:20→15:25, full costs):
  - X1 deep-OTM 0.5% CE buy (expiry): n=12, +Rs580/din, wr 50% — par SAME structure normal dino pe −Rs93 (n=233)!
  - X2 deep-OTM 0.5% PE buy (expiry): +Rs1,280/din, wr 33%, max +Rs11,628 (lottery-profile)
  - X3 ATM CE buy (expiry): +Rs708, wr 50% vs normal −Rs158 — expiry-day bhi special.
  - X4 0.25% strangle buy (expiry): +Rs2,053/din, wr 67% — best, par n=12!
- INSIGHT: Expiry-din gamma/volume moves real hain — buy-side jo normal dino pe DEAD hai, wahi expiry-din pe POSITIVE (control-normal vs expiry, dono sides). Ye India ke "expiry-day edge" bolne walon ke saath aligned.
- ⚠️ SACH: n=12 din = statistically ALMOST NOTHING. 2023 bull-year bias. Multiple-testing note. Ye EXPLORATORY-find hai, candidate bhi nahi abhi — verification ke liye NIFTY-weekly 1-min data (2024+) chahiye jo abhi nahi hai.
- ₹500 REALITY: deep-OTM 0.5% premium ~Rs20-40 × lot15 = Rs300-600 → X1/X2 BUYABLE at ~₹500. X4 (~₹1-3k) nahi.
- Files: exp433_expiry_day.py + exp433_expiry_day.json.

## exp434: BOT 2 MASTER RATIFIED — "KING DAY" 👑 (user order, 2026-12-19)
- User ne finalize kiya: Bot 2 ka master = expiry-day thesis. Naam: KING DAY. File: bot2/BOT2_MASTER.md (poora hukumnaama).
- 2 arms: (1) GAP-DOWN GADDAR — bear-put spread gap-down din (12y direction-verified), (2) DIP KA DANA — dip-day OTM CE + expiry-day deep-OTM (₹500-possible, exploratory n=12).
- Hukumnaama FIXED: buy-only, no-overnight, max-loss-20%, no-revenge, SACH-ledger, full-costs model.
- STATUS SACH: MASTER-CANDIDATE (poora proof pending — NIFTY-weekly 1-min data hunt → 52 expiry din verify → paper 1-2 mahine → tabhi asli paisa). Bot 1 jaisa "undefeated" banne ki race lambi hai — ye document abhi CANDIDATE keh raha hai, aur yehi SACH hai.

## exp435: KING DAY DEEP RESEARCH — sab instruments (2026-12-19)
- User order: sirf 2 index nahi — STOCKS, commodity (MCX), currency sab expiry check karo.
- 6 web-searches. Findings: NSE ~218 stock options MONTHLY, last TUESDAY (NIFTY weekly ke same din) → TUESDAY = MEGA KING (220+ instruments expire, max liquidity). BSE SENSEX50+BANKEX monthly last THURSDAY (same as SENSEX weekly).
- USDINR: monthly, 2 working days before month-end @12:30pm — FLOATING day, bada lot (USD 1000) → OUT of ₹500-7k scope.
- MCX (gold/silver/crude/natgas): monthly per-commodity scattered days (crude ~16th, natgas ~23rd) — koi fixed weekday nahi, MCX weekly options 2026 me confirm nahi, lots bade → OUT. Side-note: mid-month expiry days = future research seed.
- SACH VERDICT: naye fixed king days ka koi legal raasta NAHI bacha (SEBI single-weekly rule) — fantasy nahi, reality: Tuesday MEGA + Thursday KING #2. Calendar+MASTER updated, files: bot2/harness/data/exp435_expiry_calendar.json, bot2/BOT2_MASTER.md.

## exp435b: DEEPEST PASS — 6 exchanges, zero naya (2026-12-19)
- User order: "ek bhi din reh gaya ho to batao" — deepest research autopilot.
- NAYE MILE (sab record, exp435_research_notes.md section-6 me full):
  1. SEBI OFFICIAL CIRCULAR (May-2025 PDF, sebi.gov.in) — sab exchanges monthly expiry LEGALLY sirf TUESDAY ya THURSDAY + 1 weekly index per exchange. Ye FINAL PROOF — teesra fixed expiry din ban hi nahi sakta.
  2. NCDEX (agri — guar/jeera): per-commodity scattered dates (guar 18-Dec-2026), ton-lots → OUT.
  3. ICEX: scattered dates, tiny exchange → OUT.
  4. METI: meaningful derivatives calendar nahi → OUT.
  5. GIFT Nifty (NSE IX): institutional-only, retail budget se bahar → OUT.
- SACH VERDICT: 6 exchanges checked, ZERO naye fixed king days. Hukum UNCHANGED: TUESDAY (MEGA) + THURSDAY (#2). Research CLOSED — dobara expiry-day search = time-waste. Sources 10-12 notes me.

## exp435c: TUESDAY + THURSDAY FIXED ✅ (user order "sabse pehle fix karo")
- BOT2_MASTER.md Hukumnaama me RULE 3A add: trade din FIXED = sirf Tuesday (MEGA KING) + Thursday (KING #2). Mon/Wed/Fri pe koi trade nahi — Arm-1 gap-down bhi sirf Tue/Thu pe chalega (2026 reality). Todne ki permission kabhi nahi.
- STATE.json hukumnama updated. Ab Bot 2 ka hukumnaama 7 rules + 3A — poora FIXED.

## exp436: 10-YEAR EXPIRY-DAY DATASET BUILT ✅ (2026-12-19)
- User order: pichle 10 saal ka expiry data nikalo — backtest ke liye.
- Script: bot2/harness/exp436_expiry_dataset.py (v2, resume-safe caches). Output: bot2/harness/data/exp436_expiry_days/ (NIFTY/BANKNIFTY CSV + master.json).
- NIFTY: 454 expiry din (2015-01-29 → 2026-12-15) — Thu 369, Tue 61, Wed 17, Mon 7. Gap-down(≤-0.3%) = 69 din, dip(≤-0.3%) = 159 din.
- BANKNIFTY: 478 expiry din — Thu 390, Wed 68, Tue 18, Mon 2. Gap-down = 91, dip = 181.
- Har row: date, weekday, spot OHLC (1-min se), prev-trading-day gap %, range %, close-change %, ATM strike + CE/PE close premiums, 0.5%-OTM strike + premiums, OI-era flag.
- SACH notes: (1) 2024-07 se EOD format ISO+zero-OI — ATM us era me nearest-strike-to-open proxy hai (premium snapshot EOD-close hai, 09:20 entry premium nahi). (2) Bugs pakde aur fix kiye: pandas-3.1.2 dayfirst ISO-corruption, dd-mm-yyyy dates, expiry-format switch, gap = prev-TRADING-day close (pehle prev-expiry-day se nikal raha tha — galat). (3) Sandbox reset ne pehli baar output uda — is baar commit turant.
- STATUS: backtest-ready dataset TAYAR. Agla: 10y backtest of KING DAY arms on Tue/Thu-only.

## exp437: 10-YEAR KING DAY GENUINE BACKTEST ✅ (2026-12-19) — SACH: mixed, kuch edge nahi mila
- Script: exp437_kingday_10y_backtest.py; results: exp437_kingday_10y_results.json. 454 NIFTY + 478 BANKNIFTY expiry din. Day-level DIRECTION test (premium-P&L nahi — wo 1-min data mangta hai).
- **ARM-1 GAP-DOWN GADDAR — 10y me EDGE NAHI MILA (SACH, kadwa):** NIFTY gap-down din (n=69): sirf 46.4% aage gire — BASELINE (54.4%) se KAM! Avg move +13 pts (halka bounce-bias). BANKNIFTY (n=91): 54.9% gira, avg -16 pts — coin-flip. Matlab: "gap-down pe PE lo" ki direction thesis 10y expiry-din pe FAIL.
- **SACH WARNING:** 2023 1-min test (+₹98/din, n=77) is se takrata hai — wo intraday spread-pricing wala tha, ye crude open→close. Multiple-testing lesson: 2023 result era-specific/overfit ho sakta hai. Arm-1 evidence DOWNGRADED — paper-only status.
- **ARM-2 DIP — marginal:** NIFTY dip-din (n=311): 55.3% dip se 0.3%+ recover, avg +0.52% (low→close). BANKNIFTY (n=367): 68.7% recover, avg +0.72% — behtar, par costs ka jawab nahi.
- **DEEP-OTM 0.5%:** NIFTY: 68.3% din dono (CE+PE) ₹1 se saste close — lottery. Bada payout (₹5+): PE 9.7% din, CE 5.9% — crash-bias sach hai. BANKNIFTY: PE 18.2% din ₹5+ — fatter tails. EV = entry premium ke bina nahi nikal sakta (SACH).
- **Era-check:** NIFTY Tue-era (2025-26, n=68): 61.8% din gire, avg -34 pts — expiry-din recent me bearish regime.
- **VERDICT (SACH):** 10y genuine test me koi free-lunch nahi. MASTER CANDIDATE status UNCHANGED; expectations reset. Agla unlock: NIFTY-weekly 1-min premium hunt → hi exact P&L ka jawab.

## exp438: GENUINE 1-min PREMIUM BACKTEST on KING DAYS ✅ (2026-12-19) — NIFTY+SENSEX 2022-2026
- NAYA DATA UNLOCK: GitHub repo Ved-Aghera-15/dhan-nifty-sensex-options-1min (DhanHQ) — NIFTY+SENSEX ATM±10 1-min candles, Nov-2021→Nov-2026, 914+914 din (~620MB releases). Repo me: bot2/harness/data/dhan_rolling/ (tars+extracted, commit nahi — sirf results commit).
- CRITICAL BUG FIX: rolling-ATM series me strike din-bhar badalta hai — v1 ka -₹2.8k/trade GALAT tha. v2 = per-minute strike lookup se FIXED-STRIKE path reconstruction. (Lesson #24: rolling-series me entry/exit strike match karo, warna P&L fake.)
- Coverage SACH: NIFTY 124 expiry din (files missing = gaps), SENSEX 87 din. Entry 09:20, exit 15:25, full costs, 1 lot.
- RESULTS (SACH — sab net-of-costs):
  - NIFTY gap-down PE (n=48): win 39.6%, total +₹1,584 (≈breakeven; median -₹1,341, best +₹24,205 — sirf tail se jinda)
  - NIFTY dip CE (n=69): win 15.9%, total -₹18,405 — NEGATIVE
  - NIFTY straddle (n=124): win 37.9%, total -₹62,546 — theta maarta hai
  - NIFTY OTM2 CE/PE: -₹33.6k / -₹25.5k — NEGATIVE
  - SENSEX: sab negative total (T4 PE ≈ ₹0 breakeven, tail-driven)
- **FINAL SACH (exp438):** King days 2022-2026 pe koi bhi test kiya gaya BUY-side structure (gap-down PE, dip CE, straddle, deep-OTM) **positive expectancy NAHI deta** costs ke baad. 2023 BANKNIFTY +₹98/din outlier confirm nahi hua. MASTER CANDIDATE ke arms ab PROOF-FAILED (day-level + premium-level dono). Sirf raasta bacha: naya angle (sellers nahi — hukum; different entry windows; ya Bot 2 ko new thesis). Fantasy band, SACH aage.

## exp439b: AUTOPILOT HUNT — Kaggle PE JACKPOT (2026-12-19)
- User order: saari repos/Reddit/web sweep, kuch na bache.
- Swept: stratify-mcp (392M bars — hosted service, data download nahi), nfo-ops-lab (data local-only), cloudtraderpro (Drive samples = login-walled, gdown fail), Reddit r/IndiaAlgoTrading (Upstox 16-month dump — recent era, humare paas already).
- **JACKPOT: Kaggle ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024** — NIFTY+BANKNIFTY options 2020-2024 = missing 2021 Jan-Oct + BANKNIFTY non-2023 years bharega!
- BLOCKER: Kaggle API key sandbox-reset me udd gayi — user se key mangni padegi (kaggle.json). Baaki saare raste exhaust ho gaye.

## exp440: KAGGLE KEY MILI → DATA HUNT PURA HUA ✅ (10y premium picture COMPLETE)
- User ne Kaggle API token diya (screenshot se, repo me kabhi nahi). `ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024` download = 1.1GB zip → ~6.7GB CSV.
- COVERAGE (disk-verified): NIFTY+BANKNIFTY — options+spot+fut, FULL CHAIN 1-min (36k+ rows/din, all strikes), Jan-2020 → Oct-2024, har mahina (2024:10 mahine). 7218 files total.
- Symbol = `NIFTY08JUL2113200PE` (expiry+strike+type embedded). Location: bot2/harness/data/kaggle_2020_2024/ (not committed).
- **10y KING DAY DATA MAP — FINAL (SACH):**
  - NIFTY 1-min premium: 2017-2026 poora (Zenodo 17-20 + Kaggle 20-24 + Dhan 21-26)
  - BANKNIFTY 1-min premium: 2020-2026 poora (Kaggle 20-24 + Dhan 21-26 + 2023 dup) — Thursday weekly era (2020-24) ~190 expiry days naye testable
  - SENSEX 1-min: 2021-2026 (Dhan)
  - EOD 2015-2026 sab. Sirf 2015-16 1-min nahi (monthly era, EOD se hoga).
- User ka "10 saal genuine A-to-Z har expiry test" ab data-level me POSSIBLE: 2017-2026 = ~9.5 saal 1-min + 2015-16 EOD.
- Next: exp441 = 2017-2026 full-tenure king-day premium backtest (fixed-strike, pre-registered 4 tests, costs model).

## exp440b: MASTER DATA MAP record kiya (reset-proof)
- User order: sabse pehle sara data record karo taki ghum na jaye.
- bot2/harness/data/DATA_MAP.md = SAARE 11 datasets ka inventory — location, coverage, size, format (bug-notes: rolling-ATM #24, dd-mm-yyyy, ISO-expiry switch), exact re-download commands (Zenodo 10899828 keyless / Kaggle ayushsacri / DhanHQ repo Ved-Aghera-15 / NSE bhavcopy script), git-tracked ya nahi.
- Total on-disk: ~12.2GB premium+price data = 10y KING DAY stack complete.

## exp441a: DEEP KNOWLEDGE ROUND — "expiry din profit kaise banta hai" (user order: pehle padhai)
- Repo vault: 1,672 YouTube transcripts mined (expiry/theta/gamma/pin/decay) → 50 top files; books Kaeppel+Gatheral ledgers.
- YouTube jackpot: **Hunmagenius Method (dzvH5_3y1Ps) = Mahesh Chandra Kaushik** — Honma weekly-candle, NIFTYBEES ETF CASH, no-SL, 12-part capital, 3% target. SACH: khud video me 3x bola options/intraday me USE MAT karo. Sirf 3 kernels humare liye: weekly-candle direction filter, chhota target, capital slicing.
- Ravi Bhatt masterclass: expiry din = volatility high = risk+reward dono high; overnight theta ek din ka pura; intraday buying > carry.
- Internet (cited): SEBI FY22-24 = 93% losers ₹1.8L cr | Zerodha NIFTY decay test = 30% morning/22% midday/~48% AFTERNOON collapse | Ni-Pearson-Poteshman JFE-2005 = expiry closes strike pe cluster (pinning proven, India me 35-45% within-50pts = weak) | 0DTE = MM net gamma predicts intraday vol; last-hour gamma cascades.
- Output: bot2/harness/data/exp441_knowledge.md — 4 profit engines (theta/gamma/pinning/vol-crush), buyer ke sirf 3 raaste, exp441 test-design: T5 morning-momentum, T6 afternoon-lottery, T7 pin-measure (apne 10y data pe), entry-window slicing + 13:00 time-stop variants.

## exp441b: YOUTUBE VAULT FULL MINING — A-to-Z, kuch na bacha ✅
- User order: saara YouTube deep-learning, jab tak naya na mile autopilot.
- 1,672 transcripts scanned → 230 options-heavy → 169 rule-bearing SAB reviewed (889 rule-sentences extracted). 1,442 non-options files = verified noise.
- 12 NAYE concepts (N1-N12): condition-triggered entry (time-algo trap), gap-day 9:35 delay, structural exits (Supertrend/trail/70-30), OI-momentum (Kaggle data me per-minute OI HAI → T8 naya test), 25% tight SL, last-1.5h vol spike, range-trap filter, expiry longer-moves, event IV-crush, Hunmagenius expiry-rotation, ICT note-only, Jane Street opening-engineering caution.
- Output: exp441b_yt_adeep.md — FINAL 8-test matrix (T1-T8) × entry variants × exit variants × filters, pre-registered (multiple-testing guard).
- Vault status: EXHAUSTED for options/expiry content.

## exp441b2: MINING ARTIFACTS reset-proof record (user order: sab record pehle)
- /tmp ke 4 mining artifacts repo me copy: bot2/harness/data/yt_mining/ (opt_files_230, rules_digest_889, top25, snips) — COMMITTED.
- DATA_MAP.md me #12 (yt_transcripts vault, committed) + #13 (yt_mining) rows add.
- Ab poora knowledge-chain safe: vault → mining artifacts → exp441_knowledge.md → exp441b_yt_adeep.md → 8-test matrix. Sandbox reset pe bhi kuch nahi ghumega.

## exp441c: YOUTUBE CHUMA — 33 USER CHANNELS (listing COMPLETE, transcripts in-progress)
- User ne 33 channels diye (31 handles + 2 singles). Repo ka YT_JUGAD_PLAYBOOK.md system use kiya (user ka point sahi tha — naya mat banao, existing chalao).
- LISTING ✅ COMPLETE: 31 handles -> 29 zinda + 2 dead (ruchirguptatradingandinvesting, Trademintt = YouTube pe 0 videos). **24,223 UNIQUE VIDEOS** (videos+shorts+streams tabs, dedupe). Top: Quantsapp 4,115 | TradeWithVikas29 2,268 | wisetrader2020 1,993 | abhayvarn 1,868 | TradingwithGroww 1,686. Union: bot2/harness/yt_chuma/videos_union.json (committed).
- ROUTE SACH (aaj): listing = yt-dlp flat-playlist (bot-wall ke bahar) ✅ | transcripts = youtube-transcript-api control-test PASS hua tha, par phir IP sticky-block — 600s cooldown se bhi nahi khula. chocolatemoo (pichli baar ka bulk route) = 403 dead. obscura/mirrors/kome = dead.
- Background fetcher chal raha hai (60s gap, 1800s cooldown ladder) — block-windows me transcripts aate rahenge, resume-safe (fetch_done.json). Vault: 1,672 (pehle) + naye.
- USER-SIDE BULK (asli raasta): yt_bulk_user.py — Colab/PC pe tera IP, 8 threads, auto-block-backoff, retry-pass. videos_union.json + script dono repo me pushed. Chalane ke baad transcripts zip karke chat me upload — main vault me ingest + mine karunga.
- Next: (1) user Colab pe bulk chalaye (fastest), (2) ya sandbox fetcher window me trickle, (3) phir exp441d mining round naye transcripts pe.

## exp441c FINAL: YOUTUBE CHUMA COMPLETE — 33 channels A-to-Z ✅
- **22,844 / 24,223 transcripts (94.3%)** recovered in ~3.5 ghante, 14→7 threads, 7 batches + retry passes. Vault: 23,284 total files (purane 1,672 included).
- GULAM ROUTE (user ke purane chat se confirm): reverse-API idea → Invidious chocolatemoo captions API. Aaj ka bug-fix: **browser UA zaroori** (plain curl = 403). SSL unverified context (sandbox proxy).
- Ledger: ok=22,844 | nocaps=2,044 | short=76 | dead-fail=294 (~9.8% floor = playbook ka ~12% prediction EXACT match; bina STT impossible).
- Per-channel (examples): Quantsapp 4,115 | TradeWithVikas29 2,268 | wisetrader2020 1,993 | abhayvarn 1,868 | ThetaGainers 683 | POWER OF STOCKS 436 ... 29 zinda channels, 2 dead handles.
- Sab commits: batches 1-7 + final. Ab EXP441d = mining round (options/expiry knowledge naye 22,844 transcripts se, wahi 889-rule pipeline).

## exp441d: VAULT MINING — 23,343 transcripts indexed + rules extracted ✅
- Script: `bot2/harness/exp441d_yt_mine.py` (permanent, resume-safe — ab kabhi dobara nahi banana).
- Corpus: 23,343 files = **91.6M words** (91,593,617). Channel fix: union field `ch` use hota hai.
- Outputs: `bot2/harness/data/exp441d_index.json` (per-channel stats + top-500 scored), `exp441d_rules.json` (3,032 rule-sentences), `exp441d_digest.md`.
- Top channels by transcript count: Quantsapp 3,853 | TradeWithVikas29 2,020 | abhayvarn 1,763 | wisetrader2020 1,629 | TradingwithGroww 1,629 | ShankysTrading 1,214 | NanditaRai 1,184.
- Top options-density: Quantsapp Greeks series (score 193), straddle-premium-over-stocks (176), ITM/ATM/OTM strike-selection (165), KB Zero-to-Hero (158), Option-Chain+OI (152).
- 1,546 files not in union (purana 1,672 vault + standalone) — next pass me mapping ho sakti hai.
- NEXT = exp441e: rule-sentences se concepts N13+ nikalo, 8-test matrix (T1-T8) me merge, phir 2017-2026 king-day premium backtest (exp438 template).

## exp441e: DEEP STUDY — full corpus read + synthesis ✅
- exp441e_deep_study.py: 23,343/23,343 transcripts 100% read (resume-safe), 50,461 knowledge sentences, 12 topic digests (top-2,500 each) at bot2/harness/data/exp441e_topics/.
- This pass: 5/12 books line-studied (expiry, theta_decay, gap, strike, timing). 12/12 books studied in 2 passes (N25-N36 pass-2).
- Synthesis: bot2/harness/data/exp441e_knowledge.md — concepts N13-N24 (3:15 cutoff, 9:45 gap-delay entry, first-15min decay burst, pin-zone=OI+straddle, 2PM straddle exit, C2C stop, ATM/ITM-for-scalps, 5-min breakout trigger, OTM-only-on-momentum, theta-rate conflict note, deep-OTM counter-evidence, next-expiry rule) + T1-T8 matrix deltas.
- SACH: sab opinions, proof nahi — exp441f backtest hi judge.

## exp441f STAGE A: THE EXAM — Kaggle full-chain king-day backtest 2020-2024 ✅
- exp441f_universal.py (chunked+resume): 482/484 king days ok (243 NIFTY Thu + 241 BN Thu/Wed-era), 5,415 rows, full costs, buy-only, lot-correct.
- **WINNER (era-robust): T5 = N20 breakout-trigger ATM buy after 09:45 on NIFTY king days** — ALL 3 eras positive (Rs164/170/277 per trade), n=208, win 38%, avg +Rs187/trade, tot +Rs38.9K (1 lot). Rs7,000 start = 208/208 trades fit.
- T1 gapdown-PE (GAP-DOWN GADDAR): conditional — 2022-23 bear Rs+949/trade but 2020-21 bull negative. Regime filter chahiye.
- T4 momentum-OTM: 2/3 eras positive, 2024 negative — not robust. T2 dip-CE (DIP KA DANA): FAIL sab variants. T3 straddle: FAIL. T6 lottery: FAIL.
- Capital SACH: Rs500/2000 se ATM buy possible nahi (0-5 trades fit); Rs7,000 = poora T5 stream.
- Bugs fixed en route: symbol month = ALPHA (01JUL21) regex; pandas extract(expand=True); NIFTY lot 25/75 correction.
- Files: exp441f_trades.jsonl, exp441f_progress.jsonl, exp441f_results.json. Stage B next: dhan 2021-26 (NIFTY+SENSEX) same engine; Stage C: zenodo 2017-20.

## exp441f FINAL: Stage B + C complete — 10y combined verdict ✅
- Stage B (dhan 2021-26, NIFTY+SENSEX, 261 king days): sab positive dikha par kaggle se CONFLICT (rolling-marks vs traded) → corroborating-only.
- Stage C (zenodo 2017-20, 102 king days, sparse-data limitation): T1 FAIL (-Rs1,109), T3 FAIL.
- FINAL: sirf T5 breakout-trigger ATM (N20) robust (kaggle 3/3 eras + dhan 2/3 + SENSEX). T1 gapdown-PE = regime-conditional (sirf bear/high-IV). T2/T3/T4/T6 fail. Capital: Rs7,000 minimum (Rs500/2000 locked out).
- Files: exp441fB_*.jsonl, exp441fC_*.jsonl, exp441f_final_verdict.json.

## exp442: DEEP-DIVE EXPERIMENTS COMPLETE — inventory exhausted ✅
- E1: T5 exit X4 (2x-target else C2C else 15:25) doubles edge: NIFTY +463/trade, BN flip +1,021 (n=201).
- E2: X4 robustness — kaggle 6/6 era-cells + dhan 6/6 era-cells POSITIVE (3 instruments).
- E3: T1 NIFTY+bear50 = +686 (kaggle, n=15) / +1663 (dhan, n=28) — secondary only. E4: T2 bull50 FAIL.
- E5: pin 69%<=1step; OI-gap r=-0.214. E6: multiple sweep 1.5/2/3x all positive — structure robust, 2x best avg, 1.5x best win% (51-62%).
- CAPITAL SACH: Rs500-2000 locked out; Rs7,000 minimum viable (T5-X4). No more experiments — aur = curve-fitting.
- Files: exp442_trades.jsonl, exp442B_*, exp442c_*, exp442_results.json.

## exp444 — "Least price of the day" entry test (user idea, GO mila)
- **Design:** PAIRED — same option, same X4 exit (2x/C2C/15:25), same costs, sirf ENTRY alag. BASE = breakout entry (exp442d trade#1). D1-GOD = din-min premium entry (lookahead, sirf ceiling). D2-10/20/30 = premium 09:15-09:45 avg se 10/20/30% gire to entry (tradeable, no lookahead).
- **Data:** kaggle primary, 484 king days progress, NIFTY n=233 BASE / BN n=226 BASE.
- **RESULT — FAIL (dip entry har variant me haar gaya):**
  - NIFTY: BASE mean +₹441/trade. D2-10 +₹258 (paired diff −₹130, sirf 38% din better), D2-20 +₹158 (diff −₹132), D2-30 +₹150 (diff −₹70).
  - BANKNIFTY: BASE +₹1,049/trade. D2-20 +₹471 (diff −₹21), D2-30 +₹426 (diff −₹42), D2-10 +₹443 (diff −₹175).
  - D1-GOD (bhagwan-mode, perfect dip chuna): bhi HAARA — diff −₹92 (NIFTY) / −₹219 (BN). Matlab din ka sabse sasta point pakadne pe bhi breakout-entry se kam milta.
- **Kyun fail:** dip = option gir raha hai (knife) — girta hua premium aur girta hai; entry late = 2x target ke liye time kam; dip ke din trend signal ke against hota hai.
- **Verdict:** "Sabse saste price pe kharido" IDEA-ka sach = sasta entry me signal ki taakat nahi hoti. Breakout-entry (system v2) hi behtar. DEAD PLAY #6 registered.
- Files: exp444.py, data/exp444_trades.jsonl (1,524), data/exp444_results.json, data/exp444_progress.jsonl.

## exp445 — "against ko hathiyar banao" (W1-REVERSE + W2-VETO, pre-registered 6 tests)
- **W1-REVERSE (user idea):** ATM CE premium 09:15-09:45 avg se 10/20/30% gire -> ulta side kharido (CE gire->PE, PE gire->CE). X4 exit, full costs. W2-VETO: breakout trade skip agar signal-time premium already dip pe.
- **RESULT (484 king days, kaggle primary):**
  - **W1-10 WINNER-candidate:** NIFTY +₹481/trade vs BASE +₹429 (+12%), BN +₹1,169 vs +₹973 (+20%). Dono instruments positive.
  - Paired same-days: NIFTY +₹34/trade (49.6% better = coin-flip), BN +₹120/trade (57.4% better). Asli edge = EXTRA days (BASE jahan signal nahi diya, wahan dip ne diya): NIFTY 9 din mean +₹953, BN 13 din mean +₹2,482 — chhota n, par bada.
  - W1-20/W1-30: kamzor (edge sirf 10% threshold pe). SACH: best-of-3 selection risk — 10% wala confirm chahiye doosre dataset (dhan/SENSEX) pe.
  - W2-VETO: kuch nahi (vetoed days bhi profit me the BN pe; n=1-11, inconsistent) — DEAD.
- **Verdict:** W1-10 = PROMISING (rule nahi abhi). Yeh breakout ka REPLACEMENT nahi — extra-signal player hai. Verification pending: stage-B (dhan rolling) pe wahi 10% threshold.
- Files: exp445.py, data/exp445_trades.jsonl, data/exp445_results.json, data/exp445_progress.jsonl.

## exp445B — W1-REVERSE-10% STAGE-B CONFIRM (dhan: NIFTY+SENSEX 2021-26)
- **Design:** sirf W1-10 confirm (single pre-registered test, no re-mining) + BASE, dhan rolling ATM±10 (corroborating-only, lesson #24 rolling-stale limitation noted). 261 king days.
- **RESULT — CONFIRM FAIL (dhan pe W1-10 haara):**
  - NIFTY: W1-10 +₹2,231/trade (n=129) vs BASE +₹2,490 (n=121); paired diff **−₹502** (W1 sirf 41% din better).
  - SENSEX: W1-10 +₹1,902 (n=90) vs BASE +₹2,577 (n=89); paired diff **−₹652** (42.7% better).
  - W1-only extra days: NIFTY n=8 mean +₹5,897 (acha par n chhota), SENSEX n=1 −₹163.
- **CROSS-SOURCE SACH:** kaggle (NIFTY+BN): W1-10 > BASE. dhan (NIFTY+SENSEX): W1-10 < BASE. **Do sources disagree = rule nahi ban sakta.** kaggle wala edge best-of-3 selection + chhote extra-day n (9/13) ka combination lagta hai.
- **Verdict:** W1-10 = **FAILED CONFIRM** — System v2 me NAHI ghusega. Breakout entry hi primary rahega. (Aadha-dead: paper-trade observation list me rakh sakte, trade rule nahi.)
- Files: exp445B.py, data/exp445B_trades.jsonl, data/exp445B_results.json, data/exp445B_progress.jsonl.

## exp445C — ULTA-10 year-by-year breakdown (user poocha: "kaha kaha jeeta, ek bhi loss nahi?")
- **Saal-level SACH:** ULTA-10 ne 10/10 instrument-saal POSITIVE band kiye (kaggle NIFTY 2020-24, kaggle BN 2020-24, dhan NIFTY 2021-26, dhan SENSEX 2023-26) — koi loss-year nahi.
- **Trade-level SACH:** har saal 50-70% trades LOSS me (win% 29-52%); profit sirf isliye ki bade winners ne chhote losers cover kiye (asymmetry).
- **Muqabla SACH:** dhan pe BASE breakout ne HAR SAAL ULTA se zyada kamaya (e.g. NIFTY 2024: ₹2,531 vs ₹1,439; 2025: ₹5,309 vs ₹4,406; SENSEX 2025: ₹4,753 vs ₹4,006).
- **Verdict unchanged:** ULTA-10 = positive-but-second-best; FAILED CONFIRM khada. Breakout primary.
- Numbers: data/exp445_results.json + data/exp445B_results.json se year-group; full trades dono jsonl me.

## exp445D — "DONO DUKAN" combo (user idea: breakout + ULTA ek din me dono)
- **Test:** same din BASE breakout + W1-10 ULTA dono trade (aggregation, no new parameter). Overlap check entry/exit times se.
- **TWIST (timing):** ULTA signal breakout se PEHLE aata hai (kaggle 455/455 din overlap; dhan 199/210). Matlab "pehli dukan ka profit doosri me lagao" nahi chalega — ULTA ki dukan SUBAH pehle khulti hai, breakout baad me. Saath me chalana = double capital chahiye.
- **P&L SACH (agar dono chala sako):** kaggle combo ₹1,467/din vs BASE akela ₹695/din (2.1x); dhan combo ₹4,488/din vs ₹2,527/din (1.8x). Combo total: kaggle ₹7.08L vs ₹3.16L; dhan ₹9.90L vs ₹5.31L (2020-26, full costs, lot-fixed).
- **Kadwa:** kaggle me 54% dino pe DONO trade loss hue (244/455) — combo ke drawdown din gehre hote hai. ULTA akela BASE se kam/din kamata hai, par ADD karne pe total badhta hai (positive expectancy additive).
- **Verdict:** DONO DUKAN = total-profit me jeet (2x), par (1) capital 2x chahiye (₹7k pe tight), (2) saath-loss din aam hai. Rule-candidate: "capital ho to breakout + ULTA dono, capital kam to sirf breakout". Paper-trade observation me ULTA timing confirm karna hoga (rolling-mark stale limitation).
- Files: exp445_trades.jsonl + exp445B_trades.jsonl aggregation (inline).

## exp446 — BOT-1 ke baked rules ko KING DAYS pe port kiya (user order: "if any one identifies market")
- **Port set (Bot-1 SACH_CARD PASS list se, faithful):** R1 wmorning(winter first-hour block), R2 crashfade(PE on prev-day ≤−3%), R3 upgap(PE on prev-day ≥+2% before 13:00), R4 callblock(CE after 13:30), R5 doji(1-min), R6 no_csd(1-min flip), R7 rsi_block(75/25), R8 round_near(100-pt level ±25 NIFTY/±100 BN). Not-portable documented: m15-combo, barsfriend modules, greek-mults, dow/lunch (Bot-1 rejects).
- **KAGGLE (459 BASE trades, mean +₹740):**
  - **R8 round_near = SABSE BADA SIGNAL:** near-round n=340 mean +₹830 vs far n=119 +₹484 (delta +₹345).
  - R2 crashfade INVERTED: crash-prev-day PE trades n=10 mean +₹3,688 (best trades!) — block karna nuksan. (Bot-1 doji-lesson repeat.)
  - R3 upgap: n=6 mean −₹292 → block saves (chhota n).
  - R5 doji n=9 +₹316 delta; R7 rsi_ext n=131 delta −₹68 (block mild-helps); R1 wmorning delta +₹39 (block HURTS); R4 callblock +₹106 (no); R6 no_csd never-triggered.
- **DHAN CONFIRM (210 BASE trades, mean +₹1,538):** R8 round_near CONFIRMED — near +₹1,807 (n=155) vs far +₹778 (n=55), delta +₹1,029. R3 upgap direction same (n=2). R2 crashfade same-inverted (n=1).
- **VERDICT: Bot-1 ka ROUND-NEAR (chumbak) rule Bot-2 king days pe dono datasets me identify karta hai — expiry-day spot 100-pt level ke paas ho to breakout trade ~2x behtar (kaggle +₹345, dhan +₹1,029/trade delta).** Ye pinning measurement (69% max-OI ke paas close) se bhi match karta hai. Baaki rules: no/inverted/tiny-n.
- Files: exp446.py, exp446B.py, data/exp446_features.jsonl (459), data/exp446_results.json, data/exp446B_features.jsonl (210), data/exp446B_results.json.

## exp446-FIX — CORRECTION (SACH discipline): R8 round_near artifact tha
- **Galti:** BN/SENSEX me ±100 threshold = poora 100-pt interval → har trade "near" ban gaya. Pichla "+345/+1029 delta" BN-all-true + SENSEX-all-true se contaminated tha.
- **NIFTY-only sach (±25, sahi naap):** kaggle near +₹395 (n=114) vs far +₹484 (n=119) = delta **−₹89**; dhan NIFTY near +₹769 (n=66) vs far +₹778 (n=55) = delta **−₹9**. Saal-dar-saal mixed (2021/2023 near jeeta, 2020/2022/2024 door jeeta).
- **FINAL VERDICT: ROUND-NEAR = NO SIGNAL on king days.** Bot-1 ke port-kiye saare rules (R1-R8) me SE KOI bhi king-day market identify nahi karta. R2 crashfade inverted (crash-prev-day PE trades best — block karna nuksan), R3 upgap tiny-n observe, baaki no/tiny-n.
- **Seekh #25:** threshold = instrument-scale se match hona chahiye (BN/SENSEX 100-pt step pe ±100 = trivially-true); split-report hamesha per-instrument verify karo, aggregate mixed-instrument delta fraud bana sakta hai.
- Breakout entry (System v2) as-is primary — koi Bot-1 import nahi.

## exp447 — YOUTUBE KI HAR UNTESTED SEEKH KA BACKTEST (pre-registered 10, koi bahana nahi)
- **A1-N14 (gapdown-PE 9:45 entry):** FAIL — +₹376 (n=22, win 23%) vs locked 9:20 bear50 +₹686. Settlement-wait nuksan deta.
- **A2-N15 (window 10:00+, decay-burst avoid):** MARGINAL — NIFTY +₹493 vs +₹441 (n=80 subset), BN +₹1,032 vs +₹1,049. Rule nahi.
- **A3-N17 (straddle + 2PM profit-book):** FAIL — phir bhi negative (−₹34 NIFTY, −₹364 BN). Straddle har exit me dead.
- **A4-N24 (afternoon = next-expiry buy):** NOT-TESTABLE — kaggle files me sirf near-expiry options hai (0 rows); dhan bhi rolling near-only.
- **A5-N26 (straddle-VWAP filter):** FAIL as skip-filter — vetoed days bhi POSITIVE the (NIFTY +₹406, BN +₹901). Skip = ₹57k/₹120k total ka nuksan. Video ka claim data me sahi direction dikhata hai (vetoed kam kamate) par positive-EV trade skip karna = paisa jalana.
- **A6-N29 (candle-low SL):** FAIL — mean gir gaya (+₹116 vs +₹441 NIFTY), win% 16%. Candle-SL winners jaldi kaat deta.
- **A7-N30 (pure candle-trail):** FAIL — dono NEGATIVE (−₹27, −₹44). Trail-only exit 2x/C2C se kamzor.
- **A8-N35 (3PM hard exit):** FAIL/marginal — +₹415 vs +₹441, +₹982 vs +₹1,049 (late winners kat-te hai).
- **A10-N19 (1-strike OTM vs ATM):** FAIL — +₹47 vs +₹441 NIFTY; +₹234 vs +₹1,049 BN. ATM hi raja, OTM har door pe zehar.
- **A9-N33 (budget-day skip):** n=1 trade (2024-02-01, −₹96) — test nahi ho sakta (tiny-n).
- **HONEST NOT-TESTABLE:** N32 (IV series data nahi), N34 (system already compliant: no-averaging, fresh-signal re-entry).
- **GRAND VERDICT: 10 me se 9 test hue — SIRF 0 PASS. YouTube ki bachi-hui seekho me koi hack nahi tha. X4/ATM/9:20/breakout (System v2) har variant se behtar nikla.** YouTube corpus ab FULLY tested: N1-N36 me se jo data me test ho sakta tha, sab ho gaya.
- Files: exp447.py, data/exp447_trades.jsonl (3,366), data/exp447_results.json, data/exp447_progress.jsonl.

## exp448 — USER-ORDERED: N34 averaging + N32 IV (IV khud nikala) + A9 events + A4 next-expiry
- **T1-N34 AVERAGING-DOWN (premium 50% gire to 1 lot aur): CATASTROPHIC FAIL — video 100% SAHI tha.** Jinhone average kiya: NIFTY 139 trades mean −₹629 **win 0.0%**; BN 152 trades −₹1,658 **win 0.0%**. Paired diff −₹687/−₹1,766, avg better 0/291 din. Expiry-day pe averaging-down = HAR BAAR loss. N34 ab backtest-confirmed rule (system already compliant).
- **T2-N32 IV FILTER:** IV ka direct data kisi repo/source me NAHI mila (NSE EOD me IV column nahi) — IV khud compute kiya (Black-Scholes, ATM-CE premium + spot, 0DTE T). Claim direction CONFIRMED: IV-cold trades NIFTY +₹473 (n=203) vs IV-hot +₹218 (n=30); BN +₹1,081 (n=208) vs +₹678 (n=18). PAR hot days bhi positive → skip = paisa jalana. SIZE-booster candidate (cold = bada lot), rule nahi. Caveat: IV proxy BS-hai, exchange-IV nahi.
- **T3-A9 EVENT DAYS:** 37 known event days (5 budget + 2024-06-04 election + RBI MPC decisions, RBI press releases se). Kaggle: on-event n=16 mean +₹556 vs off +₹701 (positive!, dhan n=3 +₹2,292 vs +₹2,530). Video ka "event day skip" = data me justify nahi (positive-EV din skip karne se total kam). n chhota — observe-only.
- **T4-A4 NEXT-EXPIRY:** 1-min next-expiry data kisi keyless source pe NAHI mila (kaggle near-only, dhan rolling near-only). NSE EOD (banknifty-only, nifty EOD hai hi nahi) se honest approximation: same ATM strike, open→close — NEXT-expiry −₹701/trade vs CURRENT −₹1,792 (NEXT 71% din better, n=193). Video ka theta-shield direction sahi, par humara X4 intraday system current-expiry pe +₹1,048 deta hai — hold-to-close me hi next-expiry bachav karta hai. Rule nahi.
- **GRAND VERDICT: N34 = CONFIRMED (averaging zehar, 0% win); N32 = direction-real par sirf size-booster candidate; A9 = skip unjustified; A4 = intraday ke liye current-expiry hi sahi.** YouTube N1-N36 ab 100% covered (test ya honest-not-possible).
- Files: exp448.py, exp448b.py, data/exp448_trades.jsonl (1,376), data/exp448b_trades.jsonl (193), data/exp448_results.json, data/exp448b_results.json, data/exp448_progress.jsonl.

## exp449 — WATCH-LIST #1 (IV-cold size-booster) + #5 (10:00 window) TESTED (user order)
- **#5 A2-N15 (10:00 ke baad window): FAIL.** Paired same-signal days: NIFTY diff −₹44/trade (46% better = coin-flip), BN +₹204 (45%). Rule apnao = NIFTY total −₹63k, BN −₹159k (65% trades 10:00 ke baad dobara fire nahi hote — wo paisa miss). Har saal NIFTY rule-total < BASE. DEAD.
- **#1 IV-cold 2x-lot booster: FAIL AS EDGE — ye chhupi hui leverage nikli.** Booster total NIFTY +₹198.8k vs 1-lot +₹102.7k (+94%), BN +₹461.8k vs +₹237.0k (+95%) — har saal green. PAR comparison: "hamesha-2x" = +₹205.3k / +₹474.0k — pure leverage SE BHI ZYADA! IV-filter ka apna contribution = hot-30/18 din ke 1x rehne se worst-day thoda soft (−₹634 vs −₹884 NIFTY; −₹1,858 vs −₹3,027 BN) par total kam. SACH: IV-cold koi naya edge nahi — 2x leverage ka knob hai (E9 dynamic-lots me already covered, user capital se control karta hai). WATCH-LIST se DOWN.
- **Verdict:** Dono watch-items ka verdict aa gaya — koi System v2 me nahi ghusega. Watch-list ab: ULTA-10 (paper-observe), events (paper-observe), dono-dukan (capital-dependent).
- Files: analysis inline on data/exp447_trades.jsonl + data/exp448_trades.jsonl (IV-MEASURE rows).

## exp450 — UNLIMITED king-day trades: PART-A (calls) vs PART-B (puts) + WIN/LOSS CAUSE MAP (user order)
- **Setup:** unlimited re-entry trades/din (box=last-30-min, window 09:50-14:30, cap-15 sanity, X4 exit, full costs). 2,602 trades (A: 1,274 / B: 1,328), 484 king days.
- **PART-A (calls):** mean +₹250/trade, win 17.9%. **PART-B (puts):** mean +₹249, win 18.0%. **Side farak nahi karta — call=put symmetric.**
- **CAUSE MAP (dono parts me same, ye hi asli secrets hai):**
  1. **TRADE-NUMBER = sabse tez cause:** #1 +₹702/₹840 (win 36-40%) → #2 +₹469/₹340 → #3 +₹189/₹279 → #7 se NEGATIVE. Trade #4+ = junk. (E7 ka max-3 rule aur bhi strong confirm.)
  2. **TIME:** 9:50-10:30 slot = king (+₹533/₹616, win 30-31%) → shaam tak +₹67 girta hai.
  3. **TREND-DAY vs CHOP = sabse bada split:** chop din +₹19/₹67 (win 8-11% = loss-factory); trend din +₹540/₹489 (win 27-30%).
  4. **DIRECTION-ALIGNMENT (retrospective, lookahead-wala naap):** CE up-din pe +₹755 (40%) vs down-din +₹82 (9%); PE down-din +₹763 (38%) vs up-din +₹6 (6%). Trend ke SAATH = sab paisa, against = zero.
  5. **GAP (live-usable):** gap-down din CE bhi chamka (+₹519 vs gap-up +₹146) — V-reversal.
  6. **PREMIUM:** cheap-premium = sabse kharab (+₹66/₹73), rich = best (+₹1,168) — din ke move ke baad hi premium banta hai (lookahead element).
- **NAYA CANDIDATE (live, no-lookahead):** entry ke waqt spot-vs-open direction se alignment filter (din abhi tak upar hai to sirf CE signals, neeche to sirf PE) — retrospection version itna strong hai ki live-version test karna hi padega (exp451 candidate).
- Files: exp450.py, data/exp450_trades.jsonl (2,602), data/exp450_causes.json, data/exp450_progress.jsonl.

## exp451 — LIVE direction-alignment filter (exp450 cause #4 ka no-lookahead version)
- **Design:** CE sirf jab spot >= open*(1+thr), PE sirf jab spot <= open*(1-thr); thr = 0/0.1%/0.25% pre-registered. BASE vs filtered, X4, full costs.
- **RESULT — FAIL:**
  - L1-0: BASE ke barabar-barabar (0 veto — breakout khud hi aligned hota hai; CE break = price upar).
  - L1-0.1: vetoed 58/57 trades ka BASE mean +₹307/+₹951 (positive!) — skip = NIFTY −₹17.8k, BN −₹54.2k.
  - L1-0.25: kept mean high (+₹549) par total collapse — vetoed din +₹355/+₹1,106 de rahe the. NIFTY −₹46.2k, BN −₹117.2k.
- **Kyun fail:** retrospective cause-map pura DIN ka direction janta tha; live version sirf "abhi tak" janta hai — aur veto hone wale counter-trend trades bhi chhota-positive kamate hai. Breakout signal me direction-alignment pehle se built-in hai (upar ka break = taakat).
- **Verdict:** exp450 ka cause #4 = knowledge, live-rule nahi. Alignment filter DEAD. System v2 unchanged.
- Files: exp451.py, data/exp451_trades.jsonl (1,485), data/exp451_results.json, data/exp451_progress.jsonl.

## exp450b — USER ka "dono-side unlimited" system = PART-A+PART-B union (re-view, no new run)
- Union: har breakout pe side-matching option (upar->CE, neeche->PE), unlimited — 2,602 trades, **+₹6.49L total**, har saal green (₹85k-179k), 68% profit-din, avg 5.5 trades/din, worst-din −₹3.2k.
- PAR max-3 subset: 1,212 trades = +₹6.05L (99% of total, aadhe trades, per-trade +₹499 vs +₹249). Trades 4+ (1,390) = sirf +₹43.8k.
- Verdict: dono-side chalta hai ✅ par max-3 raja (same paisa, aadha capital/risk). Unlimited = watch-list (capital ₹15k+).

## exp452 — UTAR-CHADHAV CODE (user order): zigzag swing anatomy, 484 king days, 2,102 swings
- **Method:** zigzag detector 5-min closes, thresholds 0.3% & 0.5%; consecutive swing pairs (DOWN->UP n=1,026+334; UP->DOWN n=1,074+349).
- **SACH CAVEAT:** zigzag me "down ke baad up aata hai" BY DEFINITION hota hai (swing tabhi khatam hota jab price thr% recover kare) — next>=same=100% tautology hai, discovery nahi. Asli info anatomy me hai.
- **SWING ANATOMY (median, 0.3% thr):** DOWN swing = −0.55% se −0.59% (NIFTY −0.56 / BN −0.58), 23 bars ≈ 115 min; bounce = fall ka ~93% (ratio 0.93), 21 bars. UP swing = +0.55%, 20 bars; drop = ~99% of rise, 25 bars (girawat uchhle se thoda slow — rise->bottom 25 vs fall->bottom 21 bars).
- **0.5% thr:** DOWN = −0.81 se −1.02%, 30 bars (150 min), bounce 94%; trend-din swings bade (−1.02 vs chop −0.81 — partly circular conditioning).
- **INSTRUMENT:** BN swings NIFTY se ~4-8% bade (point-wise bade, % me similar).
- **TRACK CODE (practical):** last-30-min high se 0.3% girawat median 0.55-0.6% tak jaati hai (~2x), ~115 min me bottom; uske baad ~93% wapas. Matlab: 0.3% counter-move pe "bottom pakadne" ki jaldi mat karo — median fall 0.55%+ tak chalti hai; bounce ka size fall ke ~93% ke aas-paas expect karo. Ye description hai, trade-rule nahi (trade-test alag pre-registered hoga).
- Files: exp452.py, data/exp452_swings.jsonl (3,486), data/exp452_results.json, data/exp452_progress.jsonl.

## exp453 — SWING-CODE TRADE RULE backtested unlimited both-side (user order)
- **Rule (exp452 track-code ka live version):** spot <= rolling-30min-high*(1-0.5%) -> CE; spot >= rolling-30min-low*(1+0.5%) -> PE; X4 exit, sequential, cap-15/day. Variant 0.7%.
- **RESULT — POSITIVE (dono variants, har saal green):**
  - **SW-0.5:** 3,021 trades, +₹173/trade, **total +₹5.22L**, win 18.2%, 52.5% profit-days. Saal-wise sab positive (₹60k-147k).
  - **SW-0.7:** 1,729 trades, +₹226/trade, +₹3.90L, win 19.1%, 49.4% profit-days.
- **BADA SEEKH — CHOP-DIN SPECIALIST:** swing-rule chop dino pe +₹319 (29% win, 0.5%)/ +₹594 (36% win, 0.7%) kamata, TREND dino pe sirf +₹128-154. Breakout system ka EXACT ULTA (wahan trend +₹540, chop +₹19). Matlab: **breakout = trend-day ka hathiyar, swing-code = chop-day ka hathiyar — complementary pair.**
- **Muqabla:** unlimited breakout +₹6.49L (mean +249) > swing +₹5.22L (mean +173) — swing-code akele bhi profit-generator hai, par breakout se kam. Dono ka combination (capital ho to) = trend-din breakout + chop-din swing — candidate, capital 2x ka sawal.
- Caveats: win% 18-19% (asymmetry-driven, sab premium-buy systems jaisa); rolling-30min-high definition trigger-implementation par depend karta hai; T4 (1300-1430) trades sabse zyada (1,608) par mean sabse kam (+₹74) — shaam ka swing-system kamzor.
- Files: exp453.py, data/exp453_trades.jsonl (4,750), data/exp453_results.json, data/exp453_progress.jsonl.

## exp454-BAKE — pass-hue rules permanent bake (user order: "jo rules pass hue woh bake karo")
- **BAKED (BOT2_MASTER.md me naya "BAKED RULES" section):**
  1. BREAKOUT KING (trend-din system) — main play.
  2. MAX-3 dono-side cap (exp450b: 99% profit 3 trades me, unlimited BAN).
  3. SW-0.5 swing-code (exp453: chop specialist, STRICT 1-lot — 3 lot worst din 91% capital).
  4. Sizing table (₹15k = breakout 3-lot + swing 1-lot; ₹7k< = breakout 1-lot).
- **BAN list bhi bake:** N34 averaging (0% win), least-price entry, ULTA-10 standalone, alignment filter, 9 YouTube rules, unlimited trades.
- **Watch-list (bake nahi):** IV-cold size-booster, event-day-skip-unjustified, dono-dukan combo ₹15k+, ULTA paper-observe.
- Files: bot2/BOT2_MASTER.md (BAKED RULES section). Koi naya test nahi — sirf records.

## exp455 — LOSS AUTOPSY of baked systems (user order: "losses kahan hue, reason kya miss hua")
Autopsy-only (descriptive, in-sample) — koi naya rule bake NAHI hua; candidates neeche.
- **BREAKOUT max-3 (1,212 trades, +₹6.05L):** 870/1212 trades (72%) lose, avg −₹134, worst −₹2,216. Gross win +₹7.21L vs gross loss −₹1.16L — profit = kuch bade jeet, losses chhote-frequent (asymmetry hi engine hai). Loss-days 209/471 (44.4%), **max 7 loss-days streak**. Loss-day profile: chop 150 din avg −₹313, trend 59 din avg −₹460. Chop = loss factory (86.6% chop-trades lose; chop total +₹72k vs trend +₹532k). Time: A2 (10:30-11:30) worst 77.3% loss-share.
- **SWING SW-0.5 (3,021 trades, +₹5.22L):** 2,470 trades (82%) lose, avg −₹183, worst −₹2,662. Loss-days 202/425 (47.5%), streak 7. **KAUFNAAK: trend-din losses = 130 din avg −₹935 (sum −₹1.22L of −₹1.41L total)** vs chop avg −₹266 — swing ka asli nuksan strong-trend dino pe counter-trade hai. T2 (10:30-11:30) worst 86.1% loss-share. Worst days sab BANKNIFTY.
- **COMBO day-level:** 417 common dino me dono lost sirf 70 (16.8%), dono won 128 (30.7%); combo worst day −₹2,820; combo total +₹11.27L. Diversification kaam kar rahi hai.
- **CANDIDATES (pre-registered test baaki, abhi bake nahi):** (1) swing par trend-din-veto (intraday pehchan chahiye), (2) 10:30-11:30 window dono systems weakest, (3) BN swing loss-size bada — sizing tweak.
- Caveat: in-sample autopsy — jo filter isme dikhe wo OUT-OF-SAMPLE/second-source confirm ke bina bake NAHI hoga (multiple-testing discipline).
- Files: exp455.py, data/exp455_results.json.

## exp456 — SWING trend-day VETO test (exp455 autopsy candidate #1, user: "karo")
Pre-registered: V1 full-veto / V2 dir-veto @ 0.3% & 0.5% intraday move threshold (09:20-anchored, no lookahead). BASE = SW-0.5 exact re-run sanity anchor.
- **Sanity: BASE +₹521,731 / mean +172.7 = exp453 ka exact match ✅**
- **VERDICT: TREND-VETO FAIL.** V1-0.3 +₹402k, V1-0.5 +₹362k, V2-0.3 +₹472k, V2-0.5 +₹431k — sab BASE (₹522k) se peeche. V1-0.5 per-trade +₹309 (vs +₹173) behtar par total −₹160k kam.
- **Kyun fail:** autopsy me trend-din LOSS-day avg −₹935 dikha tha, par wahi trend dino swing ke BADE jeet bhi dete hai (bounce-93% catch) — veto dono kaat-ta hai. Trend-day losses edge ki keemat hai.
- Baaki 2 candidates bhi same data pe test: T2-window veto FAIL (438k vs 522k, loss-days worse); instrument-split = BN per-trade 3x behtar (+230 vs +78) par BN-only total kam — veto nahi, sizing knowledge.
- **FINAL: SW-0.5 as-is stays king; autopsy ke 3/3 candidates FAIL — koi naya rule nahi.** Swing ka 82% losing-trades wala structure asymmetric-payoff design hai, bug nahi.
- Files: exp456.py, data/exp456_trades.jsonl (11,922), data/exp456_results.json, data/exp456_progress.jsonl.

## exp457 — DEEP CHUK-HUNT: losers ki surgery (user: "hum kaha chuk gaye?")
Autopsy of all losing trades (swing SW-0.5 3,021 / breakout max-3 1,212) — exit-anatomy + cost-split + revenge + cap/day-stop sims.
- **SACH #1: direction galat nahi tha.** Swing losers me 97% (2,142/2,470) C2C pe exit ratio 0.75-0.999 (premium entry se bas thoda niche, exit ≈ entry). Crash losers sirf 4/2,470 (<0.25 ratio). 15:25 force-exit losers sirf 72 @ avg −₹24. Market rasta nahi diya, maar nahi paada.
- **SACH #2: loss = 85% price-drib + 15% kharche.** Total swing loss ₹4.51L = ₹3.84L price-drib (avg ₹155/trade) + ₹67k costs (avg ₹27). Har adhoora probe ≈ ₹183 (swing) / ₹134 (breakout).
- **SACH #3: revenge poison NAHI.** Loss ke baad agla breakout trade bhi +₹224 mean; din ka pehla trade loss ho to bhi din +₹356 average (trades 2-3 recover karte hai).
- **SACH #4: late trades = repair-crew.** Cap-sweep: cap-3 +₹392k / cap-5 +₹421k / cap-8 +₹446k / cap-10 +₹469k / cap-15 (BASE) +₹522k — kam cap = kam total. Aur WORST-DAY cap kam karne pe BURA: cap-10 worst −₹9,276 vs cap-15 −₹4,565 — late trades disaster-din ko recover karte hai; cap ghatane se loss LOCK ho jata hai. Over-trading chuk nahi, recovery-engine hai.
- **SACH #5 (ek ASLI chuk — sim vs live gap):** disaster dino me din ka running loss −₹9k+ tak gaya tha late-recovery se wapas −₹4.5k pe aaya. LIVE me hukumnaama ka 20% day-stop beech me rok dega → recovery miss. DAY-STOP sim: stop-3000 → total +₹491k (sirf −6%), 19 stop-days, worst-day −₹3,596; stop-5000 → +₹510k, worst −₹6,401. **Day-stop = live-compatible protection, ~6% profit ki keemat — BAKE-CANDIDATE (user confirm baaki).**
- Files: analysis inline (exp456/exp450 trade files se), results is entry me. Koi naya script nahi.

## exp458-BAKE — DAY-STOP ₹3,000 permanent (user: "hanji kardo")
- BOT2_MASTER.md BAKED RULES me #5 add: din ka running loss −₹3,000 -> trading band us din. exp457 proof: −6% total cost, worst-day −₹3,596, 20%-hukumnaama compatible. Override kabhi nahi.

## exp459 — CHUK-FIX comparison: kya disaster-day chuk sudhar ke IMPROVEMENT milta? (user question)
Pre-registered size-reduction variants (trade-level recompute, V.cost exact, 5yr):
- **SWING:** BASE 521,731/worst −4,565 | S1 dyn-half-size @−1500 → 493,202/−3,284 | S2 ratchet-half → 490,739/−3,486 | S3 ratchet+stop-3000 → 478,909/−3,229 | baked day-stop-3000 → 491,101/−3,596.
- **BREAKOUT:** fixes FREE (max-3 rarely reaches −1500: 605k ≈ 605k) — day-stop/half-size breakout ko chhed-ta nahi.
- **VERDICT: KOI FIX IMPROVEMENT NAHI DETA — sab total GHATAATE hai (−5 se −8%).** Chuk fix = insurance ki keemat, profit-engine upgrade nahi. Best variant S1 (dyn half-size) baked day-stop se marginal behtar (total +2.1k, worst +312) par complexity badalti hai aur hard-cap ki pakki suraksha chali jaati — **baked DAY-STOP ₹3,000 as-is rahega.** Loss-reduction ka ye parametrization khatam: ab is chuk ka koi aur fix test nahi hoga (multiple-testing discipline).

## exp460-BAKE-REMOVE — DAY-STOP ₹3,000 hata diya (user: "hata do" after seeing before/after)
- User ka faisla: profit-max > suraksha. BOT2_MASTER.md me BAKE #5 ab REMOVED-marker ke saath (koi galti se wapas na laga de).
- Baked rules ab wapas 4 (breakout / max-3 / swing-1lot / sizing). Risk disclosed: worst-day −₹4,565 = 30% of ₹15k.
- Numbers preserved: day-stop-3000 sim = +₹491,101/worst −3,596 (exp457/459) — wapas lana ho to proof ready.

## exp461 — BUYER/SELLER PROXY test: futures OI+price quadrant at trade entry (user: "karo")
Data: futures 1-min OI+volume (kaggle 2020-24). State at entry (30-min window, ±0.1% price/OI thresholds, no lookahead): LONG_BUILD / SHORT_COVER / SHORT_BUILD / LONG_UNWIND / NEUTRAL. Annotated saare 4,233 trades (breakout max-3 + swing SW-0.5).
- **BREAKOUT: saare states POSITIVE** (mean +₹353-653); fight-states (CE in SHORT_BUILD / PE in LONG_BUILD) sirf 15/1212 trades — breakout apne aap OI-aligned hota hai. Koi veto-material nahi.
- **SWING: saare states POSITIVE** (mean +₹121-230). CE-in-SHORT_BUILD (n=864, mean +₹114) = "fresh sellers ke against CE" bhi net positive.
- **VERDICT: NO EDGE — OI-state filter/improvement nahi ban sakta.** System har buyer/seller regime me profit karta hai; koi loss-zone quadrant nahi. Step-2 veto sim trigger NAHI hua (pre-registered condition fail).
- Proxy-sach: asli tick order-flow nahi hai, ye OI-proxy hai — aur wo bhi yahan kuch naya nahi boltа. "Buyer/seller dekh ke shortcut" = nahi mila; jo hai wo already har regime me kaam kar raha hai.
- Files: exp461.py, data/exp461_trades.jsonl (4,233), data/exp461_results.json.

## exp462 — ALL-DAYS test (user: "ye system all day may try kar") — breakout + swing on EVERY trading day (2,406 dino, 29,437 trades, 2020-24)
Engines exact (exp450 breakout / exp456-BASE swing), king-filter removed. King-subset sanity: BRK ₹648,814 = exp450b ✓, SW ₹521,731 = exp453/456 exact ✓.
- **BREAKOUT unlimited:** ALL +₹13.9L (₹600/din, 61.6% loss-days, worst −₹8,478) | KING ₹6.49L (**₹1,378/din**, 31.8% loss-days, worst −₹3,249) | NONKING ₹7.43L (₹402/din, 69.2%, worst −₹8,478).
- **BREAKOUT max-3:** ALL +₹16.7L total (zyada total!) par ₹722/din, **71.5% loss-days** | KING ₹6.05L, ₹1,284/din, 44.4% | NONKING ₹10.7L, ₹579/din, **78.4% loss-days**.
- **SWING:** ALL ₹7.06L (₹337/din) | KING ₹5.22L (**₹1,228/din**, 47.5%) | NONKING ₹1.85L (₹111/din, 70.5%, **worst −₹17,327!!**) — swing non-king pe 11x kharab + catastrophic tail.
- **VERDICT:** (1) **KING-DAY EDGE CONFIRMED quantitatively** — expiry-din per-day profit breakout 2.2x / swing 11x non-king se zyada; theta+gamma expiry-din ka asli moat. (2) All-days = zyada TOTAL par diluted efficiency + 70%+ loss-days + bade tails — system survive karta hai (breakout) par king-focus behtar. (3) **SWING = sirf KING-days (BAN non-king, worst −₹17.3k).** (4) Breakout all-days = watch-list ₹25k+ capital tier (positive ₹579/din, worst −₹2,817 theek).
- Files: exp462.py, data/exp462_trades.jsonl (29,437), data/exp462_progress.jsonl.

## exp463 — PART-A/PART-B cause anatomy on NON-KING days (user order: exp450 ka mirror "g day chor ke baki days pe")
Source: exp462 BRK-ALL non-king subset (11,753 trades, 1,848 dino). Same pre-registered buckets as exp450.
- **PART-A (CALLS): +₹3.16L, mean +₹52** — jeet: sirf 324 trades (+₹10.27L!, win avg ₹3,169) | haar: 5,766 (−₹7.11L).
- **PART-B (PUTS): +₹4.28L, mean +₹76** — jeet: 330 trades (+₹11.91L, win avg ₹3,610) | haar: 5,333 (−₹7.64L). Non-king pe puts calls se behtar (mean +76 vs +52).
- **JEET KA CAUSE (dono part me same 4 cheez):** (1) din ka PEHLA trade (#1: +₹399-512/trade), (2) SUBAH A1-A2 (₹283-332/trade; A3-A4 negative!), (3) TREND din (+₹224-293), (4) RICH premium (win avg ₹4,650-5,445 — bade premium = asli move ka maal).
- **HAAR KA CAUSE (dono me same):** (1) CHOP din (−₹73-83/trade, combined −₹5.3L!!), (2) trade 4+ (−₹46-51/trade, combined −₹3.26L!!), (3) dopahar A3-A4 (−₹1.4L combined).
- **RAJA-SECRETS (non-king edition):** asli paisa = pehle 3 trades × subah × trend-din × rich premium. Baaki sab (chop + dopahar + trade 4+) = −₹8.5L ka zeher jo trend-jeet se duba. Max-3 cap non-king pe ₹3.26L bachata hai.
- **Filter-test (candidates se):** max-3 + A1-A2-only = ₹571/din vs max-3 ₹579/din — improvement NAHI (window-kaat late A3 win bhi kaat-ta hai). Causes descriptive hi sahi, filter fail (exp451/456 pattern repeat).
- **King vs non-king cause-gap:** trade#1 king +₹702-840 vs non-king +₹399-512; trend-din king ka payoff ~2x. King-edge har cause-bucket me consistent.
- Files: exp463.py, data/exp463_results.json.

## exp464 — NON-KING SECRETS APPLIED (user order): cause-secrets ko engine-rules banake backtest
Pre-registered vetoes (entry-time-observable only): V-PREM (ep<50 veto), V-TREND (|move since 09:20|<0.3% veto), V-COMBO (dono) + BASE-NK anchor. Non-king days only, breakout engine max-3, full costs. Chunk-rule followed (day-isolated chunks + progress-resume + EXACT gate).
- **EXACT GATE PASS: BASE-NK 5,014 trades / ₹10,69,400 = exp462 max-3 truncation bit-exact ✓**
- **VERDICT: SAARE secret-filters FAIL.** V-PREM ₹577/din (no-op — sirf 62 trades veto hue), V-TREND ₹501/din (−₹78/din, −₹3.6L/5yr), V-COMBO ₹506/din. BASE as-is ₹579/din best.
- Kyun: cause-buckets descriptive hai (kahan paisa banta/khota hai), prescriptive nahi (veto lagane pe trend-jeet bhi kaat-ta hai — exp451/456/463 ka 5th confirmation). Non-king ka best config = breakout max-3 bina kisi veto.
- **FINAL non-king answer: breakout max-3 (₹579/din, worst −₹2,817) = watch-list ₹25k+ tier. Swing non-king BAN (exp462).** King days aage bhi main focus (₹1,284/din).
- Files: exp464.py, data/exp464_trades.jsonl (16,834), data/exp464_progress.jsonl (1,922 din), data/exp464_results.json.

## exp464b — aakhri secret gap-fill: "sirf PEHLA trade" cap test (user repeat, truncation engine-exact — exp464 gate se proven)
- cap-1 (trade#1 only): ₹454/din, loss-days 86.1% — max-3 (₹579) se ₹125/din KAM ❌
- cap-2: ₹566/din ❌ | cap-1+A1-A2 approx: ₹483/din ❌
- **Secret #1 ("pehla trade best") bhi descriptive hai — cap-1 lagane pe trade#1 ke baad ke 2 trades ka net-positive contribution (₹125/din) kata jaata hai.**
- exp464+464b FULL SWEEP complete: 6/6 secret-derived rules FAIL (prem, trend, combo, cap-1, cap-2, cap-1+window). Non-king FINAL = breakout max-3 as-is ₹579/din. Is topic par aur koi test nahi hoga.

## exp465 — OUT-OF-SAMPLE EXAM: baked rules on ZENODO 2017-20 (user order) — SACH: FAIL hua
Pehli baar baked rules (breakout max-3 + swing SW-0.5) un saalon pe chale jo kabhi engine-test nahi hue (115 king-days, 891 trades).
- **BREAKOUT: −₹21,918 (−₹192/din), 74.6% loss-days** | years: 2018 −₹13.4k, 2019 −₹10.9k, 2020 +₹2.4k
- **SWING: −₹90,074 (−₹969/din), 69.9% loss-days, worst −₹25,014** | saal sab red
- **DATA-QUALITY CAVEAT (honest):** Zenodo premiums SPARSE hai (sirf traded minutes, ~40-60 bars/din/strike vs kaggle full 375) — engine ka last-known-premium exit stale-quote lagta hai; worst-days (−₹18k/−₹25k) kaggle-era worst (−₹2.8k/−₹4.6k) se 6-8x bade = fill-artifact chhanak. 2018-19 ATM premiums patli hoti thi.
- **VERDICT (dono sach saath):** (1) Is data pe edge CONFIRM NAHI hua — OOS exam FAIL. (2) Data-quality itni inferior hai ki ye "edge dead" ka PROOF bhi nahi — ye "sparse-data pe executable nahi" ka proof hai. 2 positive sources (kaggle 2020-24 + dhan 2021-26 full 1-min) vs 1 negative source (zenodo sparse). **Asli test = LIVE paper-trade; agar slippage zenodo jaisa nikla to king-edge 2020-24 wala live me kaam nahi karega — yehi is exam ka sabse bada warning hai.**
- Lot 25 repo-convention used (cross-era comparable); 2017 coverage sirf Feb-Mar.
- Files: exp465.py, data/exp465_trades.jsonl (891), data/exp465_results.json.

## exp466 — 10-SAAL non-king raaz+sach (user order: "10 saal may karke do") — 2 naye sources
Non-king breakout unlimited (exp462 BRK-ALL engine exact, cap 15) on 2 NEW sources:
- **DHAN 2021-11→2026-11** (rolling ATM±10; files hold 2 din each — dono split by timestamp): 941 ok non-king din, 5,983 trades, +₹2.38L (**₹243/din unlimited**), worst −₹6,821.
- **ZENODO 2017-20 non-king** (sparse, exp465 adaptation, ARTIFACT CAVEAT): 117 ok din, 806 trades, **−₹2.07L (−₹302/din)** — non-king bhi sparse data pe negative.
- Anatomy (descriptive — lookahead-labeled, exp463 jaisa): DHAN me bhi **trade#1 (+275 CE/+442 PE per trade), subah A1 (+178/+252), trend-din (+197/+326)** jeet-cause; **chop (−75/−54), trade 4+ (−59/−44), A4 dopahar (−48/−59)** haar-cause = exp463 ke raaz 10-saal tak REPLICATE. Era-nuance: dhan 2021-26 me RICH premium calls pe NEGATIVE (−₹29.6k), cheap/mid positive — kaggle-era ka "rich=jeet" universal nahi. PART-B (puts) ≥ PART-A teeno sources me.
- exp466 secret-tests (UNLIMITED config, **full-day move = LOOKAHEAD — tradeable nahi**): veto-trend lagta hai improve karta (dhan 513 vs 243, kaggle 1,269 vs 740/din) — par ye lookahead mirage hai, isliye exp466b me tradeable version test hua.
- Files: exp466.py, data/exp466_dhan_trades.jsonl, exp466_zen_trades.jsonl (+progress, scan-cache uncommitted), data/exp466_results.json.

## exp466b — tradeable veto exam (entry-time, max-3, exp464 pre-registered defs) on naye sources — FAIL
exp464 ke exact entry-time vetoes (no lookahead) DHAN + ZEN pe:
- **DHAN 2021-26 (978 din, max-3): BASE ₹425/din | V-TREND ₹224 ❌ | V-PREM ₹411 ❌ | V-COMBO ₹222 ❌**
- **ZEN 2017-20 (397 din): BASE −₹148/din | V-TREND −₹325 ❌ | V-PREM −₹208 ❌ | V-COMBO −₹372 ❌**
- **FINAL SACH (8/8 secret-rule tests, 3 sources, 2017→2026): raaz DESCRIPTIVE hai, rule NAHI.** Non-king FINAL = breakout max-3 as-is (kaggle ₹579/din, dhan ₹425/din; zen sparse pe executable nahi). exp464b ka "topic CLOSED" ab 10-saal pe bhi khada hai.
- Files: exp466b.py, data/exp466b_dhan.jsonl, exp466b_zen.jsonl (+progress), data/exp466b_results.json.

## BAKE (user order): NON-KING rules FIXED in BOT2_MASTER.md (2026-12-20)
exp466+466b ke 10-saal sach se: non-king = sirf BREAKOUT MAX-3 dono-side (11/11 saal trades1-3 positive, 4+ negative), SWING BAN, ₹25k+ tier, zeher-gyaan section. Har-expiry caveat: verified sirf NIFTY+BN; SENSEX/MCX/currency/stocks untested.

## exp467 — SENSEX non-king test (user order: "iska data shayad download hua tha, chunk-rule se test karo")
Data scan: SENSEX 1-min options ZINDA mila (dhan rolling, 914 files, 2021-11→2026-04). MCX/currency/stock-options = NO premium data (macro CSVs only) — unpe test abhi impossible.
- SENSEX king-day DATA-VERIFIED (ATM-premium-collapse probe): Fri <=2024 | Tue 2025 | Thu >=2025-09. Non-king = baaki din.
- **RESULT (669 non-king din, 4,177 unlimited trades): +₹2.97L, ₹425/din, worst −₹5,505** — POSITIVE, dhan-NIFTY non-king (₹425/din) se bit-matched tier.
- **Raaz 3rd instrument pe REPLICATE:** trade#1 (+₹310 CE/+₹471 PE), subah A1 (+₹203-207), trend-din (+₹327-348); chop negative, A4 dopahar puts negative (−₹45). SENSEX nuance: rich premium positive (kaggle-jaisa), 4+ calls +₹7/trade (negligible).
- **Tradeable vetoes max-3: BASE ₹459 | V-TREND ₹189 ❌ | V-PREM ₹459 (no-op) | V-COMBO ₹189 ❌** — 9th-10th confirmation, filter-pattern universal.
- **FINAL: non-king system (breakout max-3) ab 3 instruments verified: NIFTY + BANKNIFTY + SENSEX.** MCX/currency/stocks = data-intezaar.
- Files: exp467.py, data/exp467_trades.jsonl, exp467_vetoes.jsonl, exp467_progress.jsonl, exp467_results.json.

## exp468 — MCX/currency/stocks DATA HUNT (user order) — SACH REPORT
- **STOCK OPTIONS EOD: POORA MILA** — 12 liquid F&O stocks, full chain, 2015-01→2026-12-18 (~7.4M rows, 87M gz, NSE fo-bhavcopy old+UDiFF dono format handle). Resume-safe fetcher, 0 errors.
- **CURRENCY OPTIONS EOD: MILA (2024-07 se)** — USDINR/EURINR/GBPINR/JPYINR + 3 crosses, ~1.5M rows, 36M gz. Usse pehle ka CD bhavcopy NSE archives pe NAHI hai (probe 0/168).
- **MCX: BLOCKED** — mcxindia.com Akamai 403; kaggle/github hunt = futures price only, options data ZERO free.
- **Stocks 1-min options**: sirf proof-sample (HCLTECH 1 contract Jan-2026). Poora 1-min stocks/currency free me NAHI milta.
- **ENGINE SACH**: 1-min nahi = breakout engine inpe test IMPOSSIBLE free data se. Jo ab test ho sakta hai: EOD expiry-day studies (king-day premium/gap behavior on 12 stocks + USDINR) — exp469 candidate.
- Files: exp468_fetch.py, data/stocks_eod/ (12 gz), data/currency_eod/ (3 gz), data/exp468_manifest.jsonl, data/exp468_oldcd_probe.json, data/kaggle_stocks_sample/.

## exp469 — STOCK OPTIONS 1-MIN mil gaya + test (user order: "1 min wala dhundo — API anything")
- **JACKPOT: HuggingFace `thetrademarkk/india-index-options-1m`** (102k downloads, cc-by-nc, 3,337 parquet): index+STOCK options 1-min chains 2021-2026 + MCX futures (3 symbols). Currency options 1-min = nahi hai.
- **Downloaded: 11 stocks × monthly expiries (2022→2026), 321 parquet, 403MB** (TATAMOTORS folder absent — demerger rename; NIFTY/BN/SENSEX full chains bhi available, baad ke liye).
- **ENGINE**: breakout max-3, ATM-at-entry, spot = put-call parity proxy S=K0+CE−PE (K0=max-OI strike; disclosed — stock spot 1-min free nahi), lot 250 uniform (disclosed approx), V.cost full.
- **RESULT (13,193 trades, 4,936 din, 11 stocks):**
  - **STOCK KING-DAYS (expiry din): +₹1.74L, ₹767/din, 56.8% win-days, worst −₹1,606** — 10/11 stocks positive (TCS +₹73k, ICICIBANK +₹21k, INFY +₹21k, AXISBANK +₹20k, SBIN +₹17k)
  - **STOCK NON-KING: ₹20/din (11.4% win-days) — MARE HUE** — 6/11 stocks negative, LT akela (+₹66k) outlier
  - **KING:NON-KING = 38x on stocks** (indices pe 2-3x tha) — stock expiry-din = asli akhada, baki din = dead
- CAVEATS (SACH): parity-spot proxy, uniform lot, third-party HF data (official se verify karna), per-stock sample chhota. Verdict ka scale: direction strong, exact numbers approximate.
- **MASTER-hukum aur PAKKA hua: KING DAY sab jagah — indices (2-3x) aur stocks (38x) dono. Non-king stocks = BAN confirmed.**
- Files: exp469_fetch.py, exp469_test.py, data/exp469_manifest.jsonl, data/exp469_progress.jsonl, data/exp469_trades.jsonl, data/exp469_results.json, data/hf_stocks_1min/ (untracked).

## BAKE (user order): UNIVERSAL rules in BOT2_MASTER.md (2026-12-20)
Core formula (breakout max-3 + pehla-trade + subah + trend-din) 4 instruments pe same — baked permanent. King-booster table (indices 2.2x, stocks 38x) + swing non-king BAN (stocks included) + filter-veto 13/13 fail ban. Ek-line hukum added.

## exp470 — DEAD-WEEK DETECTOR (user order: "33-din chhaan ka ilaaj") — 15th & FINAL filter-test — FAIL
Pre-registered: pichle N(3/5) din ka combined |move| < T(1%/1.5%) = dead → SKIP ya HALF-size. Entry-time observable (no lookahead — kal ka data).
- **KAGGLE (1,848 inst-din): BASE ₹10.69L | best variant N5_T1.0_SKIP ₹10.68L (−₹1.4k) — sab variants neeche ❌**
- **DHAN NIFTY (978 din): BASE ₹4.15L | best N5_T1.0_SKIP ₹3.96L (−₹19k) ❌**
- Bada sach: DEAD dino ka NET **POSITIVE** nikla (kaggle N3: +₹1.33L) — "dead week" bhi paisa deti hai (recovery wins wahi chhupe hai). Chop detect karne se jeet kaati jaati hai.
- **CAUSE-streak sach (portfolio-view correction): 17 din lagaatar (2023-05-19→06-16, −₹8,881), 14/17 din chop, worst single −₹1,306. Ilaaj-1 (3-loss pause): −₹1.97L ❌ | Ilaaj-2 (loss-day skip): −₹8.7L ❌.**
- **FINAL: 15/15 filter-tests FAIL. Chop-detection ka har darwaza band (intraday + multi-day). Chop-chhinta = system ka hissa, ilaaj = SIZING + sabar. Topic PERMANENTLY CLOSED.**
- Files: exp470.py, data/exp470_results.json.

## exp471 — CHOP-DAY UP-DOWN PATTERN SURGERY (user order: "kitni niche ke baad upar") — KNOWLEDGE raaz, tradeable NAHI
Method: 1-min sign-runs (k lagataar down/up bars), entry k-th bar ke BAAD wale close pe. Sources: kaggle NIFTY+BN spot 2020-24 + india_1min NIFTY 2021-25 (~4.9L runs).
- **RAAZ #1 — Giri ke baad bounce ASLI hai**: 5 down-bars ke baad 15-min me mean +0.037% spot, WIN 63.1% (n=10,355). Chop din me 64.3% win, k8+30min = 65.8% win. Har bucket positive.
- **RAAZ #2 — ASYMMETRY (sabse bada sach)**: UP-run ke baad PE kharido = mean −0.03%, win sirf 36-46%. Matlab: **market girti-hui cheez uthata hai (dip-buy edge), chadhti-hui cheez ko aur chadhne deta hai (momentum edge)**. Humara breakout system sahi side pe khada hai — isliye chop ka ilaaj "reverse karo" kabhi nahi ban sakta.
- **RAAZ #3 — Chop vs Trend**: bounce har jagah hai; trend me thoda bada (k5 +0.049% next-bar) par chop me zyada CONSISTENT (65% win). Dead-din bhi 5 giri ke baad utha — psychology sach.
- **PAR TRADEABLE NAHI ❌**: edge 0.03-0.04% spot = ~6-8 NIFTY pts / 15-30 min. Option delta 0.3 pe premium move ₹2-3 vs cost ₹40-50 round-trip. Honest-bar 0.10% bhi cross nahi. Isliye ye dip-buy chop-ilaaj nahi ban sakta — options me cost kha jaata hai.
- Verdict: pattern-gyaan record (SACH), koi rule change NAHI. Chop ka final jawab wahi: sizing + sabar.
- Files: exp471.py, data/exp471_results.json.

## exp472 — DIP-BOUNCE WEAPON (user order: "bhed khula, lanka jalao") — PEHLA POSITIVE HATHIYAR ✅ (replication pending)
Trade: k>=5 lagataar down 1-min bars → ATM CE kharido next-bar close pe, exit +15/+30min. Real kaggle premiums, FULL V.cost, 30-min dedupe, 2020-24, NIFTY+BN. (~5 saal)
- **BANKNIFTY k5+h15: n=4,391, NET +₹3.02L, mean +₹68.8/trade, win 54.7%** (≈₹300/din) ⭐
- NIFTY k5+h30: n=4,555, net +₹80.7k, mean +₹17.7, win 49.4% (≈₹80/din)
- k5 family ke saare 4 variants dono instruments pe POSITIVE (cherry-pick nahi); k8 (deep-dip) mixed/weaker.
- **KING-split raaz: BN king-din NEGATIVE (−₹3.1k), non-king +₹3.05L** — dip-bounce = NON-KING hathiyar (expiry-din theta CE ko jala deta hai). King din → KING strategy; non-king din → dip-bounce. Perfect complement.
- Subah (<=11:30) bhi positive (+₹1.12L BN).
- Caveats (SACH): (1) ~4-5 entries/din — max-3 cap lagega to profit kat jayega (firsthalf-only test: +₹1.12L — thoda kam par positive); (2) ek hi source — DHAN 2021-26 pe replication pending (exp473) before bake; (3) mean/trade chhota — ₹3-10k capital lagta hai ATM CE lot me, ₹500 me nahi; (4) 16th test — multiple-testing inflation possible, isliye replication zaroori.
- Verdict: SPOT edge (0.03%) ne costs cross kiye kyunki GAMMA ne amplify kiya. Rule change ABHI NAHI — pehle exp473 replication.
- Files: exp472.py, data/exp472_results.json, data/exp472_progress.jsonl.

## exp473 — DIP-BOUNCE REPLICATION ("har jagah test") — PROVEN ✅ 3/3 SOURCES (sandbox reset ke baad full restore hoke)
(Sandbox reset: repo exp472-tak remote se hard-reset sync; exp473.py rewrite; dhan 1.3GB 6-tars re-download via DATA_MAP gh release download — lesson: reset-proof commits hi bacha gaye)
- **DHAN NIFTY 2021-26 (4.5 saal, 1229 din): k5+h15 net +₹4.26L (n=5,971, mean +₹71, win 52.4%, ₹346/din)**; h30 +₹4.99L. FULL V.cost.
- **HF STOCKS 2022-26 (845 din, 11 stocks, parity-spot proxy): k5+h15 net +₹5.77L (n=10,499, mean +₹55, win 51.4%, ₹683/din)**; h30 +₹5.16L.
- Kaggle (exp472): NIFTY +₹80.7k, BANKNIFTY +₹3.02L.
- **Score: 3/3 sources, 5/5 instrument-years POSITIVE after full costs — replication PROVEN.**
- King-split har jagah same: **king/expiry din ~zero ya negative** (dhan NIFTY king −₹3.8k h15; stocks expiry +chhota) → dip-bounce = PURE NON-KING weapon (theta-exiry se bachav). Non-king hi paisa hai: dhan +₹4.3-4.9L, stocks +₹5.5L, kaggle BN +₹3.05L.
- **STOCKS ka purana "non-king = banda" sirf BREAKOUT ke liye tha** — dip-bounce stocks pe bhi chala (ultra: same raaz, ulti entry).
- Verdict: WEAPON-2 DIP-BOUNCE BAKED (neeche MASTER me). Rule: non-king din, k>=5 lagataar down 1-min bars → ATM CE, exit +15min (h15 best: 3/3 sources), 30-min dedupe, full-cost math me hi sahi.
- Caveats (SACH): ~4-5 entries/din (correlated); multiple-testing (16th test) — par 3 independent sources ne replicate kiya, inflation risk kam; ATM CE me ₹3-10k capital; DHAN ATM±10 strikes only.
- Files: exp473.py, data/exp473_results.json (+progress jsonl).

## exp473b — NON-KING FINAL DECISION UPDATE (user order: "non-king decision me hathiyar add karo") — DONO SAATH ADDITIVE ✅
Purana non-king hukum (exp466): breakout max-3 as-is. Ab dip-bounce jodke combined check (checkpoints se, non-king din, common days):
- KAGGLE-BN (911 din): breakout ₹879/din + dip-bounce ₹315/din = **combined ₹1,194/din** | loss-din 44.7%, worst −₹8.7k, streak 8 (pehle 78% loss-din, streak 17)
- DHAN-NIFTY (912 din): ₹427/din + ₹359/din = **combined ₹785/din** | loss-din 45.8%
- Verdict: **NON-KING FINAL = breakout max-3 + dip-bounce CE (dono)** — 1+1=2 additive, ek doosre ko cancel nahi karte. Streak/loss-din aadhe. Sizing note: worst-day bada (4-5 dip trades + 3 breakout) — capital split zaroori.

## exp474 — WORST-DAY THAPPAD CONTROL (user order: "-9-12k wala thappad na ho") — DAY-STOP -3k REMOVED ❌
Combined system (breakout max-3 + dip h15, non-king) pe timeline-sim (entry-times se): day-stop (cum <= -X -> din band) + dip-cap-3 variants. 3 sources:
- KAG-BN: BASE worst −8.7k → STOP-3k worst **−5.4k**, net 11.03L→10.98L (sirf −0.5%) | DIPCAP3 net −9% ❌
- DHAN-NIFTY: BASE worst −11.9k → STOP-3k worst **−5.6k**, net 7.27L→6.93L (−4.7%) | DIPCAP3 −19% ❌❌
- HF-STOCKS: BASE worst −10.2k → STOP-3k worst **−6.6k**, net 5.77L→5.50L (−4.6%) | DIPCAP3 −72% ❌❌❌
- Verdict: **DIN-KA-STOP −₹3k REMOVED / NOT ADOPTED** (cum din ka PnL −3k ho jaye → us din band). Worst-day kam hua, par net profit har source me gira (0.5-4.7%); isliye active rule me nahi rakha. DIP-cap BAN (profit kaat deta hai — dip ki baar-baar entries hi paisa hai). Disclosed: dhan breakout daily-agg, timeline me 10:30 approx; 17th test = sizing-control (signal-filter nahi), 3/3 consistent.
- Files: exp474.py, data/exp474_results.json.

## exp475 — BANKNIFTY 2023 KING DAY BREAKOUT SCAN (scan-only, not bake-eligible)
- Data: 52 data-derived expiry days from `exp436_expiry_days_BANKNIFTY.csv`; committed BankNifty 2023 1-min options + spot.
- Rules: fixed ATM strike at 09:20, morning breakout, max 3 trades/day, 2x-target/C2C/15:25 sequential bar-close exits, buy-only, full V.cost, one date-wise lot (25/15).
- Result: 106 trades, net +₹5,510.12, trade win 4.72%, 41 active days, +₹134.39/active day, +₹105.96/processed King Day, win-days 12.2%, worst day −₹1,052.04, max drawdown ₹3,880.76 (cumulative equity).
- Direction: CE +₹1,182.32 (48 trades); PE +₹4,327.80 (58 trades). Exits: 101 cost-to-cost, 5 target-2x.
- Verdict: **SCAN_ONLY_NOT_BAKE_ELIGIBLE**. One-year 2023 bull bias; 4y/10y chunk audit and independent-source replication PENDING-EXTERNAL. No bake/live deployment claim.
- Files: `exp475_kingday_banknifty_2023.py`, `data/exp475_kingday_banknifty_2023_results.json`, `data/exp475_kingday_banknifty_2023_trades.jsonl`, `data/exp475_kingday_banknifty_2023_progress.jsonl`.

## exp476 — KING DAY-ONLY CAUSAL REPLICATION OF exp454 BAKED RULES (scan-only)
- Rule source: exp454-BAKE / `BOT2_MASTER.md` — BREAKOUT KING + MAX-3 (exp450b), SW-0.5 (exp453), existing ₹7k/₹15k sizing table. King-day calendar follows `exp442_variants.king_day`: BANKNIFTY Thursday through 2023-09-05, Wednesday afterward.
- Coverage: 52 scheduled King Days; 49 ok, 3 nodata (`2023-01-26`, `2023-03-30`, `2023-06-29`). Only committed BANKNIFTY 2023 options + spot; no external multi-GB download.
- Rules: breakout max-3 with ATM-at-signal and 09:50–14:30 entries; SW-0.5 separate original cap-15, strict 1 lot, entries through 15:15; buy-only/full V.cost; ₹7k = breakout 1 lot + swing 1 lot, ₹15k = breakout 3 lots + swing 1 lot.
- Causal implementation: sequential bar-close first-hit exits (2x/C2C/15:25), swing rolling high/low uses prior bars. Legacy independent target/C2C searches and same-bar/overnight entries are not used.
- Components: BREAKOUT 130 trades, 1-lot net −₹388.95 / 3-lot net +₹4,969.01; SW-0.5 226 trades, net −₹11,898.18.
- COMBO (356 trades): ₹7k tier net **−₹12,287.13**, win 5.34%, worst day −₹3,494.79, max cumulative DD ₹13,200.51; ₹15k tier net **−₹6,929.17**, win 5.34%, worst day −₹4,094.53, max cumulative DD ₹15,808.13.
- Same-49-valid-day comparison: exp475 variant +₹3,383.57; legacy breakout-max3 ledger +₹73,714.67; legacy SW-0.5 ledger +₹47,846.36. Legacy rows are historical aggregations, not causal reruns; entry-box/exit implementation differences explain why they are not the same result.
- Verification: all 356 raw entry/exit premiums and sequential first-hit exits passed; structural/sizing/metric invariants passed; resume rerun produced zero duplicates and identical hashes.
- Verdict: **SCAN_ONLY_NOT_BAKE_ELIGIBLE**. Causal written-rule replication is negative and does not reproduce legacy positive claims; full original Kaggle/Dhan/Zenodo raw data is required for a 10y replication. No new bake/live claim.
- Files: `exp476_kingday_baked_rules.py`, `data/exp476_kingday_baked_rules_results.json`, `data/exp476_kingday_baked_rules_trades.jsonl`, `data/exp476_kingday_baked_rules_progress.jsonl`.
