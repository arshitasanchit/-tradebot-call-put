# CHECKPOINT.md — PROJECT DIARY

Scope: `arshitasanchit/Call-put-resume-`. Bot-1 ki purani detailed history purani repo `arshitasanchit/-tradebot-call-put` ke `CHECKPOINT.md` me rahegi; ye file is resume repo ka current diary hai.

## 2026-12-24 — Resume bundle + common rulebook

- Dono Google Docs chats fully read kiye; transcripts secret-scan ke baad `chats/` me durable kiye.
- Expiry-day NIFTY short-put backtest 2020–2024 reproduce kiya: scripts `backtest/`, per-trade results `backtest/results/`, staged evidence `harness/data/`.
- Aggregate baseline: **249 trades, 228 wins / 21 losses, 91.57% WR, net +₹47,286.25, max DD ₹13,390, worst trade −₹11,402.50**. Zero transaction costs; chronological drawdown.
- Variants: 15:00 exit **89.96% WR / +₹43,538.75**; 5× premium stop **85.94% WR / +₹42,326.25**. Koi universal stop-loss nahi mila.
- Position sizing baseline: 0.50× → net **+₹23,643.13**, max DD **₹6,695**; 0.25× → net **+₹11,821.56**, max DD **₹3,347.50**. Win rate unchanged.
- Resume bundle banaya: README, STRATEGY, backtest guide/results, chat transcripts, compact settlements, manifest.
- Common rulebook banaya: `AGENTS.md`, `STATE.json`, `RESTORE.md`, `JOURNEY.md`, `memory/` folder, `harness/data/` staging.
- Continuous memory-update rule add kiya: har chat message process hote hi + active work ke ~1 minute interval par `memory/` update; resume-point change par `STATE.json`/`CHECKPOINT.md`/`RESTORE.md` saath update; session-end par turant durable commit.
- Delivery: new repo branch `vibe/rulebook-72a178`; purani repo existing draft PR #17 branch `vibe/resume-bundle-72a178` me same bundle add kiya.

## 2026-12-24 — Options-lab exact backtest 2017–2026

- Candidate #1 options-lab expiry-put 0.75% OTM ko exact parity-forward, nearest-strike, 15:00–15:30 parity-settlement, dated lot aur quoted costs ke saath backtest kiya.
- Coverage: 2017–2019 Zenodo monthly index-point; 2020–2024 Kaggle full-chain; 2025–2026 HF + Dhan union (**93 usable sessions, 86 trades, 7 skipped**). 2024 Nov–Dec missing; 2026 ke 10 expiry days ka source nahi mila.
- Aggregate index 2017–2026: **369 trades, 92.95% WR, net +1,607.87 points, max DD 306.18**.
- Aggregate rupee 2020–2026: **335 trades, 92.54% WR, net +₹83,709.49, max DD ₹17,298.38, worst −₹11,800.90**.
- Last-30 holdout (2026-01-27..2026-12-01): rupee **86.67% WR, net +₹5,366.92**; train 93.11% WR. Regime-dependent result; live edge prove nahi.
- Full scripts/results: `backtest/options_lab/`; detailed table: `backtest/options_lab/RESULTS.md`.

## 2026-12-24 — Candidate #2 expiry-morning-range-condor independent backtest

