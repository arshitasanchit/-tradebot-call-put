# Backtest data location — India

Ye India datasets ke exact locations hain. **Committed files directly use ho sakte hain; packaged datasets ko pehle verify phir restore karna hoga.**

## Sabse simple backtest start

1. `bot2/harness/data/india_options_2023/` — BANKNIFTY full-chain 1-minute options 2023
2. `harness/data/india_1min/` — BANKNIFTY spot 1-minute 2015–2026
3. `bot2/harness/data/exp436_expiry_days/` — 454 NIFTY + 478 BANKNIFTY expiry days

Ye teeno directly committed hain; restore ki zaroorat nahi.

## India data locations

| Data | Exact location | Status / use |
|---|---|---|
| HF all 1-min: index, index options, MCX futures, stock options | `bot2/harness/data/hf_all_1min_package/` | Packaged; 3,335 source files / 44 parts |
| Backtest bank: Kaggle options/spot + Dhan rolling | `bot2/harness/data/back test bank/` | Packaged; 4,812 CSV + 1,828 gzip / 22 parts |
| Kaggle NIFTY + BANKNIFTY futures 1-min | `bot2/harness/data/kaggle_futures_1min_package/` | Packaged; 2,406 CSV / 1 part |
| India EOD options | `bot2/harness/data/india_eod_options/` | Committed direct use; NIFTY + BANKNIFTY EOD 2015–2026 |
| BANKNIFTY full-chain 1-min options | `bot2/harness/data/india_options_2023/` | Committed direct use; 2023, 13 files |
| HF stock options 1-min | `bot2/harness/data/hf_stocks_1min/` | Committed direct use; 2021–2026, 321 Parquet / 11 stocks |
| Stocks EOD options | `bot2/harness/data/stocks_eod/` | Committed direct use; 12 stocks, 2015–2026 |
| Currency EOD options | `bot2/harness/data/currency_eod/` | Committed direct use; 2024–2026, 3 yearly files |
| Expiry-day backtest dataset | `bot2/harness/data/exp436_expiry_days/` | Committed direct use; 454 NIFTY + 478 BANKNIFTY days |
| Kaggle stock-option sample | `bot2/harness/data/kaggle_stocks_sample/` | Committed direct use; January 2026, 1 CSV |
| India spot 1-min | `harness/data/india_1min/` | Committed direct use; 2015–2026, 40 CSV files |
| Zenodo NIFTY options 2017–2020 | `bot2/harness/data/hf_all_1min_package/zenodo_2017_2020_part_*.bin` | Packaged; 5 ZIP parts, expected 5,682 extracted files |

## Long spot history files

In do files ke liye bhi restore ya download nahi chahiye:

- `harness/data/india_1min/nifty_1min_2015-01_2024-03_sandeepkapri.csv` — NIFTY50, Jan 2015–Mar 2024
- `harness/data/india_1min/banknifty_1min_2015-01_2024-03_sandeepkapri.csv` — BANKNIFTY, Jan 2015–Mar 2024

Columns: `Instrument,Date,Time,Open,High,Low,Close`.

## Packaged datasets ka restore

Pehle verify-only:

```bash
python3 "bot2/harness/data/hf_all_1min_package/restore_hf_all.py" --verify-only
python3 "bot2/harness/data/back test bank/restore_backtest_bank.py" --verify-only
python3 "bot2/harness/data/kaggle_futures_1min_package/restore_kaggle_futures.py" --verify-only
python3 harness/restore_zenodo.py --verify-only
```

Phir full restore ke liye wahi commands `--verify-only` ke bina chalao.

Central hub: `bot2/harness/data/backtest_all/README.md`.
