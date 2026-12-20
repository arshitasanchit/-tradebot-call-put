# BOT 2 — MASTER DATA MAP (exp441 lock-in; reset-proof inventory)

**Purpose:** agar sandbox reset ho jaye, is file se HAR dataset dobara nikal aayega. Har round me update.
**Rule:** bade data files repo me commit NAHI (sirf READMEs/results) — re-download hamesha is map se.

## 1-min OPTIONS PREMIUM (the 10y KING DAY stack)

| # | Dataset | Location (repo-relative) | Coverage | Size | Git | Source + re-download |
|---|---|---|---|---|---|---|
| 1 | Zenodo NIFTY options 1-min | `bot2/harness/data/zenodo_2017_2020/` | 2017-2020, per-strike TXT (2017:362, 2018:505, 2019:663, 2020:1607 files), ~3137 txt + zip | 2.8G | README only | Zenodo record **10899828** (free, keyless): `curl -L -o zen.zip "https://zenodo.org/records/10899828/files/Nifty%20Options%20Data.zip" (SAHI URL — purana wala 404 tha; zip 311MB, 4-level nested: outer->year->month->strike-txts; 2026-12-20 verified restore: 2741 txt + 2545 csv)` |
| 2 | Kaggle NIFTY+BANKNIFTY full chain 1-min | `bot2/harness/data/kaggle_2020_2024/` | Jan-2020→Oct-2024, dono indices, options+spot+fut, 7218 CSV, ALL months (2024:10) | 7.7G | README only | Kaggle `ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024`: token `~/.kaggle/access_token` se `kaggle datasets download ...` (zip bhi folder me rakha hai) |
| 3 | Dhan rolling ATM±10 1-min | `bot2/harness/data/dhan_rolling/` | Nov-2021→Apr-2026, NIFTY+SENSEX, 914+914 din (1828 gz), tars + rolling/*.json.gz | 1.3G | nothing | GitHub repo **Ved-Aghera-15/dhan-nifty-sensex-options-1min** release `data-v1` — 6 saal-tars `gh release download data-v1 --repo Ved-Aghera-15/dhan-nifty-sensex-options-1min --pattern "dhan_rolling_YYYY.tar"` (2026-12-20 verified restore) |
| 4 | BANKNIFTY full chain 1-min 2023 | `bot2/harness/data/india_options_2023/` | 2023, 12 monthly gz, 10.27M rows | 82M | **COMMITTED** | Drive id `1Vc-_sg_zQmda0aYk8kC0HmMauYbMeP2F` (raw 720MB); gz committed so no re-download |
| 5 | NIFTY+BANKNIFTY EOD options | `bot2/harness/data/india_eod_options/` | 2015-2026 poora, 288+ gz, 9.82M rows | 126M | **COMMITTED** | NSE bhavcopy keyless (script `exp428b_nse_bhavcopy.py`, browser UA + Referer, 1.2s delay) |

## PRICE 1-min (spot)

| # | Dataset | Location | Coverage | Size | Git |
|---|---|---|---|---|---|
| 6 | NIFTY+BANKNIFTY spot 1-min | `harness/data/india_1min/` | 2015-2026, 40 files (sandeepkapri file me dates **dd-mm-yyyy**!) | 188M | **COMMITTED** |
| 7 | Kaggle spot 1-min | `kaggle_2020_2024/*/nifty_spot`, `banknifty_spot` | 2020-2024 | (part of #2) | no |

| 12 | YouTube transcript VAULT | `harness/data/yt_transcripts/` | 1,672 transcripts (67M), options-heavy 230 | 67M | **COMMITTED** (sab 1672) |
| 13 | YT mining artifacts (exp441a/b) | `bot2/harness/data/yt_mining/` | 230-file index + 889 rule-sentences + top25/snips | <200K | **COMMITTED** |

## DERIVED / RESULTS

| # | Dataset | Location | Git |
|---|---|---|---|
| 8 | Expiry-day dataset (454 NIFTY + 478 BN din, gap/range/dip+premiums) | `bot2/harness/data/exp436_expiry_days/` (CSVs+json committed, `_cache/` nahi) | CSVs **COMMITTED** |
| 9 | exp437 day-level 10y results | `exp437_kingday_10y_results.json` | COMMITTED |
| 10 | exp438 premium backtest 2022-26 | `exp438_results.json` + `exp438_trades.csv` | COMMITTED |
| 11 | Expiry calendar 2026 | `exp435_expiry_calendar.json` | COMMITTED |

## FORMATS (bug-se-bachao)

- **Zenodo TXT:** `CE 10200,date(2018/03/13),time(09:16),O,H,L,C,volume` — per-strike file, path `extracted/csv/<year>/<Month>.../`
- **Kaggle CSV:** `date,time,symbol,open,high,low,close,oi,volume`; symbol `NIFTY08JUL2113200PE` = expiry 08Jul21 + strike 13200 + PE; file `nifty_options_01_01_2020.csv` (DD_MM_YYYY); spot/fut cols without oi/volume
- **Dhan rolling:** JSON.gz per index-day, series ATM±10 CE/PE, keys timestamp(strike)/close/strike/iv/oi — **ROLLING-ATM: fixed-strike path reconstruct karna zaroori (lesson #24)**
- **EOD:** pre-2024-07: `Ticker,...,CP`; post-2024-07: expiry ISO + OI=0, ATM = nearest-strike-to-spot-open
- **india_1min sandeepkapri:** dates dd-mm-yyyy

## 10y SACH MAP (premium-level testability)

- NIFTY 1-min: 2017-2026 (1+2+3) | BANKNIFTY 1-min: 2020-2026 (2+3+4) | SENSEX 1-min: 2021-2026 (3)
- EOD 2015-2026 sab (#5). Sirf 2015-16 1-min nahi hai (monthly era).
- KING DAY eras: 2017-Feb-2019 monthly (last-Thursday), Feb-2019→2024 NIFTY weekly **Thursday**, 2020-2024 BANKNIFTY weekly **Thursday**, 2025+ NIFTY weekly **Tuesday**, SENSEX weekly **Thursday** (Sep-2025 se).

## Secrets
- Kaggle token: `~/.kaggle/access_token` (KABHI repo me nahi). Angel One keys: aaye toh `/tmp` pattern only.

## NEW (exp468, 2026-12-20): STOCKS + CURRENCY options EOD
| # | Dataset | Location | Coverage | Size | Source (re-download) |
|---|---|---|---|---|---|
| 14 | 12-stock OPTIONS EOD chain | `bot2/harness/data/stocks_eod/` (12 year-gz) | 2015-01→2026-12-18, RELIANCE/HDFCBANK/TCS/INFY/ICICIBANK/SBIN/TATASTEEL/TATAMOTORS/AXISBANK/WIPRO/LT/KOTAKBANK, full strike chain | 87M gz (~7.4M rows) | NSE fo-bhavcopy (old + UDiFF) — exp468_fetch.py resume-safe |
| 15 | CURRENCY OPTIONS EOD (CDO) | `bot2/harness/data/currency_eod/` (3 year-gz) | 2024-07→2026-12-18, USDINR/EURINR/GBPINR/JPYINR + EURUSD/GBPUSD/USDJPY/USDJPY crosses | 36M gz | `https://nsearchives.nseindia.com/archives/cd/bhav/BhavCopy_NSE_CD_0_0_0_YYYYMMDD_F_0000.csv.zip` |
| 16 | Stock-option 1-min SAMPLE | `bot2/harness/data/kaggle_stocks_sample/` | HCLTECH CE 1 contract, Jan-2026, full 1-min | 0.5M | kaggle `djjain21/nse-bse-and-mcx-f-and-o-historical-data-1-min-and-tick` |
- **SACH**: currency 2024-07 se PEHLE kahin nahi (old-CD probe 0/168 zip). **MCX options = NO free data** (mcxindia.com Akamai 403; kaggle/github = futures-price only). Stocks/currency ka 1-min options FREE me nahi mila (sirf EOD) — breakout 1-min engine inpe possible NAHI, EOD expiry-studies possible.
- Manifest (resume/verify): `exp468_manifest.jsonl` (~3,900 entries, 0 err).

