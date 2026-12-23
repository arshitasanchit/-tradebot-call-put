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

## 3. Free 1-minute spot/futures data (options nahi)

### `aeron7/nifty-banknifty-intraday-data` — GitHub
- **Coverage:** NIFTY/BANKNIFTY **1-minute spot + futures**, **2012+**
- **License:** MIT (README ke mutabik)
- **Note:** options data nahi hai; sirf spot/futures backtest ke liye.
- **Link:** https://github.com/aeron7/nifty-banknifty-intraday-data

## 4. Broker API — account required (keys/tokens yahan share mat karna)

### Angel One SmartAPI
- **Status:** free historical data with active Angel One account/API keys
- **Limitation:** **expired F&O contracts ka historical data available nahi** hai; current/live contracts ke liye hi use ho sakta hai.
- **Docs:** https://smartapi.angelone.in/docs/MarketData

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
- `djjain21` dataset — claims authorized-market-data-vendor source, **2015–2026**, full access paid.
- `optionsdata.shop` / `expirydata.shop` — 1-minute options from **2020**, paid packs.

## Nishkarash

- **Free verify hue 1-min options data:** `artist-23/nifty-options-data` (NIFTY 2020–2025, NSE cross-checked) + `rissin` (2024→2026, Upstox source).
- **Free official long history:** NSE **EOD bhavcopy** (EOD only).
- **10–20 years 1-min options data:** free public source nahi mila; **paid NSE/authorized vendor** zaroori.
