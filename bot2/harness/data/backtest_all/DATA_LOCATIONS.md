# Backtest data locations

Ye central map hai: kaun-sa data kahan hai, kaun-si coverage hai, aur kya restore karna hai. Exact file counts aur byte counts `manifest.json` me hain.

## Spot price data — direct use, no restore needed

| Data | Exact path | Coverage |
|---|---|---|
| NIFTY + BANKNIFTY spot 1-min | `harness/data/india_1min/` | 2015–2026, 40 CSV files |
| NIFTY50 long spot history | `harness/data/india_1min/nifty_1min_2015-01_2024-03_sandeepkapri.csv` | Jan 2015–Mar 2024 |
| BANKNIFTY long spot history | `harness/data/india_1min/banknifty_1min_2015-01_2024-03_sandeepkapri.csv` | Jan 2015–Mar 2024 |
| SPY spot 5-min | `harness/data/spy_60d_5m.csv`, `harness/data/spy_4y_5m.csv`, `harness/data/spy_10y_5m.csv` | 60 days / 4 years / 10 years |
| SPX spot 1-min | `harness/data/spx_1min_2010_2015/` | 2010–2015; volume=0, SPY proxy required |

The two Sandeep Kapri CSVs already have columns `Instrument,Date,Time,Open,High,Low,Close`; inke liye restore ya download nahi chahiye.

## Other direct-use committed datasets

| Data | Exact path | Coverage / contents |
|---|---|---|
| India EOD options | `bot2/harness/data/india_eod_options/` | NIFTY + BANKNIFTY EOD, 2015–2026, 293 files |
| BANKNIFTY full-chain 1-min options | `bot2/harness/data/india_options_2023/` | 2023, 13 files |
| HF stock options 1-min | `bot2/harness/data/hf_stocks_1min/` | 2021–2026, 321 Parquet files / 11 stocks |
| Stocks EOD options | `bot2/harness/data/stocks_eod/` | 12 stocks, 2015–2026, 12 yearly files |
| Currency EOD options | `bot2/harness/data/currency_eod/` | 2024–2026, 3 yearly files |
| Expiry-day backtest dataset | `bot2/harness/data/exp436_expiry_days/` | 454 NIFTY + 478 BANKNIFTY days |
| Kaggle stock-option sample | `bot2/harness/data/kaggle_stocks_sample/` | January 2026, 1 CSV |
| SPY EOD option chains 2010–2015 | `harness/data/odx_eod_2010_2015/` | 6 7z archives |
| SPY/QQQ/IWM EOD option chains | `harness/data/spy_eod_chains/` | 2008–2025, 54 Parquet files + provenance |
| Daily price history | `harness/data/` root: `spy_daily_*`, `spx_daily_*`, `nifty_daily_*`, `banknifty_daily_*` | Filename ranges vary by series |
| Volatility / VIX | `harness/data/` root: `vix*`, `vix3m_*`, `vix6m_*`, `vix9d_*`, `vxx_*`, `vxz_*` | Daily, 10y and derived series |
| Macro / events | `harness/data/fred_dxy.csv`, `harness/data/fred_wti.csv`, `harness/data/fomc/`, `harness/data/pelosi/` | DXY, WTI, FOMC and event files; Pelosi files are event data, not market bars |
| Sector breadth | `harness/data/breadth_5m.json`, `harness/data/breadth_10y.json.gz` | 12-sector ETF breadth |

## Packaged datasets — verify, then restore

| Data | Package path | Restore script |
|---|---|---|
| HF all 1-min: index, index options, MCX futures, stock options | `bot2/harness/data/hf_all_1min_package/` | `python3 "bot2/harness/data/hf_all_1min_package/restore_hf_all.py" --verify-only` |
| Kaggle options/spot + Dhan rolling | `bot2/harness/data/back test bank/` | `python3 "bot2/harness/data/back test bank/restore_backtest_bank.py" --verify-only` |
| Kaggle NIFTY + BANKNIFTY futures 1-min | `bot2/harness/data/kaggle_futures_1min_package/` | `python3 "bot2/harness/data/kaggle_futures_1min_package/restore_kaggle_futures.py" --verify-only` |
| Zenodo NIFTY options 2017–2020 | ZIP parts inside `bot2/harness/data/hf_all_1min_package/` | `python3 harness/restore_zenodo.py --verify-only` |
| Dhan alternate/live archives | BIN parts inside `bot2/harness/data/hf_all_1min_package/` | `python3 harness/restore_tar_chunks.py --verify-only` |
| US EOD chains legacy `/tmp` layout | `harness/data/spy_eod_chains/` | `python3 harness/restore_spy_eod_chains.py --verify-only` |
| exp468 resume ledger | `bot2/harness/data/exp468_manifest.jsonl` | `python3 bot2/harness/rebuild_exp468_manifest.py --verify-only` |

Full restore ke liye wahi commands `--verify-only` ke bina chalao. Pehle verify-only zaroor karo.

## Ordered restore entry point

```bash
python3 "bot2/harness/data/backtest_all/restore_all.py" --verify-only
python3 harness/restore_zenodo.py --verify-only
python3 harness/restore_tar_chunks.py --verify-only
python3 harness/fetch_us_eod.py --verify-only
python3 harness/restore_spy_eod_chains.py --verify-only
python3 bot2/harness/rebuild_exp468_manifest.py --verify-only
```

Phir sequential full restore ke liye same commands `--verify-only` ke bina chalao.

## Known gaps

- Early SENSEX options through **2023-05-14** missing; first non-empty Dhan SENSEX file is `2023-05-15`.
- MCX options and currency **1-minute** data missing; currency EOD data is separately available.
- **2015–2016 1-minute options** ka verified free source nahi mila; EOD 2015–2026 data covers that era.
- Original Alpaca raw bytes ke liye user keys chahiye; engine-equivalent canonical data committed hai.
- SPY 1-minute option chains 2014–2025 raw parquet commit nahi kiye gaye kyunki source license `other`/research-only hai; source details `DATA_SOURCES.md` me hain.
