# BANKNIFTY OPTIONS 2023 — 1-year premium data (BOT 2 ka pehla options unlock)

- Source: AmaanSk01/Rule-Based-BankNifty-Options-Trading-Backtest (GitHub) -> Google Drive public file.
- RAW 720MB CSV: Drive id 1Vc-_sg_zQmda0aYk8kC0HmMauYbMeP2F (recovery: gdown "https://drive.google.com/uc?id=<id>").
- Repo me: 12 monthly gzip CSVs (10.27M rows total). Columns: Date,Ticker,Time,Open,High,Low,Close,CP.
- Ticker format: BANKNIFTY<STRIKE><CE|PE> (e.g. BANKNIFTY37000PE). Time ~09:15:59 = 1-min bars. Har strike, poora saal 2023.
- Ye Bot 2 ka optionsDX-moment hai — premium-level backtest ab possible. CAVEAT: 1 saal ka data (2023) — 2023 bull year bias; results scan-only.
