# Genuine Data for Backtesting — Indian Bot 2

Sab sources ko teen categories mein divide kiya gaya hai:

---

## 100% GENUINE — License + clear source, backtest ke liye safe

### 1-min Spot/Index Data

#### `xxparthparekhxx/indian-stock-market-minute-data` — HuggingFace
- **Coverage:** Indian stocks **1-minute**, **969M rows**, **2008 → 2026**
- **Source:** NSE via Upstox
- **License:** **MIT**
- **Link:** https://huggingface.co/datasets/xxparthparekhxx/indian-stock-market-minute-data

#### `sandeepkapri/BankNifty-Data` — GitHub
- **Coverage:** BANKNIFTY **1-minute**, **2015-01-09 → 2026-04-22**
- **Also:** 15m, 1h, 1d intervals
- **License:** See LICENSE file
- **Link:** https://github.com/sandeepkapri/BankNifty-Data

#### `olo-founder/olo-ai-training-data-nse-min-candle` — GitHub
- **Coverage:** NSE stocks + indices **1-minute OHLCV**, **Nov 2024 → Aug 2026**
- **Format:** Daily CSV in ZIP, 419 archives, ~2.55 GB
- **License:** See LICENSE file
- **Link:** https://github.com/olo-founder/olo-ai-training-data-nse-min-candle

#### `ShabbirHasan1/NSE-Data` — GitHub
- **Coverage:** Nifty 50 stocks, 9 Nifty indices — **1-minute 2017–2020**
- **Source:** Alice Blue API
- **License:** GPL-3.0
- **Link:** https://github.com/ShabbirHasan1/NSE-Data

#### `aeron7/nifty-banknifty-intraday-data` — GitHub
- **Coverage:** NIFTY/BANKNIFTY **1-minute spot + futures**, **2012+**
- **License:** MIT
- **Link:** https://github.com/aeron7/nifty-banknifty-intraday-data

#### Kaggle: `shreyashautomation/nifty50-1min-data`
- **Coverage:** Nifty 50 stocks **1-minute OHLCV**, **2021–2026** (5 years)
- **License:** **MIT**
- **Format:** Per-stock CSV files
- **Link:** https://www.kaggle.com/datasets/shreyashautomation/nifty50-1min-data

#### Kaggle: `adityaghuse/nifty-1-minute-data`
- **Coverage:** Nifty 50 index **1-minute**, **March 2017 – May 2022**
- **Link:** https://www.kaggle.com/datasets/adityaghuse/nifty-1-minute-data-from-mar-2017-to-may-2022

#### Kaggle: `nishanthsalian/indian-stock-index-1minute-data-2008-2020`
- **Coverage:** NIFTY (2008→) + BANKNIFTY (2010→) **1-minute OHLC**, **2008–2020**
- **Source:** tradingtuitions.com
- **License:** CC BY-NC-SA 4.0 (non-commercial)
- **Caveat:** 2015 BANKNIFTY mein interpolation ki gayi hai
- **Link:** https://www.kaggle.com/datasets/nishanthsalian/indian-stock-index-1minute-data-2008-2020

### EOD Options Data (daily only)

#### NSE F&O bhavcopy/archives
- **Coverage:** 2001 → present, every contract
- **Granularity:** EOD only
- **Download:** https://www.nseindia.com/reports-and-data

#### `orgalpha/Datasets` — HuggingFace
- **Source:** Official NSE F&O bhavcopy in Parquet
- **Coverage:** 2001 → 2026, 181M rows
- **Link:** https://huggingface.co/datasets/orgalpha/Datasets

---

## PARTIALLY GENUINE — Verify karke use karo

### 1-min Options Data

#### `Pavan2pk/nse-options-intraday` — HuggingFace
- **Coverage:** **259M rows**, **2001 → 2026**
- **Instruments:** NIFTY, BANKNIFTY, SENSEX options
- **Sources:** upstox_expired, nse_bhavcopy, kotak_live
- **Issue:** Mixed EOD + 1min granularity
- **Link:** https://huggingface.co/datasets/Pavan2pk/nse-options-intraday

#### `artist-23/nifty-options-data` — HuggingFace
- **Coverage:** NIFTY options **1-minute**, **2020 → 2025**
- **Issue:** Last-bar anomaly mila (NSE cross-check mein)
- **Link:** https://huggingface.co/datasets/artist-23/nifty-options-data

#### `rissin/nse-options-intraday` — HuggingFace
- **Coverage:** 1-min **NIFTY/BANKNIFTY/SENSEX**, **2024 → 2026**
- **Issue:** License "other"
- **Link:** https://huggingface.co/datasets/rissin/nse-options-intraday

