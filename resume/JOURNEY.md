# JOURNEY.md — BASELINE NUMBERS + JOURNEY

Central strategy/test register: `STRATEGY_REGISTER.md`.

## Historical Bot-1 reference (purani repo se)

- **22t +5,731.07 / 77.3% / −17.19**
- **10y reference +9,093.68**
- **Bakes: 38**

Ye numbers historical bot-1 reference hain, expiry-put backtest baseline NAHI. Purani detailed history: `arshitasanchit/-tradebot-call-put` ke `JOURNEY.md` / `CHECKPOINT.md`.

## Current expiry-put baseline (2020–2024, zero costs)

- **249 trades, 228 wins / 21 losses, 91.57% WR**
- **Net +₹47,286.25**
- **Max drawdown ₹13,390 (chronological)**
- **Worst trade −₹11,402.50**

Position sizing reference:

- 0.50× → net **+₹23,643.13**, max DD **₹6,695**
- 0.25× → net **+₹11,821.56**, max DD **₹3,347.50**

Full tables: `backtest/RESULTS.md`. Session evidence: `memory/2026-12-24/expiry-put-resume-bundle.md`.

## Options-lab exact backtest (2026-12-24)

- **2020–2026 rupee: 335 trades, 92.54% WR, net +₹83,709.49, max DD ₹17,298.38**.
- **2017–2026 index points: 369 trades, 92.95% WR, net +1,607.87 points**.
- Last-30 rupee holdout: **86.67% WR, net +₹5,366.92**; 2022 net negative aur 2026 holdout degraded = regime-dependent.
- Detailed results: `backtest/options_lab/RESULTS.md`.

## Candidate #2 expiry-morning-range-condor (2026-12-24)

- Original log: **107 trades, 81.31% WR, net +₹30,725.91, max DD ₹7,570.49**.
- Independent HF-OI-forward-filled covered result: **96 trades, 81.25% WR, net +₹28,431.88, max DD ₹7,578.92**.
- Common 95 dates: **82.11% WR** on both sides; independent **+₹29,124.14** versus original **+₹28,911.38**.
- Raw-OI sensitivity: **69 trades, 79.71% WR, +₹16,872.41**. Missing/incomplete sessions and HF OI cleaning prevent a claim of exact full-period reproduction or live edge.
- Detailed results and data gaps: `backtest/expiry_condor/RESULTS.md` and `backtest/expiry_condor/results/data_coverage.json`.

## Candidate #3 weekly-atr-band-strangle (2026-12-24)

- Independent bounded rerun (2021-10-01 through 2024-10-31): **159 trades, 82.39% WR, net +₹42,358.38, max DD ₹4,107.50**.
- Year-wise net: 2021 +₹2,793.00; 2022 +₹18,075.70; 2023 +₹8,251.78; 2024 through October +₹13,237.90.
- Original full log: **241 trades, 80.91% WR, +₹39,348.16, max DD ₹29,102.44**. Common 156 dates: both 82.69% WR; independent +₹41,839.77 versus original +₹36,893.69.
- Full period through 2026-09-30 is not claimed because genuine F1 futures after 2024-10-31 are missing. Independent daily VIX and HF chain differences are disclosed; no live edge is claimed.
- Detailed results: `backtest/weekly_strangle/RESULTS.md`; staged evidence: `harness/data/weekly_strangle_comparison.json`.

## Candidate #4 Nifty-Algo-Engine TPMR (2026-12-24)

- Exact source-code rerun on **888,302 verified public NIFTY bars** through the 2026-11-06 research cutoff: **153 trades, 111/42, 72.5% WR, +6,059.7 points, PF 1.57**.
- Compact rerun trade log and summary JSON are byte-identical to the original; in-sample 2017–2022 70.7% WR / PF 1.51, out-of-sample 2023+ 75.4% / PF 1.62.
- At 65 units: **+₹393,882.32 per lot**, max DD **₹125,560.32**, worst trade **−₹72,803.92**. Source risk guidance: at least ~**₹2.51 lakh per lot** plus actual margin/buffer.
- Year-wise rupee table and cutoff validation: `backtest/tpmr/RESULTS.md`; staged evidence: `harness/data/tpmr_comparison.json`.
- Futures basis/rollover and actual exchange/broker margin are not modelled; exact reproduction is not live-trading proof.

## Candidate #5 PSAR always-in futures (2026-12-24)

- Bounded available-bar source-code rerun (2021-10-01 through 2024-10-31): **835 trades, 328 wins / 507 losses, 39.2814% WR, net +₹246,233.09, max DD ₹304,357.55**.
- Original bounded subset: **835 trades, 39.4012% WR, +₹252,316.05, max DD ₹301,325.44**. Primary difference: **−₹6,082.96**; 720/835 exact trade-key matches and 758/835 timestamp/side matches.
- Year-wise primary net: 2021 +₹128,854.29; 2022 −₹130,013.04; 2023 +₹156,585.61; 2024 through October +₹90,806.23.
- Raw no-shift sensitivity: **833 trades, 39.1357% WR, +₹172,763.89, max DD ₹331,177.20**. Timestamp convention materially affects the result.
- Nine F1 and fourteen spot sessions are partial/non-standard; 15 primary trades touch partial F1 sessions. Full period through 2026-09-30 remains blocked on genuine F1 data after 2024-10-31; no live edge is claimed.
- Instrument/capital: one fixed 65-unit NIFTY near-month futures lot. Observed margin estimates ₹118,942–₹205,209; 2× max DD risk reference **₹608,715.10 per lot** plus actual margin/buffer. ₹5,000–₹15,000 cannot trade one lot.
- Detailed results: `backtest/psar/RESULTS.md`; staged evidence: `harness/data/psar_comparison.json`; memory: `memory/2026-12-24/psar-backtest.md`.

## Deep-OTM leveraged option buying research screen (2026-12-24)

- Searched and inspected GitHub/web sources for deep-OTM and low-premium option buying; recomputed four NIFTY original trade logs and ran p123 unchanged source offline against its cache twice with identical output hashes.
- **No verified high-WR deep-OTM buying candidate was found.** #6 expiry-lottery: 108 trades, 16.6667% WR, −₹30,974.29. #7 writer-flow: 1,320 trades, 38.6364% WR, +₹8,376.53 but max DD ₹218,965.23 and deep-OTM classification unproven. #8 p123: 155 executed / 324 skipped, 37.4194% WR, −$14,435.00. #9 Bhairava's 100% claim is selected-session audit evidence, not independent proof. #10/#11 are not deep OTM and are negative.
- This was source inspection, original-log recomputation, an unchanged-source offline cached rerun, and a claim audit—not an independent full-period NSE option-chain backtest. No live trade was executed.
- Deep-OTM evidence gate added to `AGENTS.md`: raw exit-based logs, all sessions including non-traded days, skip rate, PF/net/max DD/worst trade/loss frequency, costs and OOS where available are required; WR alone and selected-session/peak-price claims are not proof.
- Full evidence: `backtest/deep_otm/`; staged JSON: `harness/data/deep_otm_research.json`; detailed memory log: `memory/2026-12-24/deep-otm-research.md`.
