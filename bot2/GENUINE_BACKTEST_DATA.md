# Genuine Data for Backtesting — Indian Bot 2

## Backtest ke liye use hone wala data

Ye wo data sources hain jo Bot 2 ke rules (breakout, swing, king day logic) test karne ke liye use honge.

### 1-min Options Data (breakout/swing rules ke liye)

#### `Pavan2pk/nse-options-intraday` — HuggingFace ⭐
- **Coverage:** **259M rows**, **2001-06-04 → 2026-07-21**
- **Instruments:** NIFTY, BANKNIFTY, SENSEX options (CE/PE)
- **Fields:** date, timestamp, underlying, expiry, strike, option_type, OHLC, volume, OI, settle_price, source, granularity
- **Sources:** upstox_expired, nse_bhavcopy, kotak_live
- **Granularity:** 1min + 1d (purana data EOD ho sakta hai)
- **Link:** https://huggingface.co/datasets/Pavan2pk/nse-options-intraday

#### `artist-23/nifty-options-data` — HuggingFace
- **Coverage:** NIFTY options **1-minute**, **2020-12-29 → 2025-12-26**
- **Instruments:** NIFTY CE/PE, ATM±10 strikes, WEEK + MONTH expiries
- **Fields:** OHLC + IV + OI + spot, ~33.96M rows
- **Verification:** NSE bhavcopy se cross-checked (last-bar anomaly ke saath)
- **Link:** https://huggingface.co/datasets/artist-23/nifty-options-data

#### `rissin/nse-options-intraday` — HuggingFace
- **Coverage:** 1-minute **NIFTY/BANKNIFTY/SENSEX**, **Oct 2024 → 2026**
- **Instruments:** NIFTY, BANKNIFTY, SENSEX options
- **Source:** Upstox historical API + NSE bhavcopy
- **Link:** https://huggingface.co/datasets/rissin/nse-options-intraday

#### `Ved-Aghera-15/dhan-nifty-sensex-options-1min` — GitHub
- **Coverage:** NIFTY + SENSEX options **1-minute**, **Nov 2021 → Nov 2026**
- **Source:** DhanHQ Data API (expired options + live capture)
- **Verification:** SHA256SUMS provided
- **Caveat:** "No warranty", data may contain gaps — verify before use
- **Link:** https://github.com/Ved-Aghera-15/dhan-nifty-sensex-options-1min

#### Zenodo: Nifty spot, futures and options 1-minute 2017–2020
- **Coverage:** Nifty spot + futures + **options**, **1-minute, 2017–2020**
- **Type:** Trade data (real trades), 311.9 MB zip
- **Link:** https://zenodo.org/records/10899828

#### Kaggle: `vivek603/stock-market-data` — BANKNIFTY Options
- **Coverage:** BANKNIFTY options, **March 2021 → present**
- **Format:** CSV
- **Fields:** Ticker, Date, Time, OHLC, Volume, OI
- **Link:** https://www.kaggle.com/datasets/vivek603/stock-market-data

#### MarketCalls: NSE F&O Data Dump 2001–2010
- **Coverage:** NSE F&O (futures + options), **2001–2010**
- **Files:** NIFTY_FNO_2001-2010.db (65.6 MB), yearly zips 2001-2009
- **Source:** Rajandran R (OpenAlgo creator)
- **Link:** https://www.marketcalls.in/database/backtesters-download-nse-futures-options-historical-data-dump-for-2001-2010.html
- **Note:** Granularity verify karni padegi

#### TradeCatcher: Free NIFTY/BANKNIFTY Weekly Options
- **Coverage:** NIFTY + BANKNIFTY weekly options (2013+)
- **Type:** Trading terminal se extracted, manual backtest ke liye
- **Caveat:** Data mein small errors ho sakte hain, expiry-wise cleaning zaroori
- **Link:** https://tradecatcher.blogspot.com/p/options-ieod.html

### 1-min Spot/Index Data (underlying prices ke liye)

#### `xxparthparekhxx/indian-stock-market-minute-data` — HuggingFace
- **Coverage:** Indian stocks **1-minute**, **969M rows**, **2008 → 2026**
- **Source:** NSE via Upstox
- **License:** **MIT**
- **Fields:** symbol, timestamp, OHLC, volume, OI
- **Link:** https://huggingface.co/datasets/xxparthparekhxx/indian-stock-market-minute-data

