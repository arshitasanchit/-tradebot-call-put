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

---

## Capital register — ₹20,000 question

Under the standard one-lot/backtest assumptions, **none of the five strategies can be started live with only ₹20,000**. Paper trading or a separately researched smaller instrument/position would be a different execution test, not the original one-lot backtest. Actual exchange/broker margin and a loss buffer must be checked before any live capital decision.

## Research queue

1. **#1 options-lab:** further out-of-sample and paper validation; regime risk remains.
2. **#4 TPMR:** exact-reproduction backup; validate actual execution margin, basis and rollover before any live use.
3. **#2/#3:** complete missing data and repeat validation before upgrading status.
4. **#5 PSAR:** do not prioritize for live use until full F1 coverage, complete sessions and timestamp reconciliation are available.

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
