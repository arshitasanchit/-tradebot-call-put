# Weekly ATR-band strangle — independent rerun

This folder preserves the candidate #3 source rules, compact evidence, and an independent bounded backtest. It does **not** contain the raw multi-GB options/futures datasets.

## Evidence

- `independent_backtest.py` — independent entry, ATR, delta-floor, stop, expiry, and cost implementation.
- `tools/futures_atr.py` — restored Kaggle futures session aggregation and Wilder ATR.
- `tools/decode_vix.py` — decoder and validation for the public daily India VIX OHLC source.
- `tools/kaggle_futures_package/` — restore script and compact manifests; the raw `part_000.tar` is restore-only.
- `data/source_rules.json` — exact source parameters, costs, capital notes, and provenance.
- `data/input_manifest.json` — SHA256 hashes and URLs for the 179 HF weekly option files and compact evidence.
- `data/original_trade_log.csv` — original 241-trade source log for comparison.
- `results/independent_results.json` — independent trades and fail-closed skips.
- `results/independent_trades.csv` — compact per-trade evidence.
- `results/comparison_summary.json` — stored aggregate/common-date comparison.
- `results/verification.json` — output of the standalone aggregator.
- `RESULTS.md` — year-wise results, limitations, instrument, and capital answer.

## Data layout expected by the runner

The runner defaults to `/tmp/strangle`; set `STRANGLE_ROOT` to use another scratch directory. Set `STRANGLE_OPTIONS_DIR` if the HF weekly files are elsewhere.

```text
$STRANGLE_ROOT/
  hf_options/                         # 179 options/NIFTY/<expiry>.parquet files
  NIFTY_index.parquet                 # HF index/NIFTY.parquet
  kaggle_futures/kaggle_2020_2024/
    nifty_data/nifty_fut/**/*.csv     # restored genuine Kaggle futures
```

The decoded VIX CSV is included under `data/` and is used as a fallback. Raw files are identified by `data/input_manifest.json`; download them only from the listed public sources and verify hashes before running.

The futures restore helper expects its raw `part_000.tar` beside `tools/kaggle_futures_package/restore_kaggle_futures.py`. The tar is available in the old resume repository's `bot2/harness/data/kaggle_futures_1min_package/`; do not commit it here.

## Run

```bash
export STRANGLE_ROOT=/tmp/strangle
/tmp/parquet-venv/bin/python backtest/weekly_strangle/independent_backtest.py
python3 backtest/weekly_strangle/aggregate_results.py
```

The first command writes fresh scratch results under `$STRANGLE_ROOT`; it does not overwrite the committed evidence. The second command verifies the committed evidence and writes `results/verification.json`.

## Scope and honesty

The independent period is **2021-10-01 through 2024-10-31**. Genuine F1 futures after 2024-10-31 were not available in the restored package, so the full original period through 2026-09-30 is not claimed. The VIX source is an independent daily series, not the original intraday lake series. See `RESULTS.md` for the exact comparison and all limitations.
