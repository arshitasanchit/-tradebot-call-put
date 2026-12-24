# Deep OTM Leveraged Option Buying — research screen

**Research date:** 2026-12-24  
**Status:** research_screen_complete_no_verified_high_wr_deep_otm_buying_candidate  
**Bot status:** `NOT_READY_NOT_APPROVED`

## Conclusion

Is screen mein **koi verified high-win-rate deep-OTM option-buying candidate nahi mila**. Direct cheap-OTM expiry buying negative expectancy deta hai, writer-flow OTM ka result low WR aur bahut bada drawdown hai, p123 US-stock OTM puts negative hain with a high skip rate, aur Bhairava ka 100% WR claim selected-session audit par based hai — independent full-period proof nahi.

Ye kaam **source inspection, original trade-log recomputation, ek unchanged-source offline cached rerun, aur claim audit** tha. Isko independent full-period NSE option-chain backtest mat samajhna. Koi live trade execute nahi hua; real-money trading aur bot deployment abhi approved nahi hain.

## Candidate register

| ID | Candidate | Classification / test type | Trades | Wins / losses | WR | Net P&L | PF | Max DD | Worst trade | Status |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| #6 | expiry-lottery-option-buy | direct cheap OTM / expiry-day lottery buying; original_trade_log_recomputation | 108 | 18 / 90 | 16.6667% | −₹30,974.29 | 0.5798 | ₹30,974.29 | −₹1,342.12 | rejected_negative_expectancy |
| #7 | writer-flow-otm-buy | OTM buying but near-the-money flow; deep OTM not proven; original_trade_log_recomputation | 1320 | 510 / 810 | 38.6364% | ₹8,376.53 | 1.0031 | ₹218,965.23 | −₹17,381.04 | research_only_high_drawdown |
| #8 | p123_options_backtesting | OTM put buying; US stocks; unchanged_source_offline_cached_rerun | 155 | 58 / 97 | 37.4194% | −$14,435.00 | 0.5209 | $15,506.00 | −$1,455.60 | rejected_negative_and_high_skip_rate |
| #9 | bhairava-1dte-monday-555 | Claim/audit inspection; not an independent backtest | 37 selected rows | 37 / 0 claimed | 100% claimed | ₹32,629.07 diagnostic | — | 0% claimed | ₹115.00 diagnostic | unverified_rejected_as_proof |
| #10 | filtered-opening-range-option-buy | not deep OTM; delta 0.45-0.72; original_trade_log_recomputation | 796 | 331 / 465 | 41.5829% | −₹205,661.73 | 0.7919 | ₹241,349.36 | −₹5,639.32 | rejected_not_deep_otm_and_negative |
| #11 | swing-high-break-call | not deep OTM; delta 0.5; original_trade_log_recomputation | 374 | 152 / 222 | 40.6417% | −₹6,003.07 | 0.9819 | ₹42,751.75 | −₹5,060.41 | rejected_not_deep_otm_and_negative |

**Important:** #10 and #11 are not deep OTM under their own rules (#10 delta 0.45–0.72; #11 delta 0.5). #7 is near-the-money flow and deep-OTM classification is not proven. They are retained as screened evidence, not shortlisted as deep-OTM winners.

## What was actually tested

- **#6, #7, #10, #11:** original NIFTY trade logs recomputed from the included CSVs. This verifies arithmetic and aggregates; it does not independently recreate every option-chain fill.
- **#8 p123:** unchanged source ran offline against its included cache. Two runs produced identical output hashes. It is US-stock data, not an NSE/multi-instrument pass.
- **#9 Bhairava:** README and audit CSVs inspected. The 100% WR / 0% drawdown claim is not accepted as proof because sessions are selected, non-traded sessions are separately listed, and `pts_captured` differs from `exit_px - start_px` in 15/37 rows.

## Source links and exact commits

