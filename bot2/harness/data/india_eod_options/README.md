# NIFTY + BANKNIFTY EOD OPTIONS HISTORY 2015-2026 (BOT 2 ka 10y+ unlock)

- Source: NSE F&O bhavcopy archives, KEYLESS (jugaad: browser UA + Referer header, 1.2s delay).
  - Old format: archives.nseindia.com/content/historical/DERIVATIVES/YYYY/MON/foDDMONYYYYbhav.csv.zip (2015→mid-2024)
  - UDiFF: archives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_YYYYMMDD_F_0000.csv.zip (Jul-2024+)
- Raw re-downloadable FOREVER (NSE archives permanent) — recovery script: bot2/harness/exp428b_nse_bhavcopy.py (resume-safe, per-worker progress).
- Schema: date,symbol,expiry,strike,cp,open,high,low,close,settle,oi,contracts (OPTIDX-only, NIFTY+BANKNIFTY).
- 2,248 trading days, ~9.82M contract-day rows, 126MB gz (288 files).
- NOTE: EOD granularity (daily OHLC per contract) — intraday premium ke liye 2023 wala 1-min dataset (india_options_2023/) hai.