#### `sandeepkapri/BankNifty-Data` — GitHub
- **Coverage:** BANKNIFTY **1-minute**, **2015-01-09 → 2026-04-22**
- **Also:** 15m, 1h, 1d intervals
- **License:** See LICENSE file
- **Link:** https://github.com/sandeepkapri/BankNifty-Data

#### `olo-founder/olo-ai-training-data-nse-min-candle` — GitHub
- **Coverage:** NSE stocks + indices **1-minute OHLCV**, **Nov 2024 → Aug 2026**
- **Format:** Daily CSV in ZIP archives, 419 archives, ~2.55 GB
- **License:** See LICENSE file
- **Link:** https://github.com/olo-founder/olo-ai-training-data-nse-min-candle

#### `ShabbirHasan1/NSE-Data` — GitHub
- **Coverage:** Nifty 50 stocks, 9 Nifty indices — **1-minute 2017–2020**
- **Source:** Alice Blue API (real broker data)
- **License:** GPL-3.0
- **Link:** https://github.com/ShabbirHasan1/NSE-Data

#### `aeron7/nifty-banknifty-intraday-data` — GitHub
- **Coverage:** NIFTY/BANKNIFTY **1-minute spot + futures**, **2012+**
- **License:** MIT
- **Link:** https://github.com/aeron7/nifty-banknifty-intraday-data

---

## Info Only — Backtest mein directly use nahi, reference ke liye

### Official EOD Data (daily, 1-min rules ke liye sufficient nahi)

#### NSE F&O bhavcopy/archives
- **Coverage:** 2001 → present, every contract
- **Granularity:** EOD only
- **Download:** https://www.nseindia.com/reports-and-data

#### `orgalpha/Datasets` — HuggingFace
- **Source:** Official NSE F&O bhavcopy in Parquet format
- **Coverage:** 2001 → 2026, 181M rows
- **Type:** Index + stock options, EOD
- **Link:** https://huggingface.co/datasets/orgalpha/Datasets

#### `tejhq/indian-markets` — HuggingFace
- **Coverage:** NSE + BSE stocks, survivorship-bias-free universe
- **Includes:** Corporate actions, back-adjusted prices, symbol history
- **Link:** https://huggingface.co/datasets/tejhq/indian-markets

#### `sajal101agrawal/nse-options-last-5-years` — GitHub
- **Coverage:** 5 years NSE options with IV, RV, earnings dates, 60M+ contract rows
- **Includes:** bhavcopy, backtest scripts, self-hosted option chain DB
- **Link:** https://github.com/sajal101agrawal/nse-options-last-5-years

#### niftytrader.in — NSE Option Historical Data
- **Coverage:** Past option chain with strike-wise OI, volume, IV, LTP, bid-ask
- **Instruments:** Nifty 50, Bank Nifty, FinNifty, MidCap Select, all F&O stocks
- **Access:** Sign-in required for live data (demo visible)
- **Link:** https://www.niftytrader.in/nse-option-historical-data

### Broker APIs (account chahiye, keys yahan share mat karna)

| Broker | Cost | 1-min history | Expired F&O |
|--------|------|---------------|-------------|
| Angel One SmartAPI | Free | 2016→ | ❌ |
| Upstox API | Free | Jan 2022→ | Plus (6 months) |
| Fyers Standard | Free | 1 year | Daily 2 years |
| Dhan Data APIs | ₹499/mo | 5 years | ✅ ATM±10 |
| Zerodha Kite | ₹500/mo | Several years | Futures daily |

Comparison: https://indfolio.com/blog/nse-historical-data-free

### Paid Sources (budget ho to)

- **Dhan Data APIs** — ₹499/month, 5 years minute data, expired options ATM±10
- **QuantDev-stack/OptionVault** — 300+ GB, NSE Options 2018→ 1-min with Greeks
- **indianbroker.shop** — NIFTY options 1-min from 2020, paid
- **NSE Data & Analytics** — official, paid
- `optionsdata.shop` / `expirydata.shop` — 1-min options from 2020, paid

### Not Verified — Avoid for strict backtest

- `manishbaliii/nifty-options-data` — no license/source proof
- `nathamlan2020-create/nsedata` — survivorship bias
- `thetrademarkk/india-index-options-1m` — CC-BY-NC-4.0, educational only
- `djjain21/...` — paid, sample free
- `Optiondatashop/...` — 1 day sample only

### Guides

- Data quality checklist: https://elitealgo.in/nse-historical-options-data/
- Broker comparison: https://indfolio.com/blog/nse-historical-data-free
