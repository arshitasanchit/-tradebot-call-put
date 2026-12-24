# Bot2 backtest data hub

Ye folder Bot2 ke backtest data ka ordered entry point hai. Raw extracted folders local-only hote hain; committed packages aur manifests durable copy hain. Is folder mein duplicate raw data nahi daala gaya.

## Quick start

Repo root se pehle verify-only:

```bash
python3 "bot2/harness/data/backtest_all/restore_all.py" --verify-only
python3 harness/restore_zenodo.py --verify-only
python3 harness/restore_tar_chunks.py --verify-only
python3 harness/fetch_us_eod.py --verify-only
python3 harness/restore_spy_eod_chains.py --verify-only
python3 bot2/harness/rebuild_exp468_manifest.py --verify-only
```

Phir sequential full restore:

```bash
python3 "bot2/harness/data/backtest_all/restore_all.py"
python3 harness/restore_zenodo.py
python3 harness/restore_tar_chunks.py
python3 harness/restore_spy_eod_chains.py
python3 bot2/harness/rebuild_exp468_manifest.py
```

`restore_all.py` teen packaged datasets restore karta hai: `hf_all_1min_package`, phir `back test bank`, phir `kaggle_futures_1min_package`. Baaki commands Zenodo, Dhan alternate/live aur US EOD packages handle karte hain. Default me existing conflicting files overwrite nahi hote; explicit `--overwrite`, `--output-root` ya `--destination` options unke help output me dekho.

## Packaged datasets

1. `bot2/harness/data/hf_all_1min_package/` — HF index/options/MCX-futures/stocks-options 1-minute Parquet; **3,335 source files, 44 parts**.
2. `bot2/harness/data/back test bank/` — Kaggle options/spot + Dhan rolling; **4,812 CSV + 1,828 gzip, 22 parts**.
3. `bot2/harness/data/kaggle_futures_1min_package/` — Kaggle NIFTY + BANKNIFTY futures 1-minute CSV; **2,406 files, 1 part**.
4. `bot2/harness/data/hf_all_1min_package/zenodo_2017_2020_part_*.bin` — Zenodo 2017–2020 raw ZIP; **5 parts / 311,874,449 bytes**. Restore: `harness/restore_zenodo.py`; expected extracted inventory **5,682 files / 1,727,483,939 bytes**.
5. `dhan_rolling_alt_M1_part_*.bin` aur `dhan_live_expiry_contracts_part_*.bin` — **2 parts each**. Restore: `harness/restore_tar_chunks.py`.
6. `harness/data/spy_eod_chains/` — SPY/QQQ/IWM EOD options chains; **54 Parquet files + provenance**, MIT source `anahatsingh-ui/options-dataset-hist` commit `37f6c456fe1a4775c875673fb8ef907d5cd2fd66`. Legacy restore target: `/tmp/data_hunt/spy_eod_chains`.
7. `bot2/harness/data/exp468_manifest.jsonl` — **3,518 data-derived records** rebuilt from committed `stocks_eod` + `currency_eod` CSVs. Ye original network-fetch ledger ka claim nahi karta.

Baaki committed datasets: `india_eod_options`, `india_options_2023`, `hf_stocks_1min`, `stocks_eod`, `currency_eod`, `india_1min`, `exp436_expiry_days` aur related EOD/spot files apni existing repo paths par hain. Exact inventory aur byte counts `manifest.json` me hain.

### Direct-use long spot history (no restore needed)
- `harness/data/india_1min/nifty_1min_2015-01_2024-03_sandeepkapri.csv` — NIFTY50 1-min, Jan 2015–Mar 2024 (~51 MB).
- `harness/data/india_1min/banknifty_1min_2015-01_2024-03_sandeepkapri.csv` — BANKNIFTY 1-min, Jan 2015–Mar 2024 (~54 MB).

Columns: `Instrument,Date,Time,Open,High,Low,Close`. Ye committed files hain; inke liye restore ya download nahi chahiye.

## Local-only raw files

Raw extracted folders commit nahi kiye jate:

- `bot2/harness/data/zenodo_2017_2020/Nifty Options Data/`
- Dhan alternate/live extracted folders
- `/tmp/data_hunt/spy_eod_chains/`

Unke packaged ZIP/tar parts source of truth hain. Naya dataset aaye to `manifest.json` update karo; missing data ko `known_gaps` me exact count ke saath track karo.

## Known gaps

Full list `manifest.json -> known_gaps` me hai. Key items:

- **Early SENSEX options 2021–2023-05-14 missing.** First non-empty Dhan SENSEX file `2023-05-15` hai; report: `early_index_report.json`.
- **SPY 1-minute option chains** ka verified redistribution license/source abhi blocked hai.
- **MCX gold/silver/currency 1-minute** data missing; currency EOD alag present hai.
- **2015–2016 1-minute options** ka verified free source documented nahi; EOD coverage available hai.
- `exp403_candidates.json` ka original mining logic recover nahi hua.
- Original Alpaca raw bytes ke liye user keys chahiye.

## Backtest entry points

Easy commands aur data paths: repo root `BACKTEST.md`. Ordered machine-readable status: is folder ka `manifest.json`.
