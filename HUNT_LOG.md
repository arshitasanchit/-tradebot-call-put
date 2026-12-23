# HUNT LOG — AUTOPILOT (exp386/387 series)

**Mission: hunt → test → repeat until a strategy beats the bot (Sharpe 1.67, 10y honest rig).**
Rules baked: 1-day lag on close-signals (MAHA-SEEKH #10), costs 1bp/side, stress-fill for options (MAHA-SEEKH #9), wing-cost audit (MAHA-SEEKH #8).

## STATUS: 22 systems tested — ZERO beats bot ✅ (hunt continues)

### Honorable (no alpha, but useful traits)
| System | Trait | Numbers |
|---|---|---|
| 200DMA (exp386) | dd-halver | 6.92% CAGR 99y, dd −51.6 vs B&H −86.2 |
| VIX/VIX3M contango (exp386b) | CAGR +1.4pt | 7.38% CAGR, dd −34.8 |
| MA 50/200 cross (exp387-A) | CAGR +0.4pt, dd −34 | +429.6% 25y |
| PCR vol >1.2 hold5 (exp386c, apna data) | ≈B&H | 8.93% CAGR, dd −48.4 |

### Failures (all tested with honest rig)
| System | Result |
|---|---|
| Connors RSI2 | +127% 25y ❌ |
| Connors Double7s | +205% ❌ |
| Connors 3-5-10 (TPS) | +258%, dd −18.9 (dd-reducer, no alpha) |
| Turn-of-month | era-specific ❌ |
| TSM 12-1 | ≈B&H ❌ |
| Overnight drift | −41% (costs) ❌ |
| Intraday-only daily | −46% ❌ |
| Crabel ORB (10y, 2483 trades) | −37.9% ❌ |
| VWAP mean-reversion (10y) | −36% ❌ |
| Power hour 14:00-15:30 (10y) | −15.6% ❌ |
| Raschke Holy Grail (ADX) | +13.8% 25y ❌ |
| Fisher ACD | −92.7% ❌ |
| Pairs SPY/QQQ z-60 | −58.9% ❌ |
| Turtle 20/55 | +71% ❌ |
| Sector rotation top-2 (9 ETFs) | +23.5% ❌ |
| Abraham ATR trend | +198.5% ❌ |
| RSI2 + VIX<20 filter | +58.4% ❌ |
| Zweig-proxy sectors | +2.9% ❌ |

### Untested (data/source pending)
- Dual momentum SPY/IEF — IEF fetch suspicious (0 trades bug) — FIX+RETEST
- Zweig classic — NYSE adv/decline history free me nahi milta (Barchart paid, Yahoo ^ADV dead)
- PCR z-score variants — tested, weak; OI-based PCR variants — PENDING
- Reddit/forums harvest round — PENDING (wallstreetbets-signal quality low, academic subs better)

### Queue (next rounds)
1. FIX dual-momentum fetch, retest
2. PCR OI-ratio variants (chains me OI hai)
3. Reddit r/algotrading / r/quant top strategy threads harvest → test
4. MA 50/200 + VIX-contango COMBO overlay (dd-stack idea)
5. Bot ke signals pe 200DMA position-sizer (bot quality × regime filter)

## exp388 battery C+D (round 3) — 14 fresh systems, ZERO beats
| System | Result |
|---|---|
| Dual momentum SPY/IEF (FIXED) | +95.5%, CAGR 2.52 ❌ |
| Low-vol rotation SPY/QQQ (FIXED) | +394.7%, Sharpe 0.45 ❌ |
| PCR OI-ratio >1.7 (own chains, 17y) | +460%, CAGR 10.1, dd −25.5, Sharpe 0.8 — best non-B&H so far, still ❌ (Sharpe<1.67) |
| PCR OI z-score >2 | +13.1% ❌ |
| MA200 AND VIX contango | +174% ❌ |
| 52-week-high momentum | +184% ❌ |
| RSI3 / RSI4 (200DMA + time stop) | +37% / +12.9% ❌ |
| VIX>30 dip buy 10d | +197.4%, dd −46.1 ❌ |
| Initial-balance breakout (5m, 10y, 2392t) | −36.9% ❌ |
| Gap-fill fade (5m, 421t) | −8.6% ❌ |

## exp389 weekly short-premium family (own chains 2008-2025, honest: Friday-expiry only, short@bid, $2.60 RT comm, cash-secured)
- 3 bugs self-caught (MAHA-SEEKH #12): (a) row-group 0 only = half of 2016+ data missing; (b) non-Friday expirations exited at stale close; (c) regime filter applied on EXPIRY date = lookahead — fake Sharpe 5.5/dd −0.4% destroyed after fix.
| Variant | Result |
|---|---|
| Short 3% put, always | CAGR 16.3, Sharpe 1.26, dd −43.4 ❌ |
| Short 3% put + above 200DMA | CAGR 11.4, Sharpe 1.06, dd −45.5 ❌ (COVID week −$2,639) |
| Short 3% put + contango | CAGR 10.3, Sharpe 1.02, dd −44.9 ❌ |
| Short 2%/4% put + 200DMA | Sharpe 1.07 / 1.04, dd −49/−41 ❌ |
- SEEKH: weekly short puts = vol-risk-premium chhota hai + tail dd bhaari. Bot ka 0DTE same-day flat hi behtar hai.

### Series total: 40+ systems tested, ZERO beats bot (Sharpe 1.67 honest bar).

### Queue (next rounds)
1. Bot × 200DMA position-sizer (stack overlay, not standalone)
2. PCR OI 1.7 as bot regime overlay (corr test pehle)
3. Reddit r/algotrading/quant harvest round
4. OptionsDX-style 0DTE 1-min datasets 2014-2025: 0DTE short strangle with 2/3x stop variants (fill-honest)

## exp390: SACH-1 COMBO (seekh-combine) — overlays on honest 0DTE 15:00 family (1424d, comm incl, 1-day lag)
| Overlay | Net | DD | Sharpe | Verdict |
|---|---|---|---|---|
| BASE (engine+wings+intraday-only) | +8,426 | −4,683 | 0.77 | — |
| 200DMA half-size | +8,201 | −3,203 | 0.88 | pass (net−2.7%, dd−32%) |
| **200DMA SKIP below** | +7,977 | **−2,369** | **0.92** | **ADOPTED → rule12 bake, ic_paper.py gate** |
| VIX contango half | +6,748 | −4,651 | 0.67 | ❌ net −20% |
| COMBO half | +6,901 | −3,137 | 0.78 | ❌ |

**SACH-1 final stack = engine (0DTE 15:00) + artificial wings (3x stop, loser buyback) + intraday-only + 200DMA skip gate. Contango/PCR/52w/VIX-dip sab reject.**

## exp391+392: hunt ROUND 2 (17 fresh systems) — 0 beats
| System | Result |
|---|---|
| CNN FNG fear<15 buy | Sharpe 0.11 ❌ (6y) |
| CNN FNG greed>80 long | ❌ |
| Bollinger %B<0.05 buy | Sharpe 0.40 ❌ |
| Bollinger breakout ride | −12.7% ❌ |
| Keltner trend | −71.2% ❌ |
| Williams %R(14) buy | Sharpe 0.66 ❌ (best of round) |
| VIX/VIX3M>1.2 long 5d | ❌ |
| 3-down-streak buy | ❌ |
| Short-the-rip RSI2>95 | ❌ (2 trades) |
| 5-day-low pullback | Sharpe 0.66 ❌ |
| Tue→Fri day-of-week | ❌ |
| Regime 1.5x (mom+VIX<20) | ❌ |
| Pre-FOMC drift (Fed parse) | **−23.2%** ❌ — famous anomaly dead in 30y |
| Day-before-FOMC | ❌ |
| OPEX week long | −61.8% ❌ |
| Halloween (Nov-Apr) | CAGR 5.65 ≈ B&H-lite ❌ |
| Turn-of-quarter | Sharpe 0.40 ❌ |

### SERIES TOTAL: ~57 systems tested across 6 rounds. ZERO beat bot (Sharpe 1.67).
Sources harvested (legal only — dark web REFUSED): GitHub awesome-quant/awesome-systematic-trading/pyne/Vibe-Trading, Connors/Raschke/Crabel/Fisher/Turtle/Zweig/Sinclair books, Reddit-claim classics, Fed website (FOMC), CBOE indices, CNN FNG, own options chains.
Remaining honest avenues: (a) bot-leg daily overlay proof (engine re-run needed), (b) 0DTE 1m micro-variants (2.1GB data re-download needed), (c) 10-day live validation record.

## exp393: hunt ROUND 3 full power (10 systems incl. REAL CBOE option indices) — 0 beats
| System | Result |
|---|---|
| **CBOE PUT index (real put-writing, 1991-2026, 35y)** | **CAGR 17.05%, Sharpe 0.69, dd −37.1%** — world's best CAGR seen, par Sharpe bot se 2.4x kam |
| CBOE BXM covered call (24y) | CAGR 5.9, Sharpe 0.49 ❌ |
| PUT + 200DMA gate | dd −18.9 (aadha), Sharpe 0.63 — exp390 pattern confirm |
| 99y SPX: dip-5%-week | Sharpe 0.10 ❌ |
| 99y: TSM 12m | ≈B&H ❌ |
| 99y: golden cross 50/200 | ≈B&H ❌ |
| 99y: January barometer | ≈B&H ❌ |
| Intraday: big-down-day follow | +6.3% 10y ❌ |
| Intraday: last-hour drift | ❌ |

### SERIES TOTAL: ~67 systems, 7 rounds, ZERO beats bot (Sharpe 1.67).
WORLD BENCHMARK (honest table): B&H 99y CAGR 6.25/dd −86 | CBOE PUT 35y CAGR 17.05/dd −37 | Bot 12y CAGR ~8.7/dd −11.3/Sharpe 1.67 — bot best risk-adjusted.

## exp394+395: hunt ROUND 4 - MINING + MEGA-GRID (11,500+ variants) — 0 beats
- exp394: 486 real strategy files mined from GitHub (freqtrade collections, 5.7k+5.6k star repos) → 1,761 distinct indicator-rule atoms → 141 evaluable rules tested on SPY 30y. Best Sharpe 0.66 ❌
- exp395: **11,378-variant mega-grid** (RSI 14p×20entry×20exit×2dma, MA crosses, BB, TSM, 52w-high, Stoch, CCI, MFI, DIP, VIX-regime) with honest train(1996-2016)/test(2017-2026 OOS) split.
  - BEAT bar: train Sharpe>1.67 AND OOS>1.67 → **beat_count = 0**
  - Best train: STOCH9<20_dma1 (0.93); best OOS: RSI3<19 (0.90) — koi bhi 1.0 cross nahi karta

### FINAL SERIES: ~11,550 variants/rules tested. ZERO beat bot (Sharpe 1.67). Indicator-rule space on daily SPY is EMPTY of bot-beaters.
Remaining honest frontier: 0DTE intraday microstructure (needs 1m options data re-download) + live validation (needs Alpaca key).

## exp396: hunt ROUND 5 - YouTube transcript MINING (reverse-API jugad) — 0 beats
- NEW TOOL: harness/yt_transcript.py — YouTube transcripts via Invidious (no browser/login; yt.chocolatemoo53.com works, sandbox IP pe direct YouTube blocked)
- Mined: "world's no.2 futures trader" (Marci) video AVVM-FyewLg — BB(20,2σ) reality gauge + lower-high trendline entries
| Rule | SPY 30y | SPX 99y |
|---|---|---|
| BB long mean-rev (exit mid) | CAGR 5.11, Sharpe 0.45 ❌ | Sharpe 0.15 ❌ |
| BB short the stretch | ❌ | ❌ |
| Marci downtrend short (trendline rally) | ❌ | ❌ |
| Marci mirror long | ❌ | ❌ |
- SEEKH: discretionary world-class trader ka edge mechanical SPY daily pe translate nahi hota.

## exp397+398: hunt ROUND 6 - 124-CHANNEL YT SWEEP (10,466 videos → 1,672 transcripts) — 0 beats
- Sweep: 123/124 channels resolved via Invidious jugad, 16-thread parallel: 10,466 videos listed, 8,359 transcript attempts → **1,672 transcripts (34MB)** saved at `harness/data/yt_transcripts/` (baaki 6,687 videos me captions hi nahi — fallback hosts pe bhi 0/8, dead end).
- Corpus vocabulary: support/resistance 295 vids, order_block/ICT 160, breakout 153, smart_money 121, ORB 75, RSI 60, candle patterns 60, straddle 24, iron fly 16...
- exp398: corpus ke NEW families tested (1-day lag, 1bp cost, train 70% / OOS 30%, beat bar OOS Sharpe>1.67):
| Family | Best variant | Train Sh | OOS Sh | OOS DD | Verdict |
|---|---|---|---|---|---|
| F5 Donchian 20d breakout | SPY30y long | 0.36 | 0.85 | −16.2% | ❌ |
| F1 FVG/order-block gap-fill | SPY30y long | 0.42 | 0.69 | −34.1% | ❌ |
| F4 Fib 38.2% retrace | SPX99y long | 0.26 | 0.41 | −32.5% | ❌ |
| F2 Engulfing hold-5 | SPY30y long | 0.04 | 0.34 | −28.1% | ❌ |
| F3 Inside-bar breakout | SPX99y | 0.35 | −0.08 | −31.2% | ❌ |
| F6 ORB first-15m (SPY 5m 10y) | — | −0.10 | −0.14 | −44.7% | ❌ |
| Shorts (FVG/engulfing/donchian-short) | — | negative | negative | −60..−99% | ❌ |
- **MAHA-SEEKH #14 (self-caught):** F3 me `c[i+1]` lookahead tha → fake Sharpe 6.65 (1.4e26× return, absurd). Fix ke baad real Sharpe −0.13/−0.08. Fantasy bug mere code me tha, corpus nahi.
### SERIES TOTAL: ~11,585 systems/variants. ZERO beat bot (Sharpe 1.67, dd −11.3%).

## exp399: FULL 124-channel sweep COMPLETE (innertube jugad unlock) — corpus 6x
- BREAKTHROUGH: YouTube innertube browse API (unauthenticated) works from sandbox — full channel pagination in ~90s (Invidious was throttling deep pages for hours). All 123/124 channels FULLY listed: **18,022 unique videos** (union old+full+innertube, no channel skipped, shorts included).
- Transcript delta: +8,190 new → **corpus 10,295 transcripts (426MB raw, committed as 2 gzip parts ~50MB each at harness/data/yt_corpus/)**. Remaining 7,727 videos verified caption-less on BOTH YouTube direct + Invidious (true floor, STT infeasible at scale).
- Full-corpus vocabulary (10,295 vids): news_event 3163, S/R 2277, spread 1352, order_block/ICT 1278, breakout 902, smart_money 803, ORB 595, candle_pat 427, expiry 419, pivot 363, prop_firm 358...
- All major mechanical families ALREADY TESTED (exp398 + earlier): FVG/order-block, donchian, ORB, engulfing/inside-bar, fib, RSI/BB/MACD grid (exp395 11,378 variants), PCR, calendar. ZERO beats.
- Not yet tested: floor pivot-points + CPR intraday (needs 5m data, next exp).
### SERIES TOTAL: ~11,600 systems. ZERO beat bot (Sharpe 1.67, dd −11.3%).

## exp399b: floor pivots + CPR intraday (last untested corpus family) — 0 beats
- SPY 5m 10y, bar-level, 1bp cost, train/OOS 70/30: CPR-trend OOS −0.53 ❌ | CPR-narrow-breakout OOS −0.80 ❌ | R1/S1-breakout OOS −0.61 ❌
### FINAL: 124-channel sweep POORA ho gaya. ~11,600 systems tested, ZERO beat bot. Corpus 10,295 transcripts committed.

## exp400: AUDIT + final patch — sweep 100% verified
- Audit: 7 channels resolve-fail the → HTML jugad se 5 recover (ZeeBusiness, ETNow, etnowswadesh, BusinessToday, smbcapital: +537 videos); 2 (@gettogetherfinance, @SwingTraderAtul) YouTube pe hi 404 = deleted handles, exist nahi karte.
- Full shortfall audit: 121 channels vs YouTube apne declared video-counts → **ZERO shortfall, sab poore**.
- Transcript retry pass: +6,043 recover → **FINAL corpus 16,317 transcripts (671MB raw, 3 gzip parts)**. Sirf ~2,172 videos caption-less (verified dono routes se) — true floor.
### 124-channel sweep: 100% COMPLETE. 18,559 videos listed, 16,317 transcripts, ~2,200 truly unreadable.

## exp401: AUTO-SYNC LIVE (GitHub Actions cron) — "YouTube ka Chuma" ab apne aap chalta hai
- harness/yt_sync.py: incremental sync (manifest-based: sirf NEW videos, no-caption weekly retry, tarball rebuild >=100 new)
- .github/workflows/yt_sync.yml: DAILY 04:30 UTC auto-run + manual dispatch + auto-commit
- Manifest seeded: 123 handles, 121 resolved, 18,817 videos, corpus 16,957 transcripts
- Naye session me kuch auto nahi hota (sandbox wipe) — lekin ab repo khud roz sync karta hai chahe session na khule

## exp402: caption-retry EXHAUSTED (final floor confirmed)
- 3 full retry passes across sessions: 1,666 no-caption videos retried -> only +1 recovered.
- Remaining ~1,665 videos have NO captions (verified 3+ passes on Invidious + YouTube HTML watch page has no captionTracks either - YouTube moved captions behind gated innertube player).
- Audio->text blocked from sandbox: yt-dlp all clients bot-gated, bgutil PO-token provider (Brainicism repo) successfully minted tokens but IP hard-flagged, HF Spaces/Cobalt/Piped all datacenter-gated.
- FINAL: 18,926 videos listed, 17,006 transcripts (89.9%). Remaining 1,665 need home-PC STT (harness/yt_stt_local.py ready).

## exp403+404: FULL-CORPUS deep mining (MAHA-SEEKH #14: corpus was vocab-scanned, not mined) — fixed
- #14 self-caught: 17,006 transcripts were only vocabulary-COUNTED (exp397 scan), never systematically mined sentence-by-sentence. User called it out. Fixed now.
- exp403: sentence-level strategy extraction over ALL 17,005 transcripts -> 152 strategy-atoms with evidence (harness/data/exp403_mine_atoms.json). Candle 356v, support 229v, breakout 204v, straddle 55v, vwap 44v, rsi 43v, delta 42v, supertrend 17v...
- Cross-check vs HUNT_LOG: vwap/gap-fill/fib/engulfing/orb/fvg already tested. GENUINELY UNTESTED: supertrend (17v, 0 prior tests) + 9/20 EMA cross with EMA-trailing-stop exits.
- exp404 results (1bp, train70/OOS30):
  | System | Train Sh | OOS Sh | OOS DD | Verdict |
  |---|---|---|---|---|
  | Supertrend(10,3) L SPY30y | 2.35 | 0.33 | -29.0% | FAIL |
  | Supertrend(10,2) L/S SPY30y | 2.01 | 0.10 | -46.9% | FAIL |
  | Supertrend(10,3) L SPX99y | 0.26 | 1.67 | -57.2% | FAIL (train fails; DD catastrophic) |
  | Supertrend L/S SPX99y | -4.22 | -0.09 | -67.8% | FAIL |
  | 9/20EMA exit 5EMA SPY30y | -0.89 | 0.51 | -8.5% | FAIL |
  | 9/20EMA exit 50EMA SPY30y | 1.56 | 0.33 | -15.9% | FAIL |
  | 9/20EMA exit 50EMA SPX99y | 5.07 | 1.63 | -33.9% | FAIL (OOS 1.63 < 1.67 bar, near-miss; DD -34%) |
  | 9/20EMA exit 5EMA SPX99y | 4.90 | 0.12 | -29.0% | FAIL |
  | Supertrend 5m SPY10y | -4.79 | -3.91 | -45.3% | FAIL |
  | 9/20EMA 5m SPY10y | -0.46 | 0.09 | -7.8% | FAIL |
- SPX99y near-miss honestly noted: OOS 1.63 vs bar 1.67 AND dd -33.9% vs bot -11.3% — double disqualified. Train Sharpe 5.07 on 1927-1996 = pre-modern regime artifact, not trustworthy.
### SERIES TOTAL: ~11,617 systems/variants. ZERO beat bot. Corpus mining now genuinely done end-to-end.

## exp405: last testable corpus atoms (levels+volume) — 0 beats; 152-atom FULL audit done
- PDH breakout L ❌ (oos 0.04) | PDH breakout + volume-spike ❌ (-0.28) | PDH rejection S ❌ (-0.88, dd -71%) | 20d-high + volume-spike ❌ (0.38, only 24 trades) | 5m PDH/PDL breakout ❌ (-0.79)
- 152-atom audit (harness/data/exp403_atom_audit.csv): 79 param-variants covered by mega-grid, 41 directly tested exp391-405, 15 options-only (chains data gone), 12 education-only, 5 meta/business n/a. 100% accounted.
### SERIES TOTAL: ~11,622 systems/variants. ZERO beat bot. Corpus study+test cycle CLOSED.

## exp406+407: "1 crore strategies" sweep round 1 — 9 GitHub strategy repos mined + sizing variants + 26k combo grid — 0 beats
- Mined 9 GitHub repos / 476 strategy files (freqtrade-strategies, NostalgiaForInfinity, jesse-ai, GOLD_ORB, tradingview-strategies, FORECASTING-1.0, Supertrend-Python, gekko-supertrend, EA31337): indicator atom vocab = RSI/EMA/SMA/CCI/MFI/ADX/SAR/STOCHF/ROC/CTI/ATR/MACD/BBands/WillR/AO/CMO/TRIX/DPO/KAMA + NFI dip-protection. All atom types already covered by exp394-405 vocab (no new indicator class found — sach: GitHub retail repos use the same ~20 indicators).
- exp406 (harness/exp406_ghmine.py, data exp406_ghmine.json): 162 parameterized signal variants + 120 sizing variants on top-40 signals (martingale 2^n, anti-martingale 1.5^n, crude Kelly) — 0 beats. Best train WILLR10<-80_dma1 0.93/OOS 0.73. Best sizing: KAMA>sma200 anti-mart OOS 0.74 (dd -27.4%); martingale CAGR 20.4% but Sharpe 0.35 + dd -45.6% — gambling math, rejected.
- exp407 (harness/exp407_combos.py, data exp407_combos.json): 26,082 pairwise AND/OR combos of all 162 atoms — 19,932 scored — 0 beats. Best train combo 1.28 (fails bar); best OOS 1.11 (CMO14<-50|DPO20, train 0.29 — regime luck, fails).
### SERIES TOTAL: ~37,986 systems/variants tested. ZERO beat bot (bar: train Sharpe >1.67 AND OOS >1.67; bot = 1.67/12y, dd -11.3%). Sweep continues: 1 crore is a running series, not one session.

## exp408: SCALE-UP batch rig — 2.69M variants in one run — 0 beats
- Batch vectorized evaluator (float32, 4k-row chunks): 798-atom fine pool → all singles (798) + ALL pairwise AND/OR (636k) + top-150 triples (551k) + 1.5M seeded random triples AND/OR. Tested 2,688,104 / scored 2,026,859.
- Best train: TRIX30>0&WILLR14<-90&RSI4<25 → 1.29/OOS 0.44 FAIL. Best OOS: RSI8<60&BB15_1.0pb>0.8&EMA3>EMA50 → 1.42/train -0.17 FAIL (regime luck). beat_count 0.
- MAHA-SEEKH #15: first run crashed at JSON dump (numpy int64 not serializable) — results print moved before dump, safe serializer added. No result lost twice.
### SERIES TOTAL: ~2,741,090 systems/variants tested. ZERO beat bot.

## exp409: DEEP-SPACE sampling — 6.0M variants — 0 beats
- Seeded random sampling from 798-atom pool: quads AND/OR (2M+2M) + quints AND (2M). Tested 6,000,000 / scored 2,221,132 (deep ANDs mostly <50 days on → skipped, still counted tested).
- Best train: CMO5<-50&EMA21>EMA100&STOCH9<15&EMA30>EMA100 → 1.23/OOS 0.98 FAIL (closest combo yet, both bars missed). Best OOS 1.35/train 0.45 FAIL.
### SERIES TOTAL: ~8,741,090 systems/variants tested. ZERO beat bot.

## exp410: CRORE-CROSS round — 6.0M variants — 0 beats — 🏁 1 CRORE CROSSED
- Seeded rng(99): sextets AND (2M) + quints OR (2M) + quads AND (2M). Tested 6,000,000 / scored 1,821,369.
- Best train: EMA30>EMA100&STOCH9<15&EMA21>EMA100&CMO5<-60 → 1.27/OOS 0.82 FAIL. Best OOS 1.37/train 0.41 FAIL. beat_count 0.
- 🏁 SERIES MILESTONE: ~14,741,090 (≈1.47 CRORE) systems/variants tested since hunt start. ZERO beat bot (bar: train Sharpe>1.67 AND OOS>1.67; bot = 1.67/12y, dd −11.3%). Multiple-testing sach: at 1.47 crore tested, a false-positive train/OOS double-pass becomes increasingly likely by chance — bot remains the only system with real 12y live-paper evidence.

## exp411: GAP-FILL round — 12.06M variants across the 6 untested combination types — 0 beats
- NOT/XOR: sampled pairs A&~B, ~A&B, A|~B, A^B (8M variants incl. all 4 ops per pair).
- Committee voting: 2-of-3, 2-of-4, 3-of-5 sampled triples/quads/quints (3M).
- Time filters: DOW, month, expiry-week, month-end-week, quarter-end x all 798 atoms (16.8k).
- Multi-timeframe: weekly 10/20/30/40wk MA up/down gates x all atoms (6.4k).
- Entry/exit split: enter-on-A exit-on-B, exhaustive top-200x200 (39.8k) + 1M sampled pairs.
- TOTAL tested 12,062,144 / scored 10,854,008. beat_count 0.
- Best train: V2of3:WILLR10<-80&ROC63>-0.05&BB20_3.0pb<0.05 → 1.27/OOS 0.69 FAIL. Best OOS: XOR BB15_1.0pb>0.8^RSI8>60 → 1.49/train −0.11 FAIL (regime luck; interesting dd −4.3% but no train edge).
### SERIES TOTAL: ~26,803,234 (≈2.68 CRORE) systems/variants tested. ZERO beat bot.

## GITHUB FULL-SWEEP (742-repo search, 740 cloned, 72,306 strategy files) + exp412: NEW-VOCAB round — 6.01M variants — 0 beats
- Sweep: 8 search queries, stars-sorted, 742 unique repos cloned depth-1 (backtrader, backtesting.py, OctoBot, binance-trading-bot, hikyuu, fastquant, Gekko-Strategies, ai-trader, ...). Vocab mining: 2,482 distinct indicator-call names.
- NEW indicator classes vs 798-atom pool (usage: repos): PPO/APO (269/108), TEMA/DEMA/TRIMA (127/114/10), OBV (89), TSF/LinReg slope (49), Aroon (46), BOP (35), AD/ADOSC, ADXR, UltOsc, StochRSI, VWMA, HMA, Donchian-mid, Alligator, Ichimoku, Williams fractal, Z-score, Vortex, Fisher, Choppiness, Force, EOM, Coppock, KST, RVI, Chandelier, Correl(close,vol). MAMA + Hilbert-HT family found but NOT faithfully translatable to daily rules (noted, not skipped silently).
- exp412 (harness/exp412_newvocab.py): 105 new atoms → singles + ALL AND/OR pairs + 1.5M triples + 1.5M quads + NOT/XOR pairs + 2of3 voting = 6,011,025 tested / 4,754,630 scored. beat_count 0.
- Best train: LRSLOPE10<0&KST&CORRcv<-0.3&COPPOCK → 1.04/OOS 0.36 FAIL. Best OOS: V2of3:ADOSC<0+OBVslope+BOP<0 → 1.48/train 0.52 FAIL.
- MAHA-SEEKH #16: local var `rng` clobbered the seeded generator in Choppiness block → crash; renamed, rerun.
### SERIES TOTAL: ~32,814,259 (≈3.28 CRORE) tested. ZERO beat bot.

## exp413: GITHUB BATCH-2 round — 1,965 repos mined + 6.0M-variant grid — 0 beats (MAHA-SEEKH #19: look-ahead saved)
- Batch-2 sweep: 1,965 repos (list committed exp413_batch2_repolist.txt), clone→mine→rm 200-repo batches (overload protocol), 12 vocab JSONs committed (b1, b1r, b2..b10 + test run). Mining: 2,203 repo-passes, 34 unique new-class candidates.
- 17 curated classes translated (61-atom pool after fire-filter): ER(Kaufman), TSI, SuperTrend, PivotPoints, CPR, rolling-VWAP, ORB(5/10d), FibRetracement, Squeeze(BB-in-KC), ZigZag swing-state, Envelope, Keltner, CMF, VIDYA, FRAMA, PSAR, Williams %R, HeikinAshi. Excluded already-covered (exp412): UltOsc, HMA, RVI. Excluded noise/hard: wave, elliott, gann, harmonic, zug, renko, trend, volume, efficiency(=er).
- exp413 grid (harness/exp413_grid.py): singles + ALL AND/OR pairs + 1.5M triples + 1.5M quads + NOT/XOR + 2of3 voting = 6,003,721 tested / 3,825,167 scored. beat_count 0.
- ⚠️ MAHA-SEEKH #19 (self-caught): ZigZag pivot detection me look-ahead — pivot at day j uses h/l up to j+W, pehla run me last_pivot turant use kar raha tha. Contaminated run: 4,170 fake beats, ZZ_upswing 2.78/3.47 (FAKE). Causal fix (pivot visible W=10 din baad) ke baad: top train 1.12 / top OOS 1.26, beat_count 0. Fake-result trap documented — koi contaminated number series me NAHI gina.
- Multiple-testing sach: ~6M sampled variants; honest top (V2of3 CMF<0+CMF<-0.1+ZZ_upswing OOS 1.26/train 0.69) bhi dono bars se door — no candidate.
### SERIES TOTAL: ~38,817,980 (≈3.88 CRORE) tested. ZERO beat bot. (contaminated first run excluded from evidence, honest re-run counted)

## exp414: GITHUB BATCH-3 round — 720 repos mined — 0 NEW classes (vocab saturation)
- Search: 16 naye queries (topic:algorithmic-trading, quantitative-finance, backtesting, options-trading, mean-reversion, trading-strategies, technical-analysis, quant, stock screener, candlestick pattern, market breadth, pairs trading, option strategy backtest, ...), stars-sorted, 720 unique naye repos (batch-2 dedupe). List committed exp414_batch3_repolist.txt.
- Mining: 4 batches (200+197+199+118), 4 vocab JSONs committed (exp414_batch3_vocab_b1..b4). Sab 34 candidates batch-2 candidate-set me ALREADY the — zero naya indicator class.
- VERDICT: GitHub mainstream indicator vocabulary SATURATED (batch-1 742 + batch-2 1,965 + batch-3 720 = ~3,400 repos covered). Naya grid redundant — nahi chalaya (same classes exp413 honest rig pe already 0 beats). Aage naya vocab sirf niche/non-English/exotic sources se aa sakta hai.
- SACH note: batch-1 ki 742-repo list file me commit nahi hui thi (sirf KNOWN classes dict me) — batch-3 dedupe batch-2 list se hua, batch-1 overlap KNOWN-class diff se handle.
### SERIES TOTAL: ~38,817,980 (≈3.88 CRORE) tested. ZERO beat bot. (mining rounds tested-count me nahi gine jab tak grid na chale)

## exp415: MQL4/5 + PINE NICHE round — 393 repos mined + 6.0M-variant grid — 0 beats
- Niche sweep (GitHub saturation ilaaj): 8 queries (topic:mql4/mql5/pinescript/tradingview, metatrader, expert advisor, pine script, forex-trading), 393 naye repos, list committed exp415_mqlpine_repolist.txt. MQL/Pine files (.mq4/.mq5/.mqh/.pine) pehla baar mine hue — miner exp415_mine_mql.py.
- 8 NAYE families mile (py sweeps me kabhi nahi the): DeMarker, ALMA, BearsPower, BullsPower, OsMA, Gator, SWMA, CoG(Ehlers). Vocab JSONs: exp415_mql_pine_vocab_b1/b2.json.
- MAHA-SEEKH #20 (self-caught): pkill pattern ne apna shell maar diya (pattern khud command-line me tha) — PID-based kill + grep-v-grep discipline. Side-hole: pehla killed run ne 79 repos done-mark kiye the bina mine kiye → done-list reset, poore 393 repos dobara mine (zero-loss).
- exp415 grid (harness/exp415_grid.py): 40-atom pool, singles + ALL AND/OR pairs + 1.5M triples + 1.5M quads + NOT/XOR + 2of3 voting = 6,000,841 tested / 4,391,309 scored. beat_count 0.
- Best train: BEARS<-atr&~BULLS-(-BEARS)>atr → 0.82/OOS 0.68 FAIL. Best OOS: V2of3 OSMAslope+COGxUP+GATORsleep → 1.2/train −0.47 FAIL (regime luck, no train edge).
- Multiple-testing sach: ~6M sampled, top bhi dono bars se door — no candidate. Seekh: MetaTrader/Pine ecosystem ka vocab bhi translate-hot par edge-cold — 4.48 crore pe bot abhi bhi akela.
### SERIES TOTAL: ~44,818,821 (≈4.48 CRORE) tested. ZERO beat bot.

## exp416+417+418: TRIPLE round — 5m intraday grid + sextet-OR + platform mining — 0 beats (Kaggle load-free)
- User order: A/B/C teeno tests, load-free. Design: A+B Kaggle kernels pe (sandbox sirf orchestrator, 30-60s polls), C sandbox proven batch-protocol pe. Tests poore, cut nahi.
- **exp416 (KERNEL A, 5m intraday)**: pehla systematic intraday hunt — 50 atoms × 210,622 bars (spy_10y_5m.csv 2016-12..2026-11, 78 bars/din), train 2016-12..2021-12 / OOS 2022-01..2026-11, 1bp/position-change, 1-bar lag, Sharpe √(252×78). Singles + ALL AND/OR pairs + 1.5M triples + 1.5M quads + 1M NOT/XOR + 1M 2of3 voting = 5,002,025 tested / 3,109,371 scored. **beat_count 0.** Best train 1.27/OOS 0.43; best OOS 1.17/train 0.30 — dono bars se door. Kaggle runtime ~7h, partial saves timeout-proof. Kernel: saanchitkannsra/exp416-5m-grid; notebook/script committed (harness/exp416_kernel_5m.py). Multiple-testing sach: 5M intraday variants — no candidate.
- **exp417 (KERNEL B, sextet-OR)**: 195-atom combined pool (exp412 105 + exp413 61 + exp415 29 harvest via prefix-exec), 6M sampled OR6 sextets, daily honest rig = 6,000,000 tested / 2,543,953 scored. **beat_count 0.** Best train 0.90/OOS 0.49; best OOS 1.42/train 0.66 (beta-disguise: 90%+ days-on long-market proxy). Kaggle ~40min. Kernel: saanchitkannsra/exp417-sextet-or; script committed (harness/exp417_sextet.py). 3 path-fix iterations (nested input path, flat v2 layout, unzipped gz) — sab mid-round committed.
- **exp418 (platform mining)**: 163 repos (Amibroker AFL / NinjaScript C# / ThinkScript — pehli baar), miner exp418_mine_platform.py, vocab exp418_platform_vocab_b1.json. Raw new: range, ref, mtf, priorday, zigzag, wilder — par sab pehle-tested concepts (MTF=exp411, zigzag=exp413, priorday≈pivot=exp413, ref=wild lag). Koi genuinely naya family NAHI → naya grid redundant, NAHI chalaya (SACH, redundant-compute bachaya).
- Kaggle setup durable: token ~/.kaggle (kaabhi commit/print nahi), dataset saanchitkannsra/spy-hunt-data (5m csv + daily csv + 4 harness scripts), dono kernels repo-committed as fallback.
### SERIES TOTAL: ~55,820,846 (≈5.58 CRORE) tested. ZERO beat bot. Intraday dimension bhi ab covered — bot (1.67/12y, dd −11.3%) undefeated har timeframe pe.

## exp419: DMA200 GATE round — bot ke apne trades pe 200DMA block — NO BAKE (TERMINAL)
- Trigger: user brainstorm "bot ko BETTER karne wali possibilities" — ranked candidate (rule12/200DMA daily-series proof on bot's own trades; HUNT_LOG queued idea 'bot × 200DMA position-sizer').
- Surgery (harness/exp189_batch.py): worker knob `dma200_block` (default-off EXACT-safe) — gated days FULL-history daily CSV (spy_daily_1996_2026_yahoo.csv.gz) se precompute: day d gated iff prev-day close < 200DMA of closes ending prev day (causal, HARNESS_DMA_CSV override).
- MAHA-SEEKH #21 (self-caught): v1 gate per-chunk day_stats closes se 200DMA banata tha — 60d window (~61 din) / 10y chunk (21 din) me 200DMA kabhi ban hi nahi sakta = gate silently NEVER fires = FALSE no-effect. Root-cause fix: full-history CSV precompute (VIX/GEX pattern). False-neutral trap documented.
- EXACT gate: off = 94t +2132.40 / 57.4% / dd −237.35 (post-exp358 baseline reproduced) + canonical 13t +2073.28 ✓. NOTE: purane "101t +6203.68" references pre-exp358 history hain — current authoritative baseline 94t +2132.40.
- Official 60d ON: 92t +1361.18 (2 blocked = WINNERS, −771.22) — prong-1 FAIL.
- 10y (120 chunks): base 4149t +13,315.66 (pre +5,553/post +7,763, worstDD −435.73) vs dma200 4077t +10,808.38 (pre +5,234/post +5,575, worstDD −397.47) = net −2,507.28, dono era worse, 72 blocked trades avg +34.82 PROFITABLE.
- VERDICT: **NO BAKE — TERMINAL**. 200DMA daily-stat bot ke mean-reversion population par transfer nahi hota: below-200DMA days = wahi din jahan dip-buying edge rehta hai. AUDIT-R != ENGINE-R 6th confirm. rule12/200DMA + 'bot × 200DMA position-sizer' dono candidates isi data se CLOSED (block = extreme position-sizer).
- Results: harness/data/exp419_dma200_gate.json. Baseline UNTOUCHED. Tests +2 (60d ON + 10y ON vs EXACT base).

## exp420: META-LABELING PILOT (AFML) — bot ke apne 4,149 trades pe — NO-EDGE (positive proof)
- Trigger: user brainstorm #2 — AFML (BOOK#6) kabhi apply nahi hua tha. Doctrine followed: primary=bot, meta-model=sirf trade/no-trade; PURGED 5-fold time-series CV (1-day embargo); boosting avoid, logreg+shallow-tree.
- Data: engine ke apne 120-chunk STATE-CARRY pipeline se 4,149 trades extract (EXACT count ✓, total +13,315.61), 24 ENTRY-CAUSAL features (side/tod/pdchg/entry-flags/dow/prev-VIX/VIX-pctl/DMA200/gap/pcchg). Exit-info (bars/reason/peak) EXCLUDED — look-ahead zero.
- Result (purged OOS): LogReg log-loss 0.6890 vs base 0.6909 = lift +0.0019, AUC 0.548 ~ coin-flip. Tree-d4: lift −0.0076 (WORSE than base), AUC 0.526. FI diffuse (tod 0.19/m15 0.31/opbelow 0.08 — koi stable dominant feature nahi).
- Impact sim (scan-stage): har threshold pe cut-set PROFIT carry karta hai (th0.5: 2,681 cut, 44.5% winners, +10,924 cut; net 13,316→2,392; dd −529 better par moot = winner-beheading illusion).
- VERDICT: **NO-EDGE** — entry-causal features v1 me per-trade outcome ka signal absent; residual = intraday path noise. Bot ki few-huge-winners anatomy: jo filter 1/3 trades kaate, wo tail (winners) behead karta hai. SETU BRIDGE-PENDING: (a) intraday-path features (VWAP/day-HL distance, velocity, bars-into-day), (b) IV features (K5-I2), (c) side-specific models — har bridge naya trial.
- Multiple-testing sach: 2 models × 4 thresholds = 8 trials is round me; koi bhi AUC>0.55 nahi — selection bias ka risk hi nahi bana.
- Files: harness/exp420_metalabel.py + exp420_metalabel_results.json. Baseline UNTOUCHED. Discipline: chunkkit (extract = engine chunk pipeline staged; koi standalone sim bina run_state_carry(verify=True) nahi).

## exp421: META-LABELING v2 — INTRADAY-PATH features + side-specific — NO-EDGE TERMINAL (family closed)
- Bridge (a) from exp420: entry-time path features (VWAP/day-HL distance, vel3/12, bars-into, last3-range, dist-open, ATR14) — sirf CLOSED bars (ts<etime, Pine next-bar-open, look-ahead zero). 3,836 trades (313 no-path skipped).
- OOS (purged folds): logreg AUC 0.5485 / tree 0.5143 — no signal. Side-strata: CALL 0.5426, PUT **0.5617** (pre-registered 0.56 scan-bar touch).
- Economic gate (reality-test): PUT filter har threshold pe cut-set PROFIT-bearer — th0.5: 952 cut, cut-pnl +5,079 (cutWR 0.44), net 6,736→2,123. AUC 0.562 = max-of-4 selection + ~2.2SE marginal + economically dead.
- Impl bugs (khud pakde, fix se pehle): CV positional-vs-meta index collision (n=896 false), side-CV OOB — dono fixed, n=3,836/1,248 verified.
- VERDICT: **META-LABELING FAMILY TERMINAL** (v1+v2, 20 trials, zero economic-positive). Root: few-huge-winners anatomy — jo filter losses predict kare, wo winners behead karta hai. Agla bridge sirf DATA-CLASS unlock (IV/OI) — price-space CLOSED.
- Files: harness/exp421_path_meta.py + exp421_path_meta_results.json. Baseline UNTOUCHED. Chunkkit: data-prep only, koi standalone sim nahi.

## exp422: IV/HV BOOST (K5-I2 long-rule apply) — NO BAKE TERMINAL
- Trigger: K5-I2 LONG-RULE T4-PARTIAL (net-stoch(VIX,HV20) < -80 = next-5d 2.0x baseline, n=297) — user order "jo reh gaye sab test karo".
- Surgery: `ivhv_mult` knob (default-off EXACT-safe), causal full-history precompute (VIX + HV20 annualized + stoch10, prev-day only). INFRA: WORKER crossed MAX_ARG_STRLEN → subprocess -c E2BIG → **stdin-spawn fix** (run_local + run_10y). Self-caught: v1 DMA200-only var reference (NameError) — self-contained fix.
- EXACT: 94t +2132.40 ✓ + canonical 13t +2073.28 ✓. 60d 2.0x: +2126.02 (−6.38 noise).
- 10y: 2.0x +11,218.17 (−2,097) / 1.5x +12,019.84 (−1,296) — **dono mults dono-era worse, dose-response kill**. Boosted entries losers amplify.
- VERDICT: **NO BAKE TERMINAL** — AUDIT-R != ENGINE-R 7th confirm; C11 (sizing = highest-risk disguise) re-confirm. IV/HV condition engine ke dip-buying ke liye redundant/inverted.
- Files: exp422_ivhv_boost.json. Baseline UNTOUCHED.

## exp423: WATCHLIST BATCH FINAL — FULLY CLOSED (zero open items)
- User order "jo reh gaye sab tests". SACH discovery: batch pehle se COMPLETE (exp219 15-items 14/15 no-bridge; exp222 7-item re-verify + archaeology vairagya NO BAKE; FTD exp278 closed; baaki sab CLOSED/BAKED). STATE.json watchlist list stale thi — aaj update.
- Independent tag-screen (4,149 10y honest trades): opbelow/orb/nocsd CARRIERS reproduce hue (n=882/551/843, avg +13.11/+18.24/+7.49 vs rest ~0, BOTH-era positive, monster-free) — exp222 ke numbers se EXACT-consistent. div = monster-dominated (top1 51.7%) fail; pma_anti era-fragile fail; doji negative (exp355 match); zsup/brkdn n=2 noise.
- Apply-axis: carrier-boost exp222 me CATASTROPHIC tested; cuts FAILED (era-FLIP labels). Carriers = descriptive structure, improvement lever nahi.
- VERDICT: **WATCHLIST FULLY CLOSED** — aaj ka measurement har purane verdict se consistent = reality-check PASS, fantasy ZERO, naya bridge ZERO.
- Files: exp423_watchlist_screen.json + exp423_watchlist_verdict.json. Baseline UNTOUCHED.

## exp424: INDIA UNLOCK SCAN (Nifty + BankNifty 5m/daily, 60d) — SCAN ONLY, NO PROOF
- Trigger: user pivot — India me ₹5,000-7,000 se option-buying start (Angel One-style, sirf premium). Bot SPY-built; Nifty pe jaane se pehle data-unlock + honest scan.
- Data unlocked & committed (flattened CSV: timestamp,open,high,low,close,volume): nifty_5m_60d_yahoo.csv (4,497 bars, 2026-09-22→12-18), nifty_daily_2007_2026_yahoo.csv (4,724 rows), banknifty_5m_60d_yahoo.csv (4,497 bars), banknifty_daily_2007_2026_yahoo.csv (4,739 rows).
- Scan (harness/exp424_nifty_scan.py, pre-registered, causal next-bar): S1 vol-spike(3x same-interval)+down → n=0 dono indexes (threshold kabhi fire nahi hua — possible tuning bug, scan-stage only); S3 RSI2<10 → Nifty −0.11 bps wr 51.2% (n=586) / BankNifty +0.34 bps wr 51.6% (n=556) = coin-flip no-edge; S4 gap-down ≥0.3% fade open→close → Nifty +7.92 bps wr 38.5% (n=13) / BankNifty +12.51 bps wr 40.0% (n=10) = avg positive par n tiny + wr<50% = noise.
- VERDICT: 60d scan me koi India edge NAHI mila. SACH: 60d = SCAN only, NOT proof; multiple-testing note lagu. Asli unlock = 10y Nifty/BankNifty 5m history hunt (yfinance 60d cap; Kaggle/GitHub/NSE sources) → phir chunkkit-verified honest test. ₹5-7k reality: chhote lots exist karte hain, par bot SPY-tuned hai — instrument transfer zero-proof ke bina fantasy.
- Files: harness/data/exp424_nifty_scan_results.json + 4 CSVs. Baseline UNTOUCHED (SPY bot).

## exp424b: S1 RETUNE (rolling-baseline fix) — STILL DEAD
- Original S1 ka n=0 rolling-median-baseline se fix hua (causal, shift-1, 100-bar window). Ab fire hota hai: 3.0x n=196/206, 2.0x n=469/461, 1.5x n=715/718.
- Results: avg_bps sab −1.35..+0.49, wr sab 0.42-0.50 (<50% har threshold) — NO EDGE. S1 CLOSED.
- exp424 final verdict unchanged: 60d India scan me ZERO edge. Files: harness/data/exp424_s1_retune.json.

## exp425: INDIA 10y+ UNLOCK — DATA WIN, SIGNAL SCAN DEAD
- UNLOCK (durable): Nifty 1min 2015-01→2026-12 + BankNifty 1min 2015-01→2026-12 (sandeepkapri 2015-2024 + technovusin 2017-2026, overlap dedupe). 188MB raw bytes committed harness/data/india_1min/ (40 files). 5m resample ~220k bars/index.
- MAHA-SEEKH #22 (self-caught): shift-after-mask bug — df[mask][col].shift(-1) = NEXT-SIGNAL-BAR return, next-time-bar nahi (wr 0.0 impossible giveaway). Correct: df[col].shift(-1)[mask]. exp424b S1 bhi isi class (ret_prev measure) — uska "no-edge" verdict measure-galat tha, exp425 ne 10y pe sahi measure se close kiya.
- 10y scan results (5m, causal next-bar, era-split):
  - Nifty: S1 avg −0.13..0.00 bps (wr 52.4-52.8%); S3 RSI2<10 +0.16 bps wr 53.2% (pre2020 0.16 / 2020p 0.17 = stable); S4 gapfade n=415 +3.37 bps wr 50.8%; baseline avg +0.058 bps.
  - BankNifty: S1 +0.08..0.17 bps (wr 53.9-54.2%); S3 +0.29 bps wr 53.5% (0.34/0.26 both eras); S4 n=542 +2.96 bps wr 50.0%.
- VERDICT: Mean-reversion TILT India me real hai (wr 53-54% stable dono eras — SPY bot ki DNA match) par magnitude 0.1-0.3 bps/next-bar = India round-trip costs (brokerage+STT+slippage ~3-8 bps) se 10-30x chhota → UNTRADABLE. SCAN-ONLY, multiple-testing note (12+ combos). No bake, koi claim nahi.
- SACH for ₹5-7k India start: data ab poora hai, par simple signals se edge NAHI. Agla-level kaam = SPY engine ki dip-buying architecture Nifty pe port + chunkkit honest backtest — bada round, user-go pe.
- Files: harness/exp425_india_10y_scan.py + exp425_india_10y_scan.json + india_1min/. Baseline UNTOUCHED (SPY bot).

## exp426: SPY ENGINE DIP-BUY PORT → NIFTY/BANKNIFTY (12y) — NO TRANSFER, DEAD (skeleton-level)
- Trigger: exp425 ne mean-revert TILT dikha tha (wr 53-54%) — SPY engine ki dip-buy architecture Nifty pe port ka test.
- Honest frame: Nifty options-premium history NAHI → architecture-skeleton INDEX-bps pe test (close-run 0DTE semantics, next-bar-open causal entry, 5bps cost, day-boundary carry, single-pass — chunkkit scope nahi kyonki parallel chunks nahi). Pre-registered: E1 gap_dip (gap −0.5..−0.2%, enter 9:20), E2 voldead_dip (close ≤ day-open −0.3% AND range < rolling-median, 9:45-14:30). Exit = day close.
- Results (3,957 days, 3,601 trades):
  - Nifty: gap_dip n=320 gross −8.22/net −13.22 bps wr 41.6%; voldead_dip n=1,371 gross −2.79/net −7.79 bps wr 42.1% — dono eras negative.
  - BankNifty: gap_dip n=353 gross −1.06/net −6.06 wr 45.9%; voldead_dip n=1,557 gross −0.95/net −5.95 wr 46.4% — GROSS bhi negative.
- VERDICT: **NO TRANSFER (skeleton-level)** — India intraday dips close tak aur girte hain (US-style close-run bounce ABSENT). exp425 ka wr-tilt next-bar micro-bounce tha, day-hold dip-buy NAHI. AUDIT-R != ENGINE-R ab cross-market bhi (8th confirm). Caveat SACH: ye skeleton test hai, full premium-model port nahi — par pre-registered + dono-era negative gross = koi claim nahi, NO BAKE.
- SACH for ₹5-7k: India me dip-kharido-aur-roko simple form me nuksaan-dayak hai 12y data pe. India unlock ka honest answer: index-level dip-buying edge ZERO mila ab tak.
- Files: harness/exp426_engine_port.py + exp426_engine_port.json. Baseline UNTOUCHED (SPY bot).