- Source rules aur original 107-trade log inspect kiye; independent runner banaya with exact range/PCR/leg/target/time-exit/cost logic.
- Coverage: **261 candidate sessions; 157 Kaggle / 92 HF / 12 missing source files**. Eight 2024 Nov–Dec HF files extracted from existing part_010; four additional HF files downloaded with SHA256 verification.
- HF OI zero-filled samples ko donon variants mein preserve kiya: raw literal result **69 trades / 79.71% WR / +₹16,872.41**; disclosed forward-filled result **96 trades / 81.25% WR / +₹28,431.88, max DD ₹7,578.92**.
- Common-date comparison (**95 dates**): independent **82.11% WR / +₹29,124.14** versus original **82.11% WR / +₹28,911.38**; difference **+₹212.76**.
- 12 original dates not reproduced: two PCR-borderline dates and ten missing/incomplete options sessions; one extra independent date `2021-11-25` retained and documented.
- Verification: refactor rerun identical; `backtest/expiry_condor/aggregate_results.py` recomputation **PASS**.
- Full scripts/results/coverage: `backtest/expiry_condor/`; memory log: `memory/2026-12-24/expiry-condor-backtest.md`.
- Delivery: PR #1 commit `89b00db3759c765a7851ebf7106e133ae372d334`; PR #17 commit `020f11edfefd2772298295b1a5d6942185814c33` (GitHub API unsigned commits because local signing is broken). Remote key-file hashes matched. PR #17 `test` CI was pending at last check.

## 2026-12-24 — Candidate #3 weekly-atr-band-strangle bounded independent rerun

- Source rules and original 241-trade log inspected; independent engine implemented with 11:15 entry, five-week Wilder futures ATR, parity-forward ATM, Black-76 delta floor, VIX filter, high-based 2.5x/3.0x stops, expiry walk, and source costs.
- Bounded genuine-data coverage: **2021-10-01 through 2024-10-31**. 179 HF weekly option files hash-verified; Kaggle F1 futures restored through 2024-10-31; independent daily HF VIX used and disclosed as not the original intraday series.
- Independent result: **159 trades, 131 wins / 28 losses, 82.39% WR, net +₹42,358.38, max DD ₹4,107.50, worst −₹3,716.25**. One fail-closed skip: `2022-02-25` previous VIX 31.98 > 30.
- Year-wise: 2021 13 trades / +₹2,793.00; 2022 51 / +₹18,075.70; 2023 52 / +₹8,251.78; 2024 through October 43 / +₹13,237.90.
- Original full baseline remains **241 trades / 80.91% WR / +₹39,348.16 / max DD ₹29,102.44**. Original same-period subset: 159 trades / 82.39% / +₹36,570.08.
- Common-date comparison (**156 dates**): both **82.69% WR**; independent **+₹41,839.77** versus original **+₹36,893.69**, difference **+₹4,946.08**. 120/156 common-date net P&Ls match exactly; differences are retained and explained by ATR/VIX/source-chain gaps.
- Full #3 period through 2026-09-30 is **not** claimed: genuine F1 futures after 2024-10-31 remain missing. No missing futures, VIX, strikes, or prices were fabricated; zero estimated expiry exits in this independent run.
- Instrument/capital: NIFTY 50 weekly options, two short legs CE+PE without wings, fixed qty 65. Source approximate margin ₹1,40,000/lot; ₹5,000–₹15,000 cannot trade one lot.
- Scripts/evidence: `backtest/weekly_strangle/`; staged comparison: `harness/data/weekly_strangle_comparison.json`; memory log: `memory/2026-12-24/weekly-strangle-backtest.md`.
- Verification: `python3 backtest/weekly_strangle/aggregate_results.py` → **VERIFIED: stored summaries, skips, and common-date metrics match**.

## 2026-12-24 — Candidate #4 Nifty-Algo-Engine TPMR exact source-code rerun

