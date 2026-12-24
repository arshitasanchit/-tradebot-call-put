# PSAR always-in futures — bounded rerun bundle

This folder preserves candidate #5 source rules, unchanged source code, a local data adapter, hash manifests, original and rerun trade logs, year-wise analysis, and coverage evidence. Raw market-data archives are **not** committed.

## Important scope

- Research window: **2021-10-01 through 2024-10-31**.
- Primary result is an **available-bar rerun**, not a complete fail-closed or byte-identical original-lake reproduction.
- Genuine F1 futures after 2024-10-31 are missing; the full original period through 2026-09-30 is not claimed.
- Nine F1 and fourteen spot sessions are partial/non-standard; fifteen primary trades touch partial F1 sessions. See `data/data_coverage.json` and `results/comparison.json`.
- The primary variant applies an inferred +1-minute legacy timestamp alignment through 2022-11-30. A raw no-shift sensitivity is included because the difference is material.

## Files

- `source/` — unchanged `backtest.py`, `fut_common.py`, `costs.py`, and `strategy.json` from the original strategy.
- `run_backtest.py` — standalone adapter; verifies every restored F1/spot file hash and calls the unchanged source.
- `validate_inputs.py` — regenerates the partial-session coverage ledger from restored inputs.
- `aggregate_results.py` — stdlib-only recomputation and verification of stored aggregates and year-wise metrics.
- `data/source_rules.json` — exact source parameters, costs, capital notes, and source hashes.
- `data/input_manifest.json` — 1,203 F1 file hashes plus four spot URLs/hashes and the Kaggle package hash.
- `data/roll_calendar_manifest.json` — 37 public NSE bhavcopy roll-date checks with URL, bytes, and SHA256.
- `data/data_coverage.json` — partial-session and unverified-calendar ledger.
- `data/original_trade_log.csv` — original full 1,338-trade log.
- `results/aligned_trades.csv` — primary 835-trade available-bar rerun.
- `results/raw_trades.csv` — raw no-shift 833-trade sensitivity.
- `results/comparison.json` — aggregate, year-wise, match, coverage, and capital evidence.
- `results/verification.json` — output of the standalone aggregator.
- `RESULTS.md` — user-facing year-wise report and capital answer.

## Restore and run

The runner expects restored inputs at these default locations (override with CLI arguments):

```text
/tmp/strangle/kaggle_futures/kaggle_2020_2024/nifty_data/nifty_fut/**/*.csv
/tmp/candidate4/data/NIFTY50_1min_202{1,2,3,4}.csv
```

Restore the Kaggle package with the existing helper:

```bash
python3 backtest/weekly_strangle/tools/kaggle_futures_package/restore_kaggle_futures.py \
  --repo-root /path/to/blob-less/old-repo --output-root /tmp/strangle/kaggle_futures
```

The raw `part_000.tar` is restore-only and is not committed here. Spot files can be downloaded only from the URLs in `data/input_manifest.json`; verify their hashes before running.

Run the primary variant (writes scratch output, not committed evidence):

```bash
/tmp/candidate4/venv/bin/python backtest/psar/run_backtest.py \
  --output-dir /tmp/psar-rerun-primary
```

Run the raw no-shift sensitivity:

```bash
/tmp/candidate4/venv/bin/python backtest/psar/run_backtest.py \
  --shift-cutoff '' --output-dir /tmp/psar-rerun-raw
```

Regenerate the coverage ledger after restoring inputs:

```bash
/tmp/candidate4/venv/bin/python backtest/psar/validate_inputs.py \
  --output /tmp/psar-coverage.json
```

Verify the committed evidence with only the Python standard library:

```bash
python3 backtest/psar/aggregate_results.py
```

Expected verification: `VERIFIED: stored aggregates, year-wise metrics, match counts, coverage-qualified count, and capital calculation match`.

## Data and honesty rules

- Do not substitute NIFTY spot bars for F1 futures.
- Do not invent missing bars, fills, roll dates, margin, or results.
- Raw multi-GB datasets stay outside GitHub; use the manifests and restore helpers.
- This is historical research only, not investment advice or live-trading proof.
