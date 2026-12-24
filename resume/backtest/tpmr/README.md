# TPMR candidate #4 — source-code rerun

This folder preserves the TPMR source rules, unchanged backtest code, compact evidence, and verification tools. The raw 57.7 MB NIFTY CSV dataset is **not committed**.

## Files

- `source/nifty_algo/` — unchanged source backtest, strategy, indicators, bar construction, and configuration.
- `data/source_rules.json` — exact TPMR rules, costs, data window, and provenance.
- `data/input_manifest.json` — URLs, byte counts, SHA256 hashes, and bar-count validation for all 20 raw input files.
- `data/original_backtest_summary.json` and `data/original_backtest_trades.csv` — original source results.
- `results/rerun_summary.json` and `results/rerun_trades.csv` — verified rerun results; both match the original exactly.
- `results/rerun_full_trades.csv` — full rerun trade/feature output.
- `results/analysis.json` and `results/verification.json` — year-wise rupee metrics and verification output.
- `tools/prepare_research_data.py` — applies the research cutoff and validates 888,302 regular-session bars.
- `tools/compact_trades.py` — creates the compact trade-log layout.
- `aggregate_results.py` — standalone verification and year-wise/rupee analysis.
- `RESULTS.md` — complete results, capital, instrument, and limitations.

## Rebuild the research input

Download the files listed in `data/input_manifest.json` into a scratch directory, verify their hashes, then run:

```bash
python3 backtest/tpmr/tools/prepare_research_data.py \
  --input-dir /tmp/tpmr_raw \
  --output-dir /tmp/tpmr_research
```

Expected validation:

```text
regular_session_bars = 888302
start = 2017-04-03T09:15:00
end = 2026-11-06T15:29:00
duplicates_in_research_window = 0
```

## Run the unchanged source backtest

```bash
python3 -m venv /tmp/tpmr-venv
/tmp/tpmr-venv/bin/pip install -r backtest/tpmr/source/requirements.txt
cd backtest/tpmr/source
/tmp/tpmr-venv/bin/python -m nifty_algo.backtest \
  --data /tmp/tpmr_research \
  --history full \
  --out /tmp/tpmr_rerun
cd ../../..
python3 backtest/tpmr/tools/compact_trades.py \
  /tmp/tpmr_rerun/trades.csv \
  /tmp/tpmr_rerun/backtest_trades_compact.csv
python3 backtest/tpmr/aggregate_results.py
```

The last command verifies the committed evidence. A fresh rerun can be compared with `data/original_backtest_trades.csv` and `data/original_backtest_summary.json`.

## Honesty and scope

This is an independent source-code rerun on the public dataset named by the research. It is not a new live-trading validation. Futures basis, rollover, actual broker margin, and option execution costs are not modelled. See `RESULTS.md` for the risk-capital estimate and year-wise results.