- Source rules inspected: daily 15:25 IST TPMR, SMA50 regime, RSI(2)<10 or IBS<0.15 entry, previous-high/time exit, 8×ATR disaster stop, source cost and 65-unit lot.
- Public `technovusin/nifty50-historical-data` input validated: **888,302 unique regular-session bars**, 2017-04-03 through the explicit 2026-11-06 cutoff; 20 files / 57,740,838 bytes, raw CSVs not committed.
- Full-November input was correctly excluded because it adds two later trades; the research cutoff produces the original window.
- Independent source-code rerun: **all 153 compact trades byte-identical and summary JSON identical** to the original. SHA256 compact log `18ad904161116fc1503e96d35dbd6ee3751f9deaf3ba0085d00b1e7f89b97bbb`; summary `ae7327b477e581dd77ef2c634f9e486e3d29563f0284b37268de100d4e6620e1`.
- Result: **153 trades, 111 wins / 42 losses, 72.5% WR, +6,059.7 points, +₹393,882.32 per 65-unit lot, PF 1.57, max DD 1,931.7 points / ₹125,560.32, worst −1,120.1 points / −₹72,803.92**.
- In-sample 2017–2022: 92 trades / 70.7% WR / PF 1.51. Out-of-sample 2023+: 61 / 75.4% / PF 1.62.
- Year-wise rupee results, drawdowns and worst trades are in `backtest/tpmr/RESULTS.md`; year-wise DD resets at each entry year.
- Capital: source research recommends at least 2× approximate max DD per lot = **~₹2.51 lakh** plus actual exchange/broker margin and buffer. Source `capital_per_trade=100000` is paper notional only; exact margin was not supplied and was not invented.
- Instrument: NIFTY index signals; source execution via NIFTY futures or deep-ITM options, with futures basis/rollover not modelled.
- Verification: `python3 backtest/tpmr/aggregate_results.py` → **VERIFIED: exact trade log, summary, year-wise metrics, and risk calculations match**.
- Bundle: `backtest/tpmr/`; staged evidence: `harness/data/tpmr_comparison.json`; memory: `memory/2026-12-24/tpmr-backtest.md`.

## 2026-12-24 — Candidate #5 PSAR bounded available-bar rerun

- Source rules and original 1,338-trade log inspected; original bounded subset through 2024-10-31 is 835 trades / 39.4012% WR / +₹252,316.05 / max DD ₹301,325.44.
- Restored genuine Kaggle F1 data through 2024-10-31 and public NIFTY spot for basis/roll validation; no full-period F1 source through 2026-09-30 was found. Spot was not substituted for futures.
- Thirty-seven monthly roll last-trading-day candidates were checked against public NSE bhavcopy files with URL/byte/SHA256 manifest. Holiday label versus last-trading-day differences are preserved.
- Primary unchanged-source adapter uses an inferred +1-minute legacy timestamp alignment through 2022-11-30; raw no-shift sensitivity is also retained. Primary: **835 trades, 328 wins / 507 losses, 39.2814% WR, +₹246,233.09 net, max DD ₹304,357.55**. Raw: 833 trades / 39.1357% WR / +₹172,763.89.
- Validation: **720/835 exact trade-key matches**, **758/835 timestamp/side matches**. This is close but not byte-identical reproduction; timestamp convention materially changes results.
- Coverage ledger: nine F1 and fourteen spot partial/non-standard sessions; two F1 days are truncated at 12:30. Fifteen primary trades touch partial F1 sessions. No missing bars were fabricated; do not call this a complete fail-closed backtest.
- Instrument/capital: one fixed 65-unit NIFTY near-month futures lot, always long/short. Observed margin estimates ₹118,942–₹205,209; source approximate ₹195,000/lot. Risk-based 2× max DD is about ₹6.09 lakh per lot plus actual margin/buffer. ₹5,000–₹15,000 cannot trade one lot.
- Memory: `memory/2026-12-24/psar-backtest.md`. Bundle and verification complete; delivered through PR #1 commit `6fc4df2417ffc5286abc1c3cb592dbbd9d9ee6eb` and PR #17 commit `3f4bcf6258f36dd092fb4be0169d48faec04d182`; all 28 remote files matched byte-for-byte.

## 2026-12-24 — Central strategy register

