# 2026-12-24 — Options-lab exact backtest 2017–2026

## Candidate and rules

Candidate #1: options-lab expiry-put 0.75% OTM. Independent standard-library reimplementation; external code copy nahi kiya.

- 11:00 IST snapshot; parity forward = median of 10 nearest strikes of K + CE - PE.
- Nearest listed strike to F × 0.9925; ties lower.
- Settlement = mean parity forward per minute in 15:00–15:30 IST.
- One naked short put held to cash settlement.
- Lot from OI chain first, dated NSE table fallback; no guessed lots.
- Quoted sell-to-settle costs; spread is modelled, not real broker quotes.

## Data coverage

- 2017–2019: Zenodo monthly expiry contracts only; index-point results because no OI lot field. Weekly 2019 sessions unavailable.
- 2020–2024: Kaggle full-chain 1-min; OI lot inferred. 2024 Nov–Dec missing.
- 2025–2026: HF parquet + Dhan rolling/alt/live union. **93 usable sessions selected, 86 trades, 7 skipped** for missing expiry-day rows; 10 calendar expiry days have no source.

## Aggregate results

- Index 2017–2026: **369 trades, 343/26, 92.95% WR, net +1,607.87 points, max DD 306.18, worst −221.48**.
- Rupee 2020–2026: **335 trades, 310/25, 92.54% WR, net +₹83,709.49, max DD ₹17,298.38, worst −₹11,800.90**.

## Holdout

Last 30 sessions (2026-01-27 to 2026-12-01):

- Index: train 93.51% WR / +1,504.63 points; holdout 86.67% WR / +103.23 points.
- Rupee: train 93.11% WR / +₹78,342.57; holdout 86.67% WR / +₹5,366.92; holdout max DD ₹15,779.18.

## Conclusion

Regime-dependent. 2022 net negative; 2025 100% WR but 2026 holdout degraded. No live-trading proof or guaranteed profit. Quoted costs, real broker margin, true bid-ask and force-close behaviour remain unmeasured.

## Files and next action

- Scripts/results: `backtest/options_lab/`; full table: `backtest/options_lab/RESULTS.md`.
- Next: user chooses candidate #2 expiry-morning-range-condor or #3 weekly-atr-band-strangle for the same genuine-data backtest.
