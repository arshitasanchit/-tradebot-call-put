# Candidate #4 Nifty-Algo-Engine TPMR — 2026-12-24

## Status

Source rules and original results inspected. A source-code rerun on the public NIFTY 1-minute dataset is complete and exactly matches the original compact trade log and summary JSON. Year-wise rupee analysis and durable packaging are in progress.

## Source and rules

- Repository: `vnkthere2u/Nifty-Algo-Engine`.
- TPMR: one decision per day at 15:25 IST; BUY when close > SMA50 and (Wilder RSI(2) < 10 or IBS < 0.15); long only, one position.
- Exit at a later 15:25 when close > previous day's high, or after 10 trading days; disaster stop 8×ATR(14); closing ATR stop disabled.
- Source backtest uses full-session history for prior days and the 15:25 snapshot for the current day; cost is `0.0004 × entry price` in index points per trade; lot size 65.
- Research period: 2017-04-03 through 2026-11-06. The November input was explicitly cutoff at 2026-11-06 15:29:59; using all of November incorrectly adds two later trades.

## Data verification

- Public source: `technovusin/nifty50-historical-data`, 1-minute CSVs.
- Downloaded 20 files (2017–2025 yearly, 2026 January–November monthly), 57,740,838 bytes total; raw CSVs are not committed.
- Exact research validation: **888,302 unique regular-session bars**, 2017-04-03 09:15 through 2026-11-06 15:29; zero duplicate timestamps in the research window.
- Source backtest run with pandas/numpy in a temporary venv.

## Exact reproduction

- Original compact log: 153 trades; rerun compact log is byte-identical (SHA256 `18ad904161116fc1503e96d35dbd6ee3751f9deaf3ba0085d00b1e7f89b97bbb`).
- Original and rerun `backtest_summary.json` are identical (SHA256 `ae7327b477e581dd77ef2c634f9e486e3d29563f0284b37268de100d4e6620e1`).
- Original/rerun: **153 trades, 111 wins / 42 losses, 72.5% WR, +6,059.7 points, PF 1.57, max DD −1,931.7 points, worst −1,120.1 points**.
- In-sample 2017–2022: 92 trades, 70.7% WR, PF 1.51. Out-of-sample 2023+: 61 trades, 75.4% WR, PF 1.62.
- Exit mix: 150 target exits, 3 time exits; no disaster stops.

## Rupee analysis (65 units)

- Net: **+₹393,882.32** per lot.
- Max drawdown: **₹125,560.32** per lot; source research recommends at least 2× this, approximately **₹2.51 lakh per lot**, plus exchange/broker margin and buffer.
- Source `capital_per_trade=100000` is a paper notional setting, not sufficient actual futures risk capital.
- Year-wise rupee analysis is being finalized in `backtest/tpmr/`.

## Year-wise rupee results

Year-wise drawdown resets at each entry year and uses 65 units:

| Year | Trades (W/L) | WR | Net P&L | Max DD | Worst |
|---|---:|---:|---:|---:|---:|
| 2017 | 11 (7/4) | 63.64% | −₹20,611.86 | ₹50,065.90 | −₹18,297.85 |
| 2018 | 18 (11/7) | 61.11% | −₹8,585.88 | ₹23,919.75 | −₹22,265.70 |
| 2019 | 19 (13/6) | 68.42% | +₹3,745.36 | ₹34,141.40 | −₹32,711.56 |
| 2020 | 11 (11/0) | 100.00% | +₹102,667.79 | ₹0.00 | +₹62.55 |
| 2021 | 18 (14/4) | 77.78% | +₹112,290.23 | ₹68,637.68 | −₹52,769.64 |
| 2022 | 15 (9/6) | 60.00% | −₹14,895.29 | ₹43,764.92 | −₹32,867.70 |
| 2023 | 16 (13/3) | 81.25% | +₹30,881.18 | ₹67,662.84 | −₹40,733.28 |
| 2024 | 20 (16/4) | 80.00% | +₹142,624.87 | ₹67,779.87 | −₹67,779.87 |
| 2025 | 18 (13/5) | 72.22% | +₹52,668.32 | ₹72,803.92 | −₹72,803.92 |
| 2026 through cutoff | 7 (4/3) | 57.14% | −₹6,902.40 | ₹19,947.55 | −₹19,947.55 |
| **Total** | **153 (111/42)** | **72.55%** | **+₹393,882.32** | **₹125,560.32** | **−₹72,803.92** |

## Verification and delivery

- `python3 backtest/tpmr/aggregate_results.py` passed: `VERIFIED: exact trade log, summary, year-wise metrics, and risk calculations match`.
- `tools/prepare_research_data.py` independently reproduced the 888,302-bar validation.
- Bundle: `backtest/tpmr/`; staged evidence: `harness/data/tpmr_comparison.json`.
- Delivery is through existing PR #1 and PR #17 using the established unsigned GitHub API route. PR #17 CI monitoring is not assumed approved.

## Honesty

This is an independent source-code rerun on the named public dataset, not a new live-trading validation. Exact reproduction does not prove future edge. Futures basis, rollover, and actual broker margin are not modelled by the source.