| 17 | STOCKS OPTIONS 1-MIN (HF trademarkk) | `bot2/harness/data/hf_stocks_1min/` (11 stocks, 321 parquet) | 2022→2026 monthly expiries, full 1-min chains OHLC+OI | 403M | **COMMITTED (exp469)** | HF `thetrademarkk/india-index-options-1m` → `stocks_options/{STOCK}/{expiry}.parquet` (resume fetcher exp469_fetch.py; TATAMOTORS folder absent). Wahan aur bhi: options/{NIFTY,BANKNIFTY,SENSEX} full chains + mcx futures (3 sym). Currency 1-min NAHI hai. |

## NEW (options-data import batch, 2026-12-20): NSE/BSE/MCX recovery
Raw parquet/CSV **commit NAHI** (bade; GitHub 100MB limit). Sirf ye map + chhote audit/manifest commit. Re-download niche source se.

| # | Dataset | Location | Coverage | Rows | Source (re-download) |
|---|---------|----------|----------|------|----------------------|
| 18 | NIFTY EOD options | `bot2/harness/data/rissin_nse_options/historical_daily/NIFTY/` | 2001-06-04→2026-06-29 | 8,443,334 / 6,184 din | HF `rissin/nse-options-intraday` |
| 19 | BANKNIFTY EOD options | `.../historical_daily/BANKNIFTY/` | 2005-06-10→2026-06-29 | 4,122,965 / 5,177 din | HF `rissin/nse-options-intraday` |
| 20 | SENSEX 1-min (Upstox) | `.../upstox_intraday/SENSEX/` | 2024-10→2026-07-16 | 63,956,178 | HF `rissin/nse-options-intraday` |
| 21 | NSE stock+index options EOD 2001-2020 | `bot2/harness/data/nse_fobhav_2000_2020/{optstk,optidx}/` (20+20 year-parquet) | 2001-06-04→2020-08-31 | 109,779,299 (439 OPTSTK + 17 OPTIDX sym) | Kaggle `tanay001/nseindia-futures-options-daily` (CC0); extract `/tmp/extract_nse_fobhav.py`; audit `nse_fobhav_2000_2020/audit.json` |
| 22 | NSE options EOD 2022 | `bot2/harness/data/nse_cmts_2022/` (optstk_2022 + optidx_2022) | 2022-02-01→2022-08-17 | 6,293,250 (201 stocks) + 738,972 idx | Kaggle `akshaypawar7/nse-daily-bhavcopy` (CC0) |
| 23 | NSE stock options EOD 2016 (Nifty-50 union) | `bot2/harness/data/nse_fo_filtered_2016/optstk_2016.parquet` | 2016-01-01→2016-08-09 | 1,032,825 (35 stocks) | Kaggle `darshshah1010/nifty50-f-and-o-historical-data-filtered` (CC0) |
| 24 | BSE index options EOD (SENSEX+BANKEX) | `bot2/harness/data/bse_index_options_2024_2026/` | 2024-01-02→2026-12-18 | 432,205 | BSE bhavcopy `https://www.bseindia.com/download/Bhavcopy/Derivative/BhavCopy_BSE_FO_0_0_0_YYYYMMDD_F_0000.CSV` (2023+ pehle HTML/404) |
| 25 | MCX crude-oil + natural-gas options 1-min | `bot2/harness/data/mcx_options_1min/{crudeoil,naturalgas}/` (40 CSV each) | 2026-09-16→2026-12-10 | ~827K rows each | GitHub `RIDHAMGSHETH/Intraday-tick-by-tick-data-storage` |
| 26 | FINNIFTY 1-min sample (opt+fut+spot) | `bot2/harness/data/index_options_samples/finnifty-options-futures-spot-1min/` | 2026-10-21 (1 din) | 10,439 opt | sample |

- **Quality flags**: nse_fobhav 30,716 rows (0.028%) NaT-date drop; NIFTY/BANKNIFTY EOD me Jan-1 rows; BSE `manifest.jsonl` me duplicate entries (parquet clean); MCX sirf crude+natgas (gold/silver options abhi bhi NO free source).
- **Correction to exp468 SACH**: MCX options bilkul "NO free data" nahi — crude-oil + natural-gas 1-min options mil gaye (#25), par gold/silver abhi bhi missing.
- Cached source zips: `/tmp/nse_daily_bhavcopy.zip`, `/tmp/nse_fobhav_2000_2020.zip`, `/tmp/nifty50_fo_filtered.zip`. BSE downloader: `/tmp/fetch_bse_options.py`.
