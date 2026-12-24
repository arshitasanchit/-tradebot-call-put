# Candidate #5 — PSAR always-in futures

## Bottom line

A bounded **available-bar source-code rerun** was completed for **2021-10-01 through 2024-10-31**. It is not a full rerun through 2026-09-30, not byte-identical to the original lake, and not live-trading proof. Genuine F1 futures after 2024-10-31 were not available in the restored public package.

| Variant | Trades | Wins / losses | WR | Net P&L | Max DD | Worst trade |
|---|---:|---:|---:|---:|---:|---:|
| Primary aligned available-bar rerun | 835 | 328 / 507 | 39.28% | +₹246,233.09 | ₹304,357.55 | −₹37,504.17 |
| Original bounded subset | 835 | 329 / 506 | 39.40% | +₹252,316.05 | ₹301,325.44 | −₹37,504.17 |
| Raw no-shift sensitivity | 833 | 326 / 507 | 39.14% | +₹172,763.89 | ₹331,177.20 | −₹37,504.17 |

The primary result is **−₹6,082.96** versus the original bounded subset; WR differs by **-0.1198 percentage points**, and max DD is **₹3,032.11 worse**.

The original full log (2021-10-01..2026-09-30) remains **1,338 trades, 523 wins / 815 losses, 39.0882% WR, +₹696,044.96 net, max DD ₹301,325.44**. It is shown as a baseline, not as an independently reproduced full-period result.

## Primary year-wise results

| Year | Trades | Wins / losses | WR | Net P&L | Max DD | Worst trade |
|---|---:|---:|---:|---:|---:|---:|
| 2021 | 69 | 32 / 37 | 46.38% | +₹128,854.29 | ₹42,647.17 | −₹11,373.52 |
| 2022 | 271 | 107 / 164 | 39.48% | −₹130,013.04 | ₹216,554.64 | −₹37,504.17 |
| 2023 | 265 | 106 / 159 | 40.00% | +₹156,585.61 | ₹99,888.08 | −₹14,117.79 |
| 2024 (through Oct) | 230 | 83 / 147 | 36.09% | +₹90,806.23 | ₹142,722.56 | −₹13,588.56 |

## Original bounded year-wise comparison

| Year | Trades | WR | Original net | Primary net | Difference |
|---|---:|---:|---:|---:|---:|
| 2021 | 69 | 46.38% | +₹128,854.39 | +₹128,854.29 | −₹0.10 |
| 2022 | 271 | 39.48% | −₹130,210.80 | −₹130,013.04 | +₹197.76 |
| 2023 | 265 | 40.38% | +₹159,989.07 | +₹156,585.61 | −₹3,403.46 |
| 2024 (through Oct) | 230 | 36.09% | +₹93,683.39 | +₹90,806.23 | −₹2,877.16 |

## Validation against the original log

- **720/835** primary trades match the original exactly on entry time, exit time, side, entry/exit prices and exit reason.
- **758/835** match on entry/exit timestamp and side.
- Raw no-shift variant: **482** exact trade-key matches and **521** timestamp/side matches.
- Common entry dates: **603**; original net +₹252,316.05, primary net +₹246,033.12, difference −₹6,282.93.
- The primary variant uses an **inferred +1-minute legacy timestamp alignment through 2022-11-30**. This alignment was tested against roll/reopen prices; it is not metadata supplied by the original lake. The raw no-shift result is retained because the difference is material.

## Data coverage and fail-closed status

- F1 input: restored Kaggle `NIFTY-I` 1-minute CSVs through **2024-10-31**; 285,535 regular-session bars in the research window.
- Spot input: public NIFTY 1-minute files used only for basis/roll validation; never substituted for futures.
- **9 F1 sessions** and **14 spot sessions** are partial/non-standard. A standard session has 375 regular bars.
- Two F1 days are truncated at 12:30: **2024-03-02** and **2024-05-18** (106 regular bars each).
- **15 primary trades** touch partial F1 sessions. They are listed in `results/comparison.json`; no missing bars or prices were fabricated.
- **Status: NOT COMPLETE for a strict fail-closed claim.** The numbers above are an available-bar rerun with coverage qualifications, not a certified complete backtest.

Partial F1 sessions:

| Date | Regular F1 bars |
|---|---:|
| 2021-11-04 | 0 |
| 2022-01-13 | 373 |
| 2022-06-28 | 373 |
| 2023-03-28 | 374 |
| 2023-06-23 | 333 |
| 2023-09-12 | 373 |
| 2023-10-26 | 372 |
| 2024-03-02 | 106 |
| 2024-05-18 | 106 |

## Instrument and capital

- **Instrument:** NIFTY near-month index futures; one fixed 65-unit lot; always long or short with 30-minute PSAR reversals.
- Source approximate margin: **₹195,000/lot** at NIFTY ~25,000. The source formula `0.12 × entry price × qty` produced observed primary estimates of **₹118,942–₹205,209** per trade. These are estimates, not actual broker margin quotes.
- Margin-only reference: **about ₹2.05 lakh** at the highest observed entry, plus actual exchange/broker margin and buffer.
- Risk-based reference: **2× primary max DD = ₹608,715.10 per lot**, plus actual margin/buffer. This is a risk estimate, not a guaranteed return.
- **₹5,000–₹15,000 cannot trade one NIFTY futures lot.** No fractional-lot assumption is made.

## Costs and source

Primary costs included: gross +₹667,834.88, slippage ₹185,670.60, brokerage ₹39,412.00, taxes ₹196,519.19; profit factor **1.0843**. Exit mix: {'SAR reverse': 798, 'monthly roll': 37}.

- [Original strategy source](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/main/strategies/psar-always-in-futures)
- [Original trade log](https://github.com/sachin80d/all-common-nifty-strategy-backtests/blob/main/strategies/psar-always-in-futures/trade_logs/parabolic_sar_stop_and_reverse_2021-10-01_2026-09-30.csv)
- [Restored Kaggle futures dataset](https://www.kaggle.com/datasets/ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024)
- [Public NIFTY spot source](https://github.com/technovusin/nifty50-historical-data)

Past backtests do not predict future results. No guaranteed profit, 100% WR, or live-trading claim is made.
