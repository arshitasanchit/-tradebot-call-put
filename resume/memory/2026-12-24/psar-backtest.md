# Candidate #5 — PSAR always-in futures bounded rerun

Date: 2026-12-24  
Status: Complete for the bounded available-bar rerun; full-period genuine F1 data remains missing.

## Source and rules

Source: `sachin80d/all-common-nifty-strategy-backtests`, `strategies/psar-always-in-futures`.

- One NIFTY near-month futures lot, fixed qty 65, always long or short.
- Wilder Parabolic SAR on 30-minute bars; AF_START=0.02, AF_STEP=0.02, AF_MAX=0.2.
- Reverse on the first 1-minute bar touching/crossing SAR; gap fills use the minute open when through SAR.
- Monthly roll at 15:15 on the F1 roll day; reopen at the next session's first trade on the SAR-indicated side.
- Source costs: brokerage ₹20/order plus GST, slippage ₹115.92/fill scaled from ref_lot 67.7715, statutory taxes.
- Source approximate capital field: ₹195,000/lot at NIFTY ~25,000; `MARGIN_PCT=0.12` gives observed per-trade margin estimates, not a broker margin quote.

## Data and verification

- Restored genuine Kaggle F1 files: 1,203 CSVs, symbol `NIFTY-I`, through 2024-10-31. Raw package `part_000.tar` SHA256 `aae26047bbf9cd792a79612f3e5996064b3075228d0b26af727a6bee99276879`.
- Public NIFTY spot 1-minute files from `technovusin/nifty50-historical-data` reused for basis/roll validation; spot is never substituted for futures.
- Bounded research window: 2021-10-01 through 2024-10-31. No genuine full-period F1 source through 2026-09-30 was found; do not claim the original full five-year rerun.
- 37 monthly roll last-trading-day candidates were checked against public NSE bhavcopy files. The manifest contains URLs, bytes and SHA256 hashes. Holiday labels such as 2023-06-29 with last trading day 2023-06-27 are preserved.
- The original lake and Kaggle/spot vendor pair are not byte-identical. The primary variant applies an inferred +1-minute legacy timestamp alignment through 2022-11-30; a no-shift raw variant is also retained. This is an explicit assumption, not source metadata.
- Coverage: nine F1 sessions are partial/non-standard and 14 spot sessions are partial/non-standard. Two F1 days (2024-03-02 and 2024-05-18) contain only 106 regular bars ending 12:30. Fifteen primary trades touch partial F1 sessions and are coverage-qualified; no missing bars were fabricated.

## Original log baseline

Full original 2021-10-01..2026-09-30 log: 1,338 trades, 523 wins / 815 losses, 39.0882% WR, net +₹696,044.96, max DD ₹301,325.44, worst −₹37,504.17.

Original bounded subset through 2024-10-31: 835 trades, 329 wins / 506 losses, 39.4012% WR, net +₹252,316.05, max DD ₹301,325.44.

## Primary aligned available-bar rerun

- 835 trades, 328 wins / 507 losses, 39.2814% WR.
- Net +₹246,233.09; gross +₹667,834.88; slippage ₹185,670.60; brokerage ₹39,412.00; taxes ₹196,519.19.
- Max DD ₹304,357.55; worst −₹37,504.17; best +₹58,679.28; profit factor 1.0843.
- Exit mix: 798 SAR reverse, 37 monthly roll.
- Year-wise net: 2021 +₹128,854.29; 2022 −₹130,013.04; 2023 +₹156,585.61; 2024 through October +₹90,806.23.
- Primary minus original bounded net: −₹6,082.96; WR difference −0.1198 percentage points; max DD ₹3,032.11 worse.
- 720/835 trades match the original exactly on entry/exit/side/prices/reason; 758/835 match on timestamp/side. This is close validation, not byte-identical reproduction.

Raw no-shift sensitivity: 833 trades, 326 wins / 507 losses, 39.1357% WR, net +₹172,763.89, max DD ₹331,177.20. The large difference means timestamp convention materially affects the result.

## Capital and instrument answer

- Instrument: NIFTY near-month index futures, one fixed 65-unit lot, always long/short with PSAR reversals.
- Observed primary margin estimates: ₹118,942–₹205,209 per trade; source approximate margin ₹195,000/lot.
- Margin-only minimum is therefore about ₹2.05 lakh at the observed high entry, plus actual exchange/broker margin and buffer.
- Risk-based capital using 2× primary max DD: about ₹6.09 lakh per lot, plus margin/buffer. This is a risk estimate, not a profit guarantee.
- ₹5,000–₹15,000 cannot trade one NIFTY futures lot. No fractional-lot or live-trading claim is made.

## Resume point

Source, adapter, manifests, trades, year-wise analysis and verification are packaged under `backtest/psar/`; compact evidence is staged in `harness/data/psar_comparison.json`; delivery is through existing PR #1 and PR #17. A full-period rerun remains blocked on genuine F1 futures after 2024-10-31 and the original lake/timestamp convention.

## Delivery verification

- PR #1: `arshitasanchit/Call-put-resume-` branch `vibe/rulebook-72a178`, code commit `6fc4df2417ffc5286abc1c3cb592dbbd9d9ee6eb` — https://github.com/arshitasanchit/Call-put-resume-/pull/1
- PR #17: `arshitasanchit/-tradebot-call-put` branch `vibe/resume-bundle-72a178`, code commit `3f4bcf6258f36dd092fb4be0169d48faec04d182` — https://github.com/arshitasanchit/-tradebot-call-put/pull/17
- All 28 delivered files were fetched from both remote branches and matched the local bytes exactly. Fresh primary/raw runs reproduced both CSVs byte-for-byte; coverage JSON and the stdlib aggregator also passed.
- PR #17 CI was `IN_PROGRESS` at the last check; no continuous CI monitoring was started.
