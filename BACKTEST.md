# Backtest runbook

Sab data ek saath ready nahi hai. Pehle packaged data verify/restore karo, phir backtest command chalao. Raw extracted folders local-only hote hain; committed packages durable copy hain.

## 1. Quick smoke test (committed data)

Bot 1 generic CSV backtest:

```bash
python3 backtest.py --csv my_data.csv --balance 10000
```

Alpaca fetch ke liye apne keys environment me rakho; keys repo ya chat me commit mat karo:

```bash
export ALPACA_KEY_ID=...
export ALPACA_SECRET_KEY=...
python3 backtest.py --symbol SPY --days 30
```

## 2. Bot2 packaged data: pehle verify, phir restore

Repo root se, ek command ek saath:

```bash
python3 "bot2/harness/data/backtest_all/restore_all.py" --verify-only
python3 "bot2/harness/data/backtest_all/restore_all.py"
```

Ye teen packages sequential restore karta hai: `hf_all_1min_package`, `back test bank`, `kaggle_futures_1min_package`.

Zenodo 2017–2020 raw ZIP chunks:

```bash
python3 harness/restore_zenodo.py --verify-only
python3 harness/restore_zenodo.py
```

Dhan alternate/live tar chunks:

```bash
python3 harness/restore_tar_chunks.py --verify-only
python3 harness/restore_tar_chunks.py
```

US SPY/QQQ/IWM EOD chains (MIT source package):

```bash
python3 harness/fetch_us_eod.py --verify-only
python3 harness/restore_spy_eod_chains.py --verify-only
python3 harness/restore_spy_eod_chains.py
```

Exp468 data-derived resume ledger rebuild:

```bash
python3 bot2/harness/rebuild_exp468_manifest.py --verify-only
python3 bot2/harness/rebuild_exp468_manifest.py
```

Restore scripts default me existing conflicting files overwrite nahi karte; explicit `--overwrite`, `--output-root` ya `--destination` options unke help output me dekho.

## 3. Backtest commands

Bot 2 day-level King-Day stats:

```bash
python3 bot2/harness/exp437_kingday_10y_backtest.py
```

Input: `bot2/harness/data/exp436_expiry_days/`.

Bot 2 1-minute premium backtest (NIFTY + SENSEX):

```bash
python3 bot2/harness/exp438_kingday_premium_backtest.py
```

Input: restored `bot2/harness/data/dhan_rolling/rolling/` plus expiry dataset. Outputs: `exp438_results.json` aur `exp438_trades.csv`.

Latest baked-rules runner (BANKNIFTY 2023 hi):

```bash
python3 bot2/harness/exp476_kingday_baked_rules.py
```

Quick smoke:

```bash
python3 bot2/harness/exp476_kingday_baked_rules.py --limit 1 --output-dir /tmp
```

Full original raw-data 10-year runner:

```bash
python3 bot2/harness/exp441f_universal.py
```

Iske liye Kaggle options/spot restore zaroori hai. Ye script ab fresh clone par hardcoded `/workspace/...` path use nahi karta.

## 4. Data locations

- Ordered hub: `bot2/harness/data/backtest_all/`; exact inventory `manifest.json` me.
- HF 1-minute package: `bot2/harness/data/hf_all_1min_package/` — 3,335 source files, 44 parts.
- Kaggle options/spot + Dhan rolling: `bot2/harness/data/back test bank/` — 4,812 CSV + 1,828 gzip, 22 parts.
- Kaggle futures: `bot2/harness/data/kaggle_futures_1min_package/` — 2,406 CSV, 1 part.
- Zenodo raw ZIP parts: `bot2/harness/data/hf_all_1min_package/zenodo_2017_2020_part_*.bin`.
- US EOD package: `harness/data/spy_eod_chains/` — 54 Parquet + provenance.
- Committed India EOD/2023/stock/currency datasets apni existing `bot2/harness/data/` paths me hain.

## 5. Known gaps — “sab fill” mat maano

- Early SENSEX options through `2023-05-14` missing; first non-empty Dhan SENSEX file `2023-05-15`.
- SPY 1-minute option chains ka verified redistribution license/source abhi blocked hai.
- MCX gold/silver/currency 1-minute data missing; crude/natural-gas source license bhi clear nahi.
- 2015–2016 1-minute options ka verified free source documented nahi; EOD coverage available hai.
- `exp403_candidates.json` ka original mining logic recover nahi hua.
- Original Alpaca raw bytes ke liye user keys chahiye.

Machine-readable status: `bot2/harness/data/backtest_all/manifest.json` → `known_gaps`.
