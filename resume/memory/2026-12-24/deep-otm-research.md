# Deep-OTM leveraged option buying research screen

**Date:** 2026-12-24  
**Status:** research screen complete; no verified high-WR deep-OTM buying candidate  
**Bot status:** `NOT_READY_NOT_APPROVED`

## Work performed

- Searched GitHub and web sources for deep-OTM/low-premium option-buying strategies and inspected strategy rules, original trade logs, PR evidence and high-WR claims.
- Recomputed four NIFTY original trade logs from `sachin80d/all-common-nifty-strategy-backtests` commit `f604428801c86eeb5807e729c1ed82e035f24f4a`.
- Ran `craigmediaservices/p123_options_backtesting` unchanged source offline against its included cache at commit `79a687c885aca61b7311fb84cd46f661c22db096`; two runs produced identical output hashes.
- Inspected `ca-manmohan/bhairava-1dte-monday-555` at commit `4cb16121fcf9bd97007f493777b5392062a8d2fb` as a claim/audit, not an independent backtest.
- This was source inspection, original-log recomputation, an unchanged-source offline cached rerun, and a claim audit. It was **not** an independent full-period NSE option-chain backtest. No live trade was executed.

## Candidate results

| ID | Candidate | Test type | Result | Decision |
|---|---|---|---|---|
| #6 | expiry-lottery-option-buy | Original NIFTY trade-log recomputation | 108 trades; 18/90; 16.6667% WR; −₹30,974.29; PF 0.5798; max DD ₹30,974.29; worst −₹1,342.12 | Rejected: negative expectancy |
| #7 | writer-flow-otm-buy | Original NIFTY trade-log recomputation | 1,320 trades; 510/810; 38.6364% WR; +₹8,376.53; PF 1.0031; max DD ₹218,965.23; worst −₹17,381.04 | Research only: high DD; deep OTM not proven |
| #8 | p123_options_backtesting | Unchanged-source offline cached rerun; US stocks | 479 input / 155 executed / 324 skipped (67.6409%); 58/97; 37.4194% WR; −$14,435.00; PF 0.5209 | Rejected: negative and high skip rate; not NSE evidence |
| #9 | bhairava-1dte-monday-555 | Claim/audit inspection only | README claims 100% WR (37/37), 0% DD and +980.3% ROI on ₹20,000; selected sessions and inconsistent fields | Unverified; rejected as proof |
| #10 | filtered-opening-range-option-buy | Original NIFTY trade-log recomputation | 796 trades; 331/465; 41.5829% WR; −₹205,661.73; PF 0.7919; max DD ₹241,349.36 | Rejected: not deep OTM (delta 0.45–0.72) and negative |
| #11 | swing-high-break-call | Original NIFTY trade-log recomputation | 374 trades; 152/222; 40.6417% WR; −₹6,003.07; PF 0.9819; max DD ₹42,751.75 | Rejected: not deep OTM (delta 0.5) and negative |

## Important audit details

- p123 source-reported max drawdown is **−$14,550.60 / −14.55%** on its $100,000 paper-capital base. Independent stable exit-date ordering gives **−$14,502.60 / −14.50%**, and position-order gives **−$15,506.00**. Same-date ordering/pandas quicksort explains the methodology difference; values are not forced to match.
- p123 skip reasons: no tradable strikes/liquidity filter 122; premium exceeds limit 135; no expirations available 60; no expirations in 90–150 DTE 7.
- Bhairava has 37 selected Monday audit rows and 15 separately listed non-traded rows. `pts_captured` differs from `exit_px - start_px` by more than 0.02 in 15/37 rows.
- Bhairava CSV-recomputed audit fields (not independent proof): 1-lot net ₹33,643.56; 20k net ₹196,058.72; 24-lot net ₹823,535.50. Actual exit-based diagnostic using `(exit_px - start_px) * 75 - 65`: 37 wins / 0 losses, net ₹32,629.07, worst ₹115.00. Selected sessions and inconsistent fields prevent validation of the claim.

## Screened sources without verified deep-OTM buying evidence

- `ramanauday1561/commodities-trading` PR #72: negative 11-year OTM result; live result not independent.
- `pappala8/zero-hero`: specification only; no implementation/results in inspected tree.
- `kinseyecommerce-alt/victor-` PR #64: rule grammar only; no verified performance result inspected.
- `lambdaclass/options_portfolio_backtester`: SPY tail-hedge framework, not standalone NSE strategy.
- `socials-zanskar/nubra-zero-hero-strategy-template`: template with no default trades/results.
- `mrigtrade/nifty_otm_option_screener`: screener with unverified selling claims.
- `Aditya0049/NIFTY-OPTIONS-TRADING-AI`: ATM option selling, not buying.
- `tanmayy20/bull-gan-backtest`: multi-leg US structure, not pure deep-OTM buying.
- `Cao-YMGG/Zero-or-Hero`: SPY paper-trading repository, not verified NSE evidence.
- `M0-AR/price-action-zero-to-hero-live-benchmark-2026`: equities, not options.

## Evidence and verification

- Bundle: `backtest/deep_otm/`.
- Recompute: `python3 backtest/deep_otm/recompute_metrics.py`.
- Expected output: `VERIFIED: deep-OTM research metrics, year-wise results, and source hashes match`.
- Machine-readable evidence: `backtest/deep_otm/results/recomputed_metrics.json`, `backtest/deep_otm/results/source_manifest.json`, and `harness/data/deep_otm_research.json`.
- Exact source URLs/commits and file hashes are in `backtest/deep_otm/results/source_manifest.json`.

## Capital and risk conclusions

- Observed NIFTY log margin fields are research estimates, not current exchange/broker quotes: #6 ₹136–₹1,300; #7 ₹299–₹47,678; #10 ₹4,092–₹32,227; #11 ₹2,382–₹19,588.
- Actual capital must use integer lots × lot multiplier, unit premium, applicable margin, brokerage/taxes and loss buffer. Fractional lots are not assumed. If one whole lot plus margin/costs exceeds capital, the scenario is paper-trading-only.
- p123 uses USD and a source $100,000 paper-capital base; it is not NSE margin or live-capital evidence.
- High lot notional + low premium is a leverage hypothesis, not a profit guarantee. Strike, expiry, IV, delta/gamma, liquidity, maximum loss and tail reserve must be evaluated.

## Deep-OTM gate and next action

A future candidate requires genuine traded option prices, strike/delta/distance, expiry, full session coverage including non-traded days, skip rate, actual exit-based P&L after costs, PF, net, max DD, worst trade, loss frequency and OOS evidence where available. Selected-session audits and peak-price claims are not proof. There is no universal “200 losses” tolerance; risk must be based on capital, maximum loss per trade and drawdown budget.

Next action: obtain authorized full-period NSE deep-OTM option chains and run causal, costed, fail-closed tests on at least two genuinely different instruments, preferably four, with consistent results and OOS/holdout validation. Until then all candidates #6–#11 remain research-only, multi-instrument gate **NOT MET**, and bot status remains `NOT_READY_NOT_APPROVED`.

## Delivery and resume

- Substantive commit: PR #1 `d5f379847c784dd44725527b0051cb93364f73d4`; PR #17 `391e047506d64092db29b8e84cb7009f8b9beeeb`.
- Both branches had all 42 substantive files verified byte-for-byte after commit.
- `STATE.json` now points to `deep-otm-leveraged-option-buying-research-screen`; next action is genuine multi-instrument deep-OTM option-chain validation, not bot deployment.
