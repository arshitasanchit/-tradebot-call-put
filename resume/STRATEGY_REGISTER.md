# STRATEGY REGISTER — TESTS, COVERAGE AUR RESULTS

**Last updated:** 2026-12-24  
**Purpose:** ek durable, ek jagah register jahan har strategy ke liye kya test hua, kaun sa data use hua, kya result aaya, kya limitation hai aur agla step kya hai — sab record rahe.

## Ongoing update rule

- Naya strategy, backtest, variant, holdout ya data-validation hone par is file ko update karo.
- Sirf best result overwrite NAHI karna; original, independent, raw/filled, aligned/raw aur holdout variants ko alag-alag retain karo.
- Har update ke saath relevant `memory/`, `STATE.json`, `CHECKPOINT.md` aur evidence folder bhi update karo.
- Har result ke saath period, data coverage, test type aur limitation likhna mandatory hai. Missing data ko invent NAHI karna.

## Quick register

| ID | Strategy | Test type | Coverage / status | Headline result | Capital note |
|---|---|---|---|---|---|
| 1 | options-lab expiry-put | Independent reimplementation + holdout | Index 2017–2026; rupee 2020–2026; some sessions missing | 92.54% rupee WR; +₹83,709.49; max DD ₹17,298.38 | Source approx. margin ₹1,07,264/lot plus tail buffer; ₹20,000 insufficient |
| 2 | expiry-morning-range-condor | Independent rerun + raw/filled OI sensitivity | Original full log; independent coverage has missing sessions | Filled: 81.25% WR; +₹28,431.88; max DD ₹7,578.92 | Approx. hedged margin ₹65,000/lot, not an actual margin calculation |
| 3 | weekly-atr-band-strangle | Bounded independent rerun + original-log comparison | 2021-10-01 through 2024-10-31 only | 82.39% WR; +₹42,358.38; max DD ₹4,107.50 | Approx. full option-selling margin ₹1,40,000/lot |
| 4 | Nifty-Algo-Engine TPMR | Unchanged source-code exact rerun | 888,302 public bars through explicit 2026-11-06 cutoff | 72.55% WR; +₹393,882.32/lot; max DD ₹125,560.32 | Risk reference 2× max DD = ₹251,120.65/lot plus actual margin/buffer |
| 5 | PSAR always-in-futures | Unchanged source with local adapter; aligned + raw variants | Bounded 2021-10-01 through 2024-10-31; partial sessions | Primary: 39.28% WR; +₹246,233.09; max DD ₹304,357.55 | Estimated margin ₹1.19–2.05 lakh/lot; ₹20,000 insufficient |
| 6 | expiry-lottery-option-buy | Original trade-log recomputation | NIFTY log 2021-10-14 through 2026-09-22 | 16.6667% WR; −₹30,974.29; max DD ₹30,974.29 | Observed margin ₹136–₹1,300; not a live capital quote |
| 7 | writer-flow-otm-buy | Original trade-log recomputation | NIFTY log 2021-10-01 through 2026-09-30 | 38.6364% WR; +₹8,376.53; max DD ₹218,965.23 | Observed margin ₹299–₹47,678; deep OTM not proven |
| 8 | p123 OTM puts | Unchanged-source offline cached rerun | US stocks 2020-11-23 through 2025-11-17; 155 executed / 324 skipped | 37.4194% WR; −$14,435.00; PF 0.5209 | Source $100,000 paper capital; not NSE margin or live proof |
| 9 | bhairava-1dte-monday-555 | Claim/audit inspection only | Selected 2026 Monday sessions plus 15 non-traded rows | 100% WR claim rejected as proof; exit diagnostic +₹32,629.07 | ₹20,000 ROI claim unverified; no live capital approval |
| 10 | filtered-opening-range-option-buy | Original trade-log recomputation | NIFTY log 2021-10-01 through 2026-09-30 | 41.5829% WR; −₹205,661.73; max DD ₹241,349.36 | Not deep OTM (delta 0.45–0.72); negative result |
| 11 | swing-high-break-call | Original trade-log recomputation | NIFTY log 2021-10-05 through 2026-09-29 | 40.6417% WR; −₹6,003.07; max DD ₹42,751.75 | Not deep OTM (delta 0.5); negative result |

Detailed evidence links are below. These are historical research results, not live-trading proof or guaranteed returns.

---

## 1. options-lab — expiry-put