- Created `STRATEGY_REGISTER.md` as the single durable index for all five candidates: source, test type, data coverage, headline results, capital assumptions, limitations, evidence paths and next actions.
- Registered #1 options-lab, #2 expiry-morning-range-condor, #3 weekly-atr-band-strangle, #4 TPMR and #5 PSAR without removing their original/independent/raw/filled/aligned variants.
- Added the ongoing rule to `AGENTS.md`: every new strategy/test/variant/holdout/data validation must update the central register, memory and resume state; best-result-only overwrites are forbidden.
- Register also records the ₹20,000 capital answer: no standard one-lot live deployment under current assumptions; paper trading or a separately researched smaller instrument would be a different test.
- Memory: `memory/2026-12-24/strategy-register.md`. Delivered through PR #1 commit `4ce2c08169242c699f872fb5ccf920bbde7279c2` and PR #17 commit `4ab0da6b29c38f93ccae0cf30040acd657fc4f89`; all 10 remote files matched byte-for-byte.

## 2026-12-24 — Multi-instrument / small-capital / bot gate

- User ke naye rule ko strategy-finalization gate ke roop me record kiya; abhi bot NAHI banaya, deploy kiya ya live-ready claim kiya.
- Har future strategy ke liye **minimum 2 genuinely different instruments** par same rules test karna mandatory hai; har instrument ka separate result aur combined robustness register me rahega.
- Stock-options ke liye genuine expiry/strike/lot multiplier/unit price/margin/liquidity/cost data zaroori hai; index-only result ko stock options par generalize NAHI karna.
- Small capital (₹2,000/₹5,000/₹20,000) ke liye actual `quantity × price/premium + margin + costs + loss buffer` calculate karna hoga; fractional lots assume NAHI honge.
- Instrument selection sirf high leverage/lot value/low price par NAHI hoga; risk-adjusted capital efficiency, liquidity, max loss, tail reserve aur data quality dekhni hogi.
- Candidates #1–#5 abhi multi-instrument gate **NOT MET** hain; unka status research-only rahega. Bot-ready gate complete hone tak bot NAHI banana.
- Memory: `memory/2026-12-24/multi-instrument-gate.md`. Delivered through PR #1 commit `f8dcc3bcee200e0c311a5353cccd634dc6ae14c6` and PR #17 commit `6831c73c7c7cb755244409151ee5cc8ab5441bba`; all 8 remote files matched byte-for-byte. Bot remains NOT READY.

## 2026-12-24 — Multi-instrument rule refinement

- User ke clarification ke according ab rule hai: **minimum 2 instruments, preferably 4**; zyada instruments better robustness denge.
- Har tested instrument par **same/consistent result** required hai—direction, WR/net/DD ke broad behaviour aur differences explain hona zaroori. Exact identical rupee P&L required NAHI hai.
- Har instrument ka result register me rahega; kisi bhi failing instrument ko chhupa NAHI karna. Bot-ready gate minimum 2 (preferably 4) consistent instrument tests par depend karega.
- Candidates #1–#5 abhi bhi gate **NOT MET** hain; bot status **NOT READY / NOT APPROVED** rahega.
- Delivered through PR #1 commit `85ecd36f2befc920d2749a86a6186ecf5163a34b` and PR #17 commit `4dfd1c0a6ae9433b4a2f5ff6b2768f02fa830d4a`; all 8 remote files matched byte-for-byte.

## 2026-12-24 — Small-capital / integer-lot clarification

- User ke ₹1,000–₹5,000 aur sub-lot example ko clarify kiya: standard exchange contracts par **fractional lots assume NAHI** kiye jayenge.
- Worked example: 1 lot = 100 units aur premium ₹10/unit ho to 1 poora lot ₹1,000 ka hoga; ₹10,000 one-lot contract ke liye ₹1,000–₹5,000 se 1 lot bhi nahi aa sakta.
- ₹1 unit move par P&L = `integer lots × lot multiplier × ₹1` before costs. Higher lot value se profit aur loss dono badh sakte hain; guaranteed higher percentage return NAHI.
- Agar ek poora lot + margin + costs capital se upar ho to scenario **paper-trading-only** rahega. Bot status **NOT_READY_NOT_APPROVED**.
- Delivered through PR #1 commit `4192c26f0626f750d9a5c7d001f81beeb2cb1a46` and PR #17 commit `ed85ea2bab99f790afb20b8fb5f690d358199ec3`; all 5 remote files matched byte-for-byte.

