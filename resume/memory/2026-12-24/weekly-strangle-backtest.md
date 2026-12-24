# Candidate #3 weekly ATR-band strangle — 2026-12-24

## Resume-point

- Completed independent bounded rerun for `2021-10-01` through `2024-10-31`.
- Next shortlist candidate: #4 `Nifty-Algo-Engine — TPMR`; #5 `psar-always-in-futures` also remains shortlist only.
- Full #3 period through `2026-09-30` is not complete because genuine NIFTY F1 futures after `2024-10-31` are missing.

## Work done

- Read source `backtest.py`, `strategy.json`, `costs.py`, and original 241-trade log.
- Restored Kaggle `nifty_fut` package through 2024-10-31 and verified `part_000.tar` SHA256 `aae26047bbf9cd792a79612f3e5996064b3075228d0b26af727a6bee99276879`.
- Applied the source futures session filter `09:15 <= time < 15:30`; this made the restored ATR closely track the original ATR.
- Downloaded 179 HF `options/NIFTY/<expiry>.parquet` files with SHA256 verification; downloaded `index/NIFTY.parquet` for entry spot.
- Found and decoded public HF `average-developer/stocks-INDIAVIX-1D-candles` daily OHLC files. Checked the decoded series against NSE-derived Kaggle VIX data. It is an independent daily series, not the original intraday lake VIX.
- Implemented exact source rules: first session after previous actual expiry, 11:15 entry, five-week Wilder ATR, 1.25 ATR bands, parity-forward ATM, Black-76 delta floor 0.05, VIX >30 skip, 2.5x/3.0x high-based stops, expiry walk, and source costs.
- Initial leg-mapping bug was found in a test run and fixed. A three-week test then matched original strikes, entry/exit prices, and net P&L exactly. The failed test output was discarded.
- Full run: 160 scheduled weeks, 159 trades, one fail-closed VIX skip on `2022-02-25` (previous VIX 31.98 > 30).

## Results

- Independent: **159 trades; 131 wins / 28 losses; 82.39% WR; net +₹42,358.38; mean ₹266.40; median ₹516.88; worst −₹3,716.25; max DD ₹4,107.50; profit factor 1.9668**.
- Costs: gross ₹59,466.87; slippage ₹1,908.00; brokerage ₹15,009.60; taxes ₹190.89.
- Exit mix: 131 expiry; 23 stop 2.5x; 5 stop 3x. Zero estimated expiry exits.
- Year-wise net / WR: 2021 +₹2,793.00 / 76.92% (13 trades); 2022 +₹18,075.70 / 84.31% (51); 2023 +₹8,251.78 / 80.77% (52); 2024 through October +₹13,237.90 / 83.72% (43).
- Original full log: **241 trades; 195/46; 80.91% WR; +₹39,348.16; max DD ₹29,102.44; worst −₹19,206.64**.
- Original same-period subset: 159 trades; 131/28; 82.39% WR; +₹36,570.08; max DD ₹7,766.41.
- Common 156 dates: both 82.69% WR; independent +₹41,839.77 versus original +₹36,893.69; difference +₹4,946.08. 120/156 common-date net P&Ls match exactly.
- Independent-only dates: `2021-11-01`, `2021-12-31`, `2023-06-30`. Original-only dates: `2021-10-29`, `2022-01-03`, `2023-06-28`.

## Data limitations / honesty

- No full 2021–2026 claim and no live-trading proof.
- HF option files matched sampled original entry prices and parity forward exactly, but some chains have missing strikes or different prints; these can change delta-floor decisions.
- Independent VIX differences change some stop multipliers. Futures ATR differences also change some strikes.
- No missing futures, VIX, strikes, or prices were fabricated. Later periods remain fail-closed.

## Instrument and capital

- NIFTY 50 weekly index options; two short legs CE and PE, no wings; fixed backtest qty 65.
- Source `strategy.json` approximate full option-selling margin: ₹1,40,000 per lot at NIFTY ~25,000. Source Config constants ₹75,000 pre-2025 / ₹120,000 in 2025 were not used in original P&L.
- ₹5,000–₹15,000 cannot trade one lot under these assumptions; practical capital needs margin plus buffer.

## Verification and delivery

- `python3 backtest/weekly_strangle/aggregate_results.py` passed: `VERIFIED: stored summaries, skips, and common-date metrics match`.
- Bundle: `backtest/weekly_strangle/`; staged evidence: `harness/data/weekly_strangle_comparison.json`.
- Delivery is through existing PR #1 (`arshitasanchit/Call-put-resume-`) and PR #17 (`arshitasanchit/-tradebot-call-put`), using the established unsigned GitHub API commit route because local signing is broken.
- PR #17 CI monitoring was not assumed approved; check only after user agreement.