- **Source:** [options-lab repository](https://github.com/mevishalsonawane-ai/options-lab), especially [README](https://github.com/mevishalsonawane-ai/options-lab/blob/main/README.md) and [risk sizing](https://github.com/mevishalsonawane-ai/options-lab/blob/main/options_lab/strategy/sizing.py).
- **Test performed:** independent standard-library reimplementation of the 0.75% OTM expiry-day short-put rules, with parity-forward, nearest-strike selection, settlement window, dated lot handling and quoted costs. Last-30 rupee holdout also evaluated.
- **Coverage:** index 2017–2026; rupee 2020–2026. Zenodo is monthly/no-OI for early years; 2024 Nov–Dec is missing; 2026 has unavailable expiry days and skipped rows.
- **Index result:** **369 trades, 343 wins / 26 losses, 92.95% WR, +1,607.87 points, max DD 306.18 points**.
- **Rupee result:** **335 trades, 310 wins / 25 losses, 92.54% WR, +₹83,709.49, max DD ₹17,298.38, worst −₹11,800.90**.
- **Last-30 rupee holdout:** **86.67% WR, +₹5,366.92**; train WR was 93.11%. Result is regime-dependent; 2022 was net negative.
- **Capital:** source sizing cites approximately **₹1,07,264 exchange margin/lot**, plus enough free cash for tail loss. ₹20,000 cannot fund the standard one-lot position.
- **Register status:** shortlisted for further OOS/paper validation; not live-trading proof.
- **Evidence:** `backtest/options_lab/` and `backtest/options_lab/RESULTS.md`.

## 2. expiry-morning-range-condor

- **Source:** [all-common-nifty-strategy-backtests](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/main/strategies/expiry-morning-range-condor).
- **Test performed:** independent rerun with HF OI forward-filled variant, raw-OI sensitivity, and comparison against the original trade log.
- **Coverage:** original log covers 2021-10-01 through 2026-09-30. Independent review examined 261 candidate sessions: 157 Kaggle, 92 HF, 12 missing/incomplete. Common-date comparison uses 95 dates.
- **Original result:** **107 trades, 81.31% WR, +₹30,725.91, max DD ₹7,570.49**.
- **Independent filled result:** **96 trades, 78 wins / 18 losses, 81.25% WR, +₹28,431.88, max DD ₹7,578.92**.
- **Raw-OI sensitivity:** **69 trades, 79.71% WR, +₹16,872.41**.
- **Common 95 dates:** both **82.11% WR**; independent **+₹29,124.14** versus original **+₹28,911.38**, difference **+₹212.76**.
- **Capital:** source lists approximate hedged margin **₹65,000/lot**, but explicitly not a margin calculation. Actual broker margin and loss buffer remain required.
- **Register status:** promising but validation is limited by missing sessions and OI cleaning assumptions.
- **Evidence:** `backtest/expiry_condor/` and `backtest/expiry_condor/RESULTS.md`.

## 3. weekly-atr-band-strangle

- **Source:** [weekly-atr-band-strangle](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/main/strategies/weekly-atr-band-strangle).
- **Test performed:** bounded independent rerun with futures ATR, parity-forward ATM selection, delta floor, VIX filter, stops, expiry walk and source costs; original log recomputed for comparison.
- **Coverage:** **2021-10-01 through 2024-10-31**. Full period through 2026-09-30 was not rerun because genuine F1 futures after 2024-10-31 are missing. One fail-closed skip: `2022-02-25`, previous VIX 31.98 > 30.
- **Independent result:** **159 trades, 131 wins / 28 losses, 82.39% WR, +₹42,358.38, max DD ₹4,107.50, worst −₹3,716.25**.
- **Original full log:** **241 trades, 80.91% WR, +₹39,348.16, max DD ₹29,102.44**.
- **Common 156 dates:** both **82.69% WR**; independent **+₹41,839.77** versus original **+₹36,893.69**; **120/156** common-date net P&Ls match exactly.
- **Capital:** source approximate full option-selling margin **₹1,40,000/lot** at NIFTY around 25,000; actual margin plus buffer required.
- **Register status:** bounded result only; full-period rerun remains data-blocked.
- **Evidence:** `backtest/weekly_strangle/` and `backtest/weekly_strangle/RESULTS.md`.

## 4. Nifty-Algo-Engine — TPMR

- **Source:** [Nifty-Algo-Engine](https://github.com/vnkthere2u/Nifty-Algo-Engine).
- **Test performed:** unchanged source-code rerun on public NIFTY 1-minute data; compact trade log and summary were compared byte-for-byte with the original.
- **Coverage:** **888,302 unique regular-session bars**, 2017-04-03 through the explicit **2026-11-06** research cutoff; 20 CSVs totaling 57,740,838 bytes.
- **Result:** **153 trades, 111 wins / 42 losses, 72.549% WR, +6,059.72802 points, +₹393,882.32 per 65-unit lot, PF 1.5692, max DD ₹125,560.32, worst −₹72,803.92**.
- **Out-of-sample 2023+:** **61 trades, 75.41% WR, PF 1.6241, +₹219,271.96**. In-sample 2017–2022: 92 trades, 70.65% WR, PF 1.5127.
- **Validation:** compact 153-trade log and `backtest_summary.json` reproduced exactly; hashes and year-wise analysis are in the TPMR bundle.
- **Capital:** source risk guidance is at least **2× max DD = ₹251,120.65/lot**, plus actual exchange/broker margin and buffer. `capital_per_trade=100000` is paper notional only.
- **Register status:** exact reproduction complete; futures basis, rollover and actual margin are not modelled, so not live proof.
- **Evidence:** `backtest/tpmr/` and `backtest/tpmr/RESULTS.md`.

## 5. PSAR always-in-futures

- **Source:** [psar-always-in-futures](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/main/strategies/psar-always-in-futures).
- **Test performed:** unchanged PSAR source called through a local F1/spot data adapter, with an inferred legacy timestamp alignment and a raw no-shift sensitivity. Original full and bounded logs recomputed.
- **Coverage:** bounded **2021-10-01 through 2024-10-31**. Genuine F1 after 2024-10-31 is missing. Nine F1 and fourteen spot sessions are partial/non-standard; 15 primary trades touch partial F1 sessions. Thirty-seven roll dates were checked against public NSE bhavcopy manifests.
- **Original full log:** **1,338 trades, 39.0882% WR, +₹696,044.96, max DD ₹301,325.44**.
- **Original bounded subset:** **835 trades, 39.4012% WR, +₹252,316.05, max DD ₹301,325.44**.
- **Primary aligned available-bar result:** **835 trades, 328 wins / 507 losses, 39.2814% WR, +₹246,233.09, max DD ₹304,357.55**.
- **Raw no-shift sensitivity:** **833 trades, 39.1357% WR, +₹172,763.89, max DD ₹331,177.20**.
- **Validation:** **720/835 exact trade-key matches** and **758/835 timestamp/side matches**; not byte-identical reproduction. Timestamp convention materially changes results.
- **Capital:** observed margin estimates **₹118,942–₹205,209/lot**; source approximate ₹195,000/lot. Risk reference 2× primary max DD = **₹608,715.10/lot**, plus actual margin/buffer.
- **Register status:** bounded available-bar/coverage-qualified result only; full-period and strict fail-closed rerun remain blocked.
- **Evidence:** `backtest/psar/` and `backtest/psar/RESULTS.md`.

## 6–11. Deep OTM leveraged option buying — research screen (2026-12-24)

**Screen result:** no verified high-WR deep-OTM buying candidate was found. This was source inspection, original trade-log recomputation, one unchanged-source offline cached rerun, and a claim audit—not an independent full-period NSE option-chain backtest. No live trade was executed.

### #6 expiry-lottery-option-buy

- **Source:** [sachin80d/all-common-nifty-strategy-backtests @ f604428](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/expiry-lottery-option-buy).
- **Rules/classification:** direct cheap OTM / expiry-day lottery buying; NIFTY weekly expiry afternoon entries with premium ≤ ₹10, 5× target or expiry.
- **Test/coverage:** original trade-log recomputation, 2021-10-14 through 2026-09-22.
- **Result:** **108 trades, 18 wins / 90 losses, 16.6667% WR, −₹30,974.29 net, PF 0.5798, max DD ₹30,974.29, worst −₹1,342.12**.
- **Capital:** observed log margin ₹136–₹1,300; not a current exchange/broker margin quote. Integer-lot capital + costs + loss buffer is still required.
- **Status:** rejected for negative expectancy; not shortlisted.
- **Evidence:** `backtest/deep_otm/source/expiry_lottery.csv`, exact rules/backtest, and `backtest/deep_otm/RESULTS.md`.

### #7 writer-flow-otm-buy

- **Source:** [writer-flow-otm-buy @ f604428](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/writer-flow-otm-buy).
- **Rules/classification:** OTM buying based on writer flow; inspected evidence is near-the-money flow, so deep OTM is not proven.
- **Test/coverage:** original trade-log recomputation, 2021-10-01 through 2026-09-30.
- **Result:** **1,320 trades, 510 wins / 810 losses, 38.6364% WR, +₹8,376.53 net, PF 1.0031, max DD ₹218,965.23, worst −₹17,381.04**.
- **Capital:** observed log margin ₹299–₹47,678; actual margin and loss buffer must be calculated per contract.
- **Status:** research-only/high drawdown; not a deep-OTM pass.
- **Evidence:** `backtest/deep_otm/source/writer_flow_otm.csv` and exact source files.

### #8 p123_options_backtesting

- **Source:** [craigmediaservices/p123_options_backtesting @ 79a687c](https://github.com/craigmediaservices/p123_options_backtesting/tree/79a687c885aca61b7311fb84cd46f661c22db096).
- **Rules/classification:** speculative OTM put buying on US stocks, 90–150 DTE and strikes 15–25% below price; asymmetric payoff with many small losses and few large wins.
- **Test/coverage:** unchanged source offline cached rerun; two runs had identical output hashes. Executed range 2020-11-23 through 2025-11-17.
- **Result:** **479 input positions, 155 executed, 324 skipped (67.6409%); 58 wins / 97 losses, 37.4194% WR, −$14,435.00 net, PF 0.5209**.
- **Drawdown methods:** source-reported **−$14,550.60 / −14.55%**; independent stable exit-date ordering **−$14,502.60 / −14.50%**; position-order **−$15,506.00**. These are kept separate because same-date ordering differs.
- **Capital:** source $100,000 is paper capital, not NSE margin or live-trading approval.
- **Status:** rejected for negative result and high skip rate; US-stock evidence is not an NSE/multi-instrument pass.
- **Evidence:** `backtest/deep_otm/source/p123_*`, cache hashes, and `backtest/deep_otm/RESULTS.md`.

### #9 bhairava-1dte-monday-555

- **Source:** [ca-manmohan/bhairava-1dte-monday-555 @ 4cb1612](https://github.com/ca-manmohan/bhairava-1dte-monday-555/tree/4cb16121fcf9bd97007f493777b5392062a8d2fb).
- **Claim:** README claims **100% WR (37/37), 0.00% max drawdown, +980.3% ROI on INR 20,000**.
- **Audit:** 37 selected Monday rows plus 15 separately listed non-traded rows; `pts_captured` differs from `exit_px - start_px` by more than 0.02 in **15/37 rows**.
- **CSV-recomputed audit fields (not independent proof):** 1-lot net ₹33,643.56; 20k net ₹196,058.72; 24-lot net ₹823,535.50; all 37 wins / 0 losses.
- **Actual exit-based diagnostic:** using `(exit_px - start_px) * 75 - 65`, **37 wins / 0 losses, net ₹32,629.07, worst ₹115.00**. This is diagnostic only.
- **Status:** unverified and rejected as proof; selected sessions and inconsistent fields require full raw data, causal replay, all sessions including non-traded days, and independent verification.
- **Evidence:** `backtest/deep_otm/source/bhairava_*` and `backtest/deep_otm/RESULTS.md`.

### #10 filtered-opening-range-option-buy

- **Source:** [filtered-opening-range-option-buy @ f604428](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/filtered-opening-range-option-buy).
- **Classification:** not deep OTM; source delta range 0.45–0.72.
- **Test/coverage:** original trade-log recomputation, 2021-10-01 through 2026-09-30.
- **Result:** **796 trades, 331 wins / 465 losses, 41.5829% WR, −₹205,661.73 net, PF 0.7919, max DD ₹241,349.36, worst −₹5,639.32**.
- **Status:** rejected for not being deep OTM and negative expectancy.
- **Evidence:** `backtest/deep_otm/source/filtered_orb.csv` and exact source files.

### #11 swing-high-break-call

- **Source:** [swing-high-break-call @ f604428](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/swing-high-break-call).
- **Classification:** not deep OTM; source delta 0.5.
- **Test/coverage:** original trade-log recomputation, 2021-10-05 through 2026-09-29.
- **Result:** **374 trades, 152 wins / 222 losses, 40.6417% WR, −₹6,003.07 net, PF 0.9819, max DD ₹42,751.75, worst −₹5,060.41**.
- **Status:** rejected for not being deep OTM and negative expectancy.
- **Evidence:** `backtest/deep_otm/source/swing_break_call.csv` and exact source files.

### Screened/rejected sources without verified deep-OTM buying evidence

| Source | Status | Reason |
|---|---|---|
| [ramanauday1561/commodities-trading PR #72](https://github.com/ramanauday1561/commodities-trading/pull/72) | negative evidence, not independent | PR reports 11-year 1 OTM skip-expiry-day result −0.48 points (−₹31); live 2-year result is not independent. |
| [pappala8/zero-hero](https://github.com/pappala8/zero-hero) | specification only | Inspected tree has no implementation or results. |
| [kinseyecommerce-alt/victor- PR #64](https://github.com/kinseyecommerce-alt/victor-/pull/64) | rule only | OTM buying grammar was added, but no verified deep-OTM performance result was inspected. |
| [lambdaclass/options_portfolio_backtester](https://github.com/lambdaclass/options_portfolio_backtester) | framework, not standalone NSE strategy | `deep_otm_put` is a SPY tail-hedge preset requiring external data. |
| [socials-zanskar/nubra-zero-hero-strategy-template](https://github.com/socials-zanskar/nubra-zero-hero-strategy-template) | template/no trades | Default signal returns no trades; no backtest evidence. |
| [mrigtrade/nifty_otm_option_screener](https://github.com/mrigtrade/nifty_otm_option_screener) | screener, not buying proof | Contains unverified option-selling regime claims. |
| [Aditya0049/NIFTY-OPTIONS-TRADING-AI](https://github.com/Aditya0049/NIFTY-OPTIONS-TRADING-AI) | option selling | ATM option selling, not deep-OTM buying. |
| [tanmayy20/bull-gan-backtest](https://github.com/tanmayy20/bull-gan-backtest) | multi-leg US structure | Not pure deep-OTM buying. |
| [Cao-YMGG/Zero-or-Hero](https://github.com/Cao-YMGG/Zero-or-Hero) | not verified here | SPY paper-trading repository, not verified NSE deep-OTM evidence. |
| [M0-AR/price-action-zero-to-hero-live-benchmark-2026](https://github.com/M0-AR/price-action-zero-to-hero-live-benchmark-2026) | equities, not options | Price-action equity benchmark. |

---

## Capital register — ₹20,000 question

Under the standard one-lot/backtest assumptions, **none of the original five strategies can be started live with only ₹20,000**. Deep-OTM candidates #6–#11 are also research-only and have no live-capital approval; their observed log margin fields are not current exchange/broker quotes. Paper trading or a separately researched smaller instrument/position would be a different execution test, not the original one-lot backtest. Actual exchange/broker margin and a loss buffer must be checked before any live capital decision.

## Research queue

1. **#1 options-lab:** further out-of-sample and paper validation; regime risk remains.
2. **#4 TPMR:** exact-reproduction backup; validate actual execution margin, basis and rollover before any live use.
3. **#2/#3:** complete missing data and repeat validation before upgrading status.
4. **#5 PSAR:** do not prioritize for live use until full F1 coverage, complete sessions and timestamp reconciliation are available.
5. **#6–#11 deep-OTM screen:** no candidate passed. Next research requires genuine full-period NSE deep-OTM option chains, causal replay, all sessions including non-traded days, skip rates, costs, OOS validation, and minimum two (preferably four) instrument tests. Do not promote a high-WR claim without raw trade logs and exit-based P&L.

## Multi-instrument and small-capital gate — before any bot

**Bot status: NOT READY / NOT APPROVED.** The following gate must pass before strategy finalization or bot development:

1. **Minimum two instruments, preferably four:** test the same finalized rules on at least two genuinely different instruments, ideally four. Record separate results and cross-instrument consistency/combined robustness. Results must be same/consistent in direction and broad WR/net/DD behaviour; exact identical rupee P&L is not required, but differences must be explained. More instruments provide better robustness; never hide a failing instrument. An index-only result cannot be generalized to stock options.
2. **Independent stock-options eligibility:** use genuine contract data for expiry, strike, lot multiplier, unit price/premium, margin, liquidity and costs. Missing contract fields fail closed.
3. **Actual capital calculation and integer lots:** `quantity = integer lots × lot multiplier`; required capital = `quantity × unit price/premium + applicable margin + brokerage/taxes + loss buffer`. ₹1,000, ₹2,000, ₹5,000 and ₹20,000 scenarios are valid for real trading only when the exchange/broker permits the integer quantity and margin. Fractional lots (for example 0.1 or 0.5 lot) are never assumed; if one whole lot plus margin and costs exceeds the capital, the scenario is paper-trading-only. Worked example: 1 lot = 100 units and premium = ₹10/unit means one whole lot costs ₹1,000 before charges; ₹1,000–₹5,000 cannot buy 0.1/0.5 lot, and a ₹10,000 one-lot contract cannot be bought with ₹1,000–₹5,000. A ₹1 favourable/adverse unit move changes P&L by `integer lots × lot multiplier × ₹1` before costs. Higher lot value can increase both profit and loss and does not guarantee a higher percentage return.
4. **Risk before leverage:** do not select an instrument solely for high lot value, low unit price or maximum leverage. Evaluate risk-adjusted capital efficiency, liquidity, maximum loss, tail reserve and data quality. Unbounded-loss positions require an explicit tail reserve.
5. **Bot gate:** finalized rules + minimum two instrument tests (preferably four) with same/consistent results + out-of-sample/holdout + costs + capital/risk validation + complete data coverage + independent verification. No bot development, deployment or live-ready claim before this gate.

### High-notional / low-premium leverage concept — research hypothesis

User requested that this concept be tested first. It is recorded as a **research/backtest hypothesis only**, not a live-trading approval:

- A candidate screen may include contracts with high underlying lot notional value and low unit premium because this can create high leverage and a low premium outlay.
- This does **not** guarantee profit or low risk. P&L for a unit premium move is `integer lots × lot multiplier × premium change`; the opposite move can lose the entire premium plus costs.
- Worked example: 1 lot = 100 units and premium = ₹0.10/unit means one whole lot costs ₹10 before charges. A move to ₹0.20 can make ₹10/lot; a move to ₹0 can lose ₹10/lot.
- Underlying lot value and option premium do not move at the same rate; strike, expiry, IV, delta/gamma and liquidity also matter.
- Every test must still pass integer-lot capital, applicable margin, costs, maximum-loss/tail-reserve, liquidity, genuine-data and multi-instrument consistency gates. Missing required data fails closed.
- Real-money trading remains **NOT_READY_NOT_APPROVED** until all bot-ready gates pass.

### Current gate status

| Candidate | Current evidence | Multi-instrument gate |
|---|---|---|
| #1 options-lab | NIFTY expiry options research | **NOT MET — 2–4 instrument consistency tests pending** |
| #2 condor | NIFTY expiry options research | **NOT MET — 2–4 instrument consistency tests pending** |
| #3 strangle | NIFTY weekly options research | **NOT MET — 2–4 instrument consistency tests pending** |
| #4 TPMR | NIFTY index signals / futures or deep-ITM execution research | **NOT MET — 2–4 instrument consistency tests pending** |
| #5 PSAR | NIFTY futures research | **NOT MET — 2–4 instrument consistency tests pending** |
| #6 expiry-lottery | NIFTY original-log recomputation; negative expectancy | **NOT MET — rejected; no multi-instrument test** |
| #7 writer-flow OTM | NIFTY original-log recomputation; high DD / classification uncertain | **NOT MET — research only** |
| #8 p123 OTM puts | US-stock offline cached rerun; negative / high skip rate | **NOT MET — not NSE or multi-instrument evidence** |
| #9 Bhairava | selected-session claim audit | **NOT MET — unverified claim rejected as proof** |
| #10 filtered ORB | NIFTY original-log recomputation; not deep OTM / negative | **NOT MET — rejected** |
| #11 swing break call | NIFTY original-log recomputation; not deep OTM / negative | **NOT MET — rejected** |

## New-test registration template

```text
Date:
Strategy / variant:
Test type (independent / unchanged-source / trade-log recomputation):
Data source and exact coverage:
Instruments tested (minimum 2, preferably 4; list underlying, expiry, strike, lot multiplier, unit price for each):
Result per instrument and cross-instrument consistency (trades, wins/losses, WR, net, max DD, worst trade; explain differences):
Actual quantity × price/premium + margin + costs + loss buffer:
Small-capital scenario and whether exchange/broker quantity is permitted:
Limitations and skipped sessions:
Evidence path / verification command:
Multi-instrument gate passed? Bot-ready gate passed?
Next action:
```
