# Backtest resume guide

Sab strategies ke tests/results ka central index root me `STRATEGY_REGISTER.md` me rahega.

## Files

- `expiry_put_backtest.py` — yearly expiry-put backtest.
- `restore_nifty_year.py` — old repository ke packaged data se expiry-day NIFTY options/spot files extract karta hai with hash verification.
- `aggregate_results.py` — included per-year result JSONs se aggregate metrics banata hai.
- `results/` — per-year baseline / 15:00 / 5× stop results + `aggregate.json`.
- `data/backtest_bank_manifest.json` — old repository data package manifest with hashes.
- `data/nifty_expiry_days.csv` — expiry-day file list used for extraction.
- `data/settlements/settlements_YEAR.csv` — compact expiry-day PE settlement rows; full EOD dumps duplicate nahi kiye.
- `expiry_condor/` — candidate #2 independent expiry-morning-range-condor backtest, raw/filled OI variants, comparison and coverage ledger.
- `weekly_strangle/` — candidate #3 bounded independent weekly-ATR-strangle backtest, year-wise results, source rules, hashes and restore helpers.
- `tpmr/` — candidate #4 Nifty-Algo-Engine TPMR source-code rerun, exact 153-trade reproduction, year-wise rupee analysis and data-cutoff validation.
- `psar/` — candidate #5 PSAR bounded available-bar source-code rerun, aligned/raw variants, NSE-verified roll manifest, year-wise results, timestamp sensitivity and partial-session ledger.
- `deep_otm/` — deep-OTM research screen for candidates #6–#11, exact source files/logs, original-log recomputation, p123 offline cached rerun, Bhairava claim audit, source hashes and year-wise results.

## Aggregate results ko verify karna

Repo root se:

```bash
python3 backtest/aggregate_results.py
```

Output `backtest/results/aggregate.json` se match hona chahiye.

Candidate #5 PSAR evidence ko verify karne ke liye:

```bash
python3 backtest/psar/aggregate_results.py
```

Deep-OTM evidence ko verify karne ke liye:

```bash
python3 backtest/deep_otm/recompute_metrics.py
```

Expected output: `VERIFIED: deep-OTM research metrics, year-wise results, and source hashes match`.

## Raw NIFTY expiry data restore karna

Raw data is repository mein nahi hai. Purani repository `arshitasanchit/-tradebot-call-put` ka blob-less/no-checkout clone chahiye, jisme data blobs available hon.

```bash
export TRADEBOT_REPO=/workspace/github__arshitasanchit__-tradebot-call-put
python3 backtest/restore_nifty_year.py 2020
```

Default output: `/tmp/nifty_expiry_2020`.
Override:

```bash
export NIFTY_EXPIRY_DIR=/tmp/nifty_expiry_2020
export BACKTEST_TMP_DIR=/tmp
```

Manifest/expiry-days defaults is repo ke `backtest/data/` se aate hain; `BACKTEST_MANIFEST` aur `NIFTY_EXPIRY_DAYS` se override kar sakte hain.

## Backtest rerun karna

```bash
python3 backtest/expiry_put_backtest.py 2020
```

- Raw NIFTY input default: `/tmp/nifty_expiry_2020`; override with `NIFTY_EXPIRY_DIR`.
- Settlement input default: is repo ka `backtest/data/settlements/settlements_2020.csv`.
- Agar compact settlement file na ho, to `NSE_EOD_DIR` se `/tmp/nse_eod_2020` fallback use hota hai.
- Result output default: `/tmp`; override with `BACKTEST_OUTPUT_DIR`.

## Important parser notes

- Option symbols: two-digit year, e.g. `NIFTY02JAN2012150PE`.
- Spot filenames: `nifty_spot02_01_2020.csv`.
- EOD expiry formats: `02-Jan-2020` aur ISO `2024-09-12`, dono handled.
- Official settlement sirf `settle > 1000` hone par use hota hai; warna verified spot close.
- 2025 Dhan rolling data ka format different hai; existing parser blindly reuse mat karna.