#### `Ved-Aghera-15/dhan-nifty-sensex-options-1min` — GitHub
- **Coverage:** NIFTY + SENSEX options **1-min**, **2021 → 2026**
- **Source:** DhanHQ API
- **Issue:** "No warranty", gaps ho sakte hain
- **Link:** https://github.com/Ved-Aghera-15/dhan-nifty-sensex-options-1min

#### MarketCalls: NSE F&O Dump 2001–2010
- **Coverage:** NSE F&O, **2001–2010**
- **Source:** OpenAlgo creator
- **Issue:** Granularity verify karni padegi
- **Link:** https://www.marketcalls.in/database/backtesters-download-nse-futures-options-historical-data-dump-for-2001-2010.html

#### Kaggle: `vivek603/stock-market-data`
- **Coverage:** BANKNIFTY options, **2021 → present**
- **Issue:** Provenance unknown
- **Link:** https://www.kaggle.com/datasets/vivek603/stock-market-data

#### `debaonline4u/NSE-Data` — GitHub
- **Coverage:** Nifty 50 + NSE Next 50 stocks/indices, **1-min to daily**, 6.5 GB
- **Format:** Google Drive link
- **Issue:** Provenance unclear ("I found this data in the drive")
- **Link:** https://github.com/debaonline4u/NSE-Data

#### Kaggle: `darshshah1010/nifty50-f-and-o-historical-data-filtered`
- **Coverage:** Nifty50 stocks F&O (FUTSTK + OPTSTK), **2015–2025**
- **Granularity:** EOD (daily OHLCV + OI)
- **Issue:** EOD only, 1-min nahi
- **Link:** https://www.kaggle.com/datasets/darshshah1010/nifty50-f-and-o-historical-data-filtered

#### Kaggle: `debashis74017/nifty-50-minute-data`
- **Coverage:** Nifty 50 index **1-minute**, **2015–2026**
- **Issue:** "Collected from internet and google drive, I don't own these datasets"
- **Link:** https://www.kaggle.com/datasets/debashis74017/nifty-50-minute-data

#### Kaggle: `debashis74017/nifty-bank-minute-data`
- **Coverage:** Nifty Bank index **1-minute**, **2015–2022**
- **Issue:** Same uploader, provenance questionable
- **Link:** https://www.kaggle.com/datasets/debashis74017/nifty-bank-minute-data

#### `SantoshSrinivas79/NSE-FNO-Data-bank` — GitHub
- **Coverage:** Validated NSE F&O bhavcopy, SQLite database
- **Issue:** Bhavcopy = EOD, 1-min nahi
- **Link:** https://github.com/SantoshSrinivas79/NSE-FNO-Data-bank

#### Kaggle: `debashis74017/stock-market-data-nifty-50-stocks-1-min-data`
- **Coverage:** Nifty 100 stocks **1-minute** + 55 technical indicators
- **Issue:** "Collected from internet, I don't own these datasets"
- **Link:** https://www.kaggle.com/datasets/debashis74017/stock-market-data-nifty-50-stocks-1-min-data

---

## NOT GENUINE — Avoid for strict backtest

| Source | Issue |
|--------|-------|
| **Zenodo 2017-2020** | Page verify nahi hua |
| **TradeCatcher** | Khud mana ki errors ho sakte hain |
| `manishbaliii/nifty-options-data` | No license/source |
| `nathamlan2020-create/nsedata` | Survivorship bias |
| `thetrademarkk/india-index-options-1m` | CC-BY-NC-4.0, educational only |
| `djjain21/...` | Paid, sample free |
| `Optiondatashop/...` | 1 day sample only |

---

## Info Only — Reference ke liye

### Broker APIs (account chahiye)

| Broker | Cost | 1-min history | Expired F&O |
|--------|------|---------------|-------------|
| Angel One | Free | 2016→ | ❌ |
| **Upstox** | Free | Jan 2022→ | ✅ **Official API: expired contracts + 1-min candles** |
| Fyers Standard | Free | 1 year | Daily 2 years |
| Dhan | ₹499/mo | 5 years | ✅ ATM±10 |
| Zerodha | ₹500/mo | Several years | Futures daily |

**Upstox Expired Instruments API:** https://upstox.com/developer/api-documentation/expired-instruments/
- Get expired option contracts
- Get expired historical candle data (1-min, 30-min, daily)

### Paid Sources
- **Dhan Data APIs** — ₹499/month
- **QuantDev-stack/OptionVault** — 300+ GB, 2018→
- **indianbroker.shop** — from 2020
- **NSE Data & Analytics** — official, paid

### Other References
- `tejhq/indian-markets` — survivorship-bias-free universe
- `sajal101agrawal/nse-options-last-5-years` — 5 years options with IV
- `niftytrader.in` — past option chain data
- **unfluke.in** — 1-min candles since 2023, free tier available, paid plans

### Guides
- Data quality: https://elitealgo.in/nse-historical-options-data/
- Broker comparison: https://indfolio.com/blog/nse-historical-data-free
