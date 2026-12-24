# Expiry-morning-range-condor independent backtest

Candidate #2 ka independent rerun: `sachin80d/all-common-nifty-strategy-backtests` → `strategies/expiry-morning-range-condor`.

## Files

- `independent_backtest.py` — standard-library backtest engine plus HF parquet reader; exact entry, PCR, leg, target, time-exit and cost rules.
- `aggregate_results.py` — recomputes stored metrics and verifies the included summaries.
- `data/source_rules.json` — exact source defaults, cost rates and data-treatment notes.
- `results/independent_raw_oi.json` — HF zero-OI samples used literally.
- `results/independent_oi_forward_filled.json` — HF zero-OI samples forward-filled from the last observed nonzero OI per contract.
- `results/independent_oi_forward_filled_trades.csv` — per-trade filled-variant evidence.
- `results/original_trade_log.csv` — original repository trade log used only as a comparison baseline.
- `results/comparison.json` — full-covered and common-date metrics, unreproduced dates and extra dates.
- `results/data_coverage.json` — candidate/source inventory and missing-data ledger.

## Rules implemented

Weekly NIFTY expiry day; 09:15–09:44 spot range; previous-session open-inside-range filter; latest pre-09:45 PCR with 0.7–1.4 filter; short call/put one 50-point buffer beyond the rounded range and long wings 100 points away; entry at the first leg open at/after 09:45; positive credit required; 60% credit target with no stop; otherwise 14:30 exit; fixed quantity 65 and eight orders; source tax/brokerage/slippage model.

## Verify included results

From the repository root:

```bash
python3 backtest/expiry_condor/aggregate_results.py
```

The command recomputes metrics from the included trade rows and checks them against both result JSONs and `comparison.json`.

## Rerun notes

The independent script expects the same sandbox data layout used for the restore work:

- Kaggle expiry files: `/tmp/nifty_expiry_YEAR`.
- HF parquet: `/tmp/hf_nifty_2025_2026`, `/tmp/hf_nifty_missing`, `/tmp/hf_nifty_2024`, `/tmp/hf_nifty_extra`.
- NIFTY spot CSVs: `/tmp/nifty_spot_full`.
- HF metadata: `/tmp/hf_metadata.json`.
- Expiry calendar: `/tmp/exp436_nifty.csv`.
- Original comparison log: `/tmp/condor/trade_log.csv`.
- HF reading requires `pyarrow` (the sandbox used `/tmp/parquet-venv/bin/python`).

Raw multi-GB datasets are not duplicated into this repository. Restore them through the existing manifest/helpers and verify hashes before rerunning.

## Important limitation

HF `open_interest` contains zero-filled samples. The raw variant is the literal-data result; the forward-filled variant is a disclosed cleaning sensitivity, not a claim of byte-identical reproduction of the original data lake. Dhan partial rolling chains were not used to invent a full-chain PCR. Prices from different vendors can differ by a few paise, which can change target fills.

No guaranteed profit, live-trading proof, or 100% win-rate claim is made.

## Source links

- Strategy: https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/main/strategies/expiry-morning-range-condor
- Backtest source: https://github.com/sachin80d/all-common-nifty-strategy-backtests/blob/main/strategies/expiry-morning-range-condor/backtest.py
- Original trade log: https://github.com/sachin80d/all-common-nifty-strategy-backtests/blob/main/strategies/expiry-morning-range-condor/trade_logs/expiry_day_morning_range_iron_condor_2021-10-01_2026-09-30.csv
- HF data: https://huggingface.co/datasets/thetrademarkk/india-index-options-1m
- Kaggle data: https://www.kaggle.com/datasets/ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024
