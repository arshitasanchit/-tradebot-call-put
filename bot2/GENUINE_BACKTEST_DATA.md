# Genuine Data for Backtesting — Indian Bot 2

Ye list un data sources ki hai jo **verify hue hain** ya **official/licensed source** se aate hain. Har source ke coverage, granularity aur caveats likhe hain. Sirf real data, fantasy nahi.

## 1. Free public 1-minute options data (verify hue)

### `artist-23/nifty-options-data` — HuggingFace
- **Coverage:** NIFTY options **1-minute**, **2020-12-29 → 2025-12-26** (~5 years)
- **Strikes:** ATM±10, **WEEK + MONTH** expiries
- **Fields:** OHLC + IV + OI + spot, ~33.96M rows
- **Verification:** Official NSE bhavcopy cross-check (2020-12-29, NIFTY 14450 CE monthly) — open/high/low match hue; **last-bar anomaly** mila (dataset close 0.80 vs NSE close 1.05), isliye cleaning/validation zaroori.
- **Caveat:** source/license card nahi hai; third-party data, 100% official claim nahi kar sakta.
- **Link:** https://huggingface.co/datasets/artist-23/nifty-options-data

### `rissin/nse-options-intraday` — HuggingFace
- **Coverage:** 1-minute **NIFTY/BANKNIFTY/SENSEX**, **Oct 2024 → 2026** (BANKNIFTY from Mar 2024)
- **Source:** Upstox historical API for intraday + NSE F&O bhavcopy for daily
- **Daily coverage:** NIFTY 2001→, BANKNIFTY 2005→
- **Size:** ~2.3 GB, 62 Parquet files
- **Caveats:** license `other`; Upstox intraday rows mein `oi`/`settle_price` NaN; redistribute source providers' terms ke according.
- **Link:** https://huggingface.co/datasets/rissin/nse-options-intraday

## 2. Official free long-history data (EOD only)

### NSE F&O bhavcopy/archives
- **Coverage:** **2001 → present**, every futures/options contract
- **Granularity:** **EOD only** — 1-min entry/exit rules ke liye sufficient nahi
- **Status:** free, official exchange data
- **Download:** https://www.nseindia.com/reports-and-data

### `orgalpha/Datasets` — HuggingFace (NSE bhavcopy in Parquet!)
- **Source:** Official NSE F&O bhavcopy (daily settlement files)
- **Coverage:** **2001-06-04 → 2026-11-20**, 6,298 trading days, **181M rows**
- **Type:** Index options (NIFTY, BANKNIFTY) + all stock options
- **Format:** Parquet (one file per year) — easy to load with pandas
- **Columns:** date, symbol, instrument, expiry, strike, option_type, OHLC, settle, OI, chg_oi, contracts, turnover, underlying, lot_size
- **Access:** Public but requires accepting HF conditions (login needed)
- **Limitation:** EOD data only, no intraday
- **Link:** https://huggingface.co/datasets/orgalpha/Datasets

## 3. Free 1-minute spot/futures data (options nahi)

### `aeron7/nifty-banknifty-intraday-data` — GitHub
- **Coverage:** NIFTY/BANKNIFTY **1-minute spot + futures**, **2012+**
- **License:** MIT
- **Link:** https://github.com/aeron7/nifty-banknifty-intraday-data

### `ShabbirHasan1/NSE-Data` — GitHub
- **Coverage:** Nifty 50 stocks, Next 100 Mid-cap stocks, **9 Nifty indices** — **1-minute data 2017–2020**
- **Also:** Live tick data for Nifty 50 stocks + 12 indices
- **Source:** Collected via **Alice Blue API** (real broker data)
- **License:** GPL-3.0
- **Link:** https://github.com/ShabbirHasan1/NSE-Data
- **Note:** Sirf spot/index data, options nahi

## 4. Broker API — account required (keys/tokens yahan share mat karna)

Detailed comparison: https://indfolio.com/blog/nse-historical-data-free
Data quality guide: https://elitealgo.in/nse-historical-options-data/

| Broker | Cost | 1-min history | Expired F&O |
|--------|------|---------------|-------------|
| **Angel One SmartAPI** | Free | 2016→ | ❌ no endpoint |
| **Upstox API** | Free | Jan 2022→ | Sirf Plus (6 months) |
| **Fyers Standard** | Free | 1 year | Daily 2 years |
| **Fyers Prime** | ₹499/mo | 5+ years | Daily 7+ years |
| **Dhan Data APIs** | ₹499/mo | 5 years | ✅ ATM±10, 5 years, minute level |
| **Zerodha Kite** | ₹500/mo | Several years | Futures daily only |

### Angel One SmartAPI
- **Docs:** https://smartapi.angelone.in/docs/MarketData
- **Limit:** 30 days per request, 80 requests/minute

## 5. Not verified / strict proof ke liye avoid

- `manishbaliii/nifty-options-data` — source/license document nahi, unverified third-party data.
- `nathamlan2020-create/nsedata` — survivorship bias, license nahi, options data nahi.
- `thetrademarkk/india-index-options-1m` — **CC-BY-NC-4.0, educational use only**, partial coverage, as-is/no warranty.
- CloudTraderPro / ShoonyaTrader — **AS-IS, no warranty** samples; audit zaroori.
- OpenChart — direct API tests empty aaye; reliable confirm nahi hua.
- `djjain21/NSE-Futures-Options-F-O-Historical-Dataset-1minute-from-2015-2026` — claims authorized-vendor source 2015–2026, lekin **full access paid** hai; sirf sample free.
- `Optiondatashop/nifty-options-1min-historical-data` / `banknifty-options-1min-historical-data` — CC-BY-4.0 samples, sirf **1 din** ke liye; full packs paid.

## 6. Paid/institutional sources (budget allowed ho to)

- **NSE Data & Analytics** — official 1-minute snapshot/historical data, paid/licensed.
- **Dhan Data APIs** — ₹499/month, 5 years minute data, expired options ATM±10 with OI+IV.
- **Fyers Prime** — ₹499/month, 5+ years intraday, 7+ years expired F&O daily.
- **Zerodha Kite** — ₹500/month, several years history.
- **indianbroker.shop** — NIFTY options 1-min from 2020, Parquet/CSV, paid via UPI. Free sample (3 days) available.
- **`QuantDev-stack/OptionVault`** — 300+ GB, NSE Options 2018→ 1-min with OHLC+VOL+OI+Greeks, NSE Cash 2018→, MCX 2023→. Paid dataset.
- `djjain21` dataset — claims authorized-market-data-vendor source, **2015–2026**, full access paid.
- `optionsdata.shop` / `expirydata.shop` — 1-minute options from **2020**, paid packs.

## Nishkarash

- **Free verify hue 1-min options data:** `artist-23/nifty-options-data` (NIFTY 2020–2025, NSE cross-checked) + `rissin` (2024→2026, Upstox source).
- **Free official long history (EOD):** NSE **EOD bhavcopy** (2001→) — seedha download ya `orgalpha/Datasets` Parquet format mein.
- **Free 1-min spot/index:** `ShabbirHasan1/NSE-Data` (2017–2020, Alice Blue API, GPL-3.0) + `aeron7` (2012+, MIT).
- **Free broker API (1-min):** Angel One (2016→), Upstox (2022→) — account chahiye, expired options nahi.
- **10–20 years 1-min options data:** free public source nahi mila; **paid Dhan/Fyers/OptionVault/NSE vendor** zaroori.
