# Expiry-morning-range-condor — independent results

Period: **2021-10-01 to 2026-09-30**. These are independent backtest results on the available genuine/public data, not live-trading evidence.

## Original repository baseline

The original trade log contains **107 trades**:

- **87 wins / 20 losses — 81.31% WR**
- Net **+₹30,725.91**
- Mean ₹287.16; median ₹582.42; worst −₹5,037.61
- Max drawdown ₹7,570.49; profit factor 1.9644
- Exits: 86 target / 21 time

## Independent rerun

| Variant | Covered trades | WR | Net P&L | Max DD | Target / time |
|---|---:|---:|---:|---:|---:|
| HF OI raw | 69 | 79.71% | +₹16,872.41 | ₹7,578.92 | 56 / 13 |
| HF OI forward-filled | 96 | 81.25% | +₹28,431.88 | ₹7,578.92 | 78 / 18 |

The forward-filled variant carries the last observed nonzero HF OI per contract through zero-filled samples. It is a disclosed sensitivity analysis, not a claim of exact original-lake reproduction.

## Common-date comparison

The cleaner comparison uses only dates present in both the independent filled result and the original log: **95 dates**.

| Metric | Independent filled | Original log on same dates |
|---|---:|---:|
| Trades | 95 | 95 |
| Wins / losses | 78 / 17 | 78 / 17 |
| WR | **82.11%** | **82.11%** |
| Net P&L | **+₹29,124.14** | **+₹28,911.38** |
| Mean | ₹306.57 | ₹304.33 |
| Median | ₹588.94 | ₹582.42 |
| Max DD | ₹7,578.92 | ₹7,570.49 |
| Profit factor | 2.0701 | 2.0669 |

Net difference on common dates is **+₹212.76** for the independent rerun (about 0.74%). Vendor price differences and target-fill behaviour can explain small per-trade differences; one common date also has a different exit reason.

## Coverage and skips

- Candidate sessions examined: **261**.
- Source files available: **157 Kaggle / 92 HF / 12 missing**.
- Filled variant skips: **108** previous-range filter, **45** PCR filter, **12** missing/incomplete options data.
- Raw variant skips: **108** previous-range filter, **72** PCR filter, **12** missing/incomplete options data.

The 12 original-log dates not reproduced are:

- PCR filter after the disclosed HF treatment: `2025-07-17`, `2026-05-26`.
- Missing or incomplete expiry-day options data: `2026-06-09`, `2026-06-16`, `2026-07-14`, `2026-07-21`, `2026-07-28`, `2026-08-04`, `2026-08-11`, `2026-08-25`, `2026-09-01`, `2026-09-22`.

One independent filled trade is not in the original log: `2021-11-25` (net −₹692.26). It remains visible rather than being silently removed.

## Interpretation

On the 95 common dates, win rate matches exactly and net P&L is close, but the full-period result is **not directly comparable** because required sessions are missing and HF OI needs a disclosed cleaning assumption. This is not proof of a live edge, future profitability, or executable fills. The approximate `margin=65000` field is not a margin calculation and was not used in P&L.

Next candidates remain shortlist only: #3 `weekly-atr-band-strangle`, #4 `Nifty-Algo-Engine TPMR`, and #5 `psar-always-in-futures`.