## 2026-12-24 — High-notional / low-premium leverage concept

- User ne is concept ko pehle test karne ka rule fix karne ko kaha.
- Isko **research/backtest hypothesis** ke roop mein record kiya; real-money live trading abhi approved NAHI.
- High lot notional + low unit premium high leverage/kam premium outlay de sakta hai, par guaranteed profit/kam risk NAHI. Opposite move poora premium + costs lost kar sakta hai.
- Har test mein integer lot cost, applicable margin, costs, max loss/tail reserve, liquidity, genuine data aur multi-instrument consistency required; missing data fail closed.
- Bot status **NOT_READY_NOT_APPROVED**.
- Delivered through PR #1 commit `0907cff43512af53887b4a018f6f4b680d077843` and PR #17 commit `0cbd6f3c8f4e20068ebfe5e6ab6bd0a5b94e6dbf`; all 5 remote files matched byte-for-byte.

## 2026-12-24 — Deep-OTM leveraged option buying research screen

- Searched GitHub/web sources for deep-OTM and low-premium option buying; inspected rules, original logs, PR evidence and high-WR claims.
- Recomputed four NIFTY original trade logs and ran p123 unchanged source offline against its cache twice with identical output hashes; inspected Bhairava as a claim/audit only. This was not an independent full-period NSE option-chain backtest, and no live trade was executed.
- **No verified high-WR deep-OTM buying candidate was found.** #6 expiry-lottery: 108 trades / 16.6667% WR / −₹30,974.29. #7 writer-flow: 1,320 trades / 38.6364% WR / +₹8,376.53 but max DD ₹218,965.23 and deep-OTM classification unproven. #8 p123: 155 executed / 324 skipped (67.6409%) / 37.4194% WR / −$14,435.00. #9 Bhairava's 100% claim is selected-session audit evidence, not independent proof. #10/#11 are not deep OTM and are negative.
- p123 drawdown methodologies remain separate: source-reported −$14,550.60 / −14.55%; independent stable exit-date ordering −$14,502.60 / −14.50%; position-order −$15,506.00.
- Bhairava CSV-recomputed audit fields are not independent proof: 1-lot ₹33,643.56, 20k ₹196,058.72, 24-lot ₹823,535.50; actual exit-based diagnostic ₹32,629.07 net / ₹115.00 worst, with 15/37 field mismatches and 15 non-traded rows separately listed.
- Added the deep-OTM evidence gate to `AGENTS.md`: raw exit-based logs, all sessions including non-traded days, skip rate, PF/net/max DD/worst trade/loss frequency, costs and OOS where available; selected-session/peak-price claims and WR alone are not proof; no universal 200-loss tolerance.
- Registered candidates #6–#11 and screened/rejected sources in `STRATEGY_REGISTER.md`; all remain research-only with multi-instrument gate **NOT MET**. Bot remains `NOT_READY_NOT_APPROVED`.
- Evidence: `backtest/deep_otm/`; staged JSON: `harness/data/deep_otm_research.json`; memory: `memory/2026-12-24/deep-otm-research.md`.
- Verification: `python3 backtest/deep_otm/recompute_metrics.py` → **VERIFIED: deep-OTM research metrics, year-wise results, and source hashes match**.
- Substantive delivery: PR #1 commit `d5f379847c784dd44725527b0051cb93364f73d4`; PR #17 commit `391e047506d64092db29b8e84cb7009f8b9beeeb`; all 42 files verified byte-for-byte on both branches. This metadata update records the exact resume-point.

## Resume point

Authoritative exact next step: `STATE.json` → `next_action`. Detailed session logs: `memory/2026-12-24/`.
