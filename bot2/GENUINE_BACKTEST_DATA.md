# Genuine Data for Backtesting — Indian Bot 2

Ye list un data sources ki hai jo research ke baad **genuine/real market data** ke liye mile hain. Har source ke coverage, granularity aur caveats likhe hain. Sirf real data, fantasy nahi.

## 1. Free public 1-minute options data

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

### `manishbaliii/nifty-options-data` — HuggingFace
- **Coverage:** NIFTY options **1-minute**, **2024-10-03 → 2026-09-22**
- **Fields:** timestamp (IST), trading_symbol, option_type (CE/PE), strike, OHLC, volume, OI, ~19.25M rows
- **Source note:** appears Upstox expired-options data; source/license card not documented, isliye 100% official claim nahi kar sakta.
- **Link:** https://huggingface.co/datasets/manishbaliii/nifty-options-data

## 2. Official free long-history data (EOD only)

### NSE F&O bhavcopy/archives
- **Coverage:** **2001 → present**, every futures/options contract
- **Granularity:** **EOD only** — 1-min entry/exit rules ke liye sufficient nahi
- **Status:** free, official exchange data

## 3. Free 1-minute spot/futures data (options nahi)

### `aeron7/nifty-banknifty-intraday-data` — GitHub
- **Coverage:** NIFTY/BANKNIFTY **1-minute spot + futures**, **2012+**
- **License:** MIT (README ke mutabik)
- **Note:** options data nahi hai; sirf spot/futures backtest ke liye.
- **Link:** https://github.com/aeron7/nifty-banknifty-intraday-data

### `nathamlan2020-create/nsedata` — GitHub
- **Coverage:** Nifty 50 index **1-minute from Zerodha Kite, 2015–2026** (2,916 trading days, ~1.09M candles); 33 Nifty 50 stocks **1-minute from Zerodha Kite, 2015–2026** (~1.08M candles each, no gaps, not split-adjusted)
- **Also:** daily NSE 500 stocks 2005–2026, all NSE mainboard stocks to 2026, US stocks 2000–2026
- **Caveats:** survivorship bias (delisted companies missing), Yahoo corporate-action issues possible; license not specified; **options data nahi hai**.
- **Link:** https://github.com/nathamlan2020-create/nsedata

## 4. Broker API — account required (keys/tokens yahan share mat karna)

### Angel One SmartAPI
- **Status:** free historical data with active Angel One account/API keys
- **Limitation:** **expired F&O contracts ka historical data available nahi** hai; current/live contracts ke liye hi use ho sakta hai.
- **Docs:** https://smartapi.angelone.in/docs/MarketData

## 5. Not fully genuine / strict proof ke liye avoid

- `thetrademarkk/india-index-options-1m` — **CC-BY-NC-4.0, educational use only**, partial coverage, as-is/no warranty.
- CloudTraderPro / ShoonyaTrader — **AS-IS, no warranty** samples; audit zaroori.
- OpenChart — direct API tests empty aaye; reliable confirm nahi hua.
- `djjain21/NSE-Futures-Options-F-O-Historical-Dataset-1minute-from-2015-2026` — claims authorized-vendor source 2015–2026, lekin **full access paid** hai; sirf sample free.
- `Optiondatashop/nifty-options-1min-historical-data` / `banknifty-options-1min-historical-data` — CC-BY-4.0 samples, sirf **1 din** ke liye; full packs paid.

## 6. Paid/institutional sources (budget allowed ho to)

- **NSE Data & Analytics** — official 1-minute snapshot/historical data, paid/licensed.
- `djjain21` dataset — claims authorized-market-data-vendor source, **2015–2026**, full access paid.
- `optionsdata.shop` / `expirydata.shop` — 1-minute options from **2020**, paid packs.

## Nishkarash

- **Free genuine-ish 1-min options data:** `artist-23/nifty-options-data` (NIFTY 2020–2025) + `rissin` (2024→2026) + `manishbaliii/nifty-options-data` (2024–2026).
- **Free official long history:** NSE **EOD bhavcopy** (EOD only).
- **10–20 years 1-min options data:** free public source nahi mila; **paid NSE/authorized vendor** zaroori.
