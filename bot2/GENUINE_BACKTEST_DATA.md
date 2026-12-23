# Genuine Data for Backtesting — Indian Bot 2

## Backtest ke liye use hone wala data

Ye wo data sources hain jo Bot 2 ke rules (breakout, swing, king day logic) test karne ke liye use honge.

### 1-min Options Data (breakout/swing rules ke liye)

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
- **Type:** Trade data (real trades)
- **Link:** https://zenodo.org/records/10899828

### 1-min Spot/Index Data (underlying prices ke liye)

#### `xxparthparekhxx/indian-stock-market-minute-data` — HuggingFace
- **Coverage:** Indian stocks **1-minute**, **969M rows**, **2008 → 2026**
- **Source:** NSE via Upstox
- **License:** **MIT**
- **Fields:** symbol, timestamp, OHLC, volume, OI
- **Link:** https://huggingface.co/datasets/xxparthparekhxx/indian-stock-market-minute-data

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