| Candidate | Repository / commit | Source |
|---|---|---|
| #6 | `sachin80d/all-common-nifty-strategy-backtests` @ `f604428801c86eeb5807e729c1ed82e035f24f4a` | [source](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/expiry-lottery-option-buy) |
| #7 | `sachin80d/all-common-nifty-strategy-backtests` @ `f604428801c86eeb5807e729c1ed82e035f24f4a` | [source](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/writer-flow-otm-buy) |
| #10 | `sachin80d/all-common-nifty-strategy-backtests` @ `f604428801c86eeb5807e729c1ed82e035f24f4a` | [source](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/filtered-opening-range-option-buy) |
| #11 | `sachin80d/all-common-nifty-strategy-backtests` @ `f604428801c86eeb5807e729c1ed82e035f24f4a` | [source](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/f604428801c86eeb5807e729c1ed82e035f24f4a/strategies/swing-high-break-call) |
| #8 | `craigmediaservices/p123_options_backtesting` @ `79a687c885aca61b7311fb84cd46f661c22db096` | [source](https://github.com/craigmediaservices/p123_options_backtesting/tree/79a687c885aca61b7311fb84cd46f661c22db096) |
| #9 | `ca-manmohan/bhairava-1dte-monday-555` @ `4cb16121fcf9bd97007f493777b5392062a8d2fb` | [source](https://github.com/ca-manmohan/bhairava-1dte-monday-555/tree/4cb16121fcf9bd97007f493777b5392062a8d2fb) |

The four NIFTY candidates use commit `f604428801c86eeb5807e729c1ed82e035f24f4a`. Exact source rules, backtest files and original trade logs are included under `source/`; hashes are in `results/source_manifest.json`.

## Capital and risk rules

- Observed NIFTY log fields are research estimates, not a current exchange/broker margin quote. For #6 margin ranges ₹136–₹1,300; #7 ₹299–₹47,678; #10 ₹4,092–₹32,227; #11 ₹2,382–₹19,588. Do not treat these ranges as a live capital guarantee.
- Actual capital must be calculated as `quantity = integer lots × lot multiplier` and `required capital = quantity × unit price/premium + applicable margin + brokerage/taxes + loss buffer`.
- Fractional lots are never assumed. If one whole lot plus margin and costs exceeds the available capital, that scenario is **paper-trading-only**.
- p123 amounts are USD and its $100,000 capital base is a source paper-capital assumption, not NSE margin or a live-trading approval.
- Bhairava's claimed ₹20,000 ROI is not validated. Its actual exit-based diagnostic is only `(exit_px - start_px) * 75 - 65` on selected rows.
- High lot notional + low premium is a leverage hypothesis, not a profit guarantee. Strike, expiry, IV, delta/gamma, liquidity, maximum loss and tail reserve must be evaluated too.

## Deep-OTM evidence gate for the next test

A future candidate must provide genuine traded option prices, strike/delta/distance, expiry, full session coverage including non-traded days, skip rate, actual exit-based P&L after costs, profit factor, net P&L, max drawdown, worst trade and loss frequency. Out-of-sample/holdout evidence is required where available. Selected-session audits and peak-price claims are not proof. There is no universal “200 losses” tolerance; risk must be based on capital, maximum loss per trade and drawdown budget.

The strategy must also pass the existing multi-instrument gate: minimum 2 genuinely different instruments, preferably 4, with consistent direction and broad WR/net/DD behaviour. All new candidates #6–#11 currently have that gate **NOT MET**.

## Evidence and verification

```bash
python3 backtest/deep_otm/recompute_metrics.py
```

Expected output:

```text
VERIFIED: deep-OTM research metrics, year-wise results, and source hashes match
```

Machine-readable results: `results/recomputed_metrics.json`.  
Source hashes and exact URLs: `results/source_manifest.json`.  
Staged evidence: `harness/data/deep_otm_research.json`.  
Detailed tables: `RESULTS.md`.
