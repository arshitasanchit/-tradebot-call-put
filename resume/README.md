# Call-Put Resume

Is repository ka purpose current NIFTY expiry-day short-put work aur deep-OTM research screen ko ek self-contained resume bundle dena hai, taaki new session mein chats copy-paste karne ki zaroorat na pade.

## Rulebook & resume

- Pehle `AGENTS.md` (common rulebook), `STATE.json` (exact resume-point) aur `memory/README.md` padho.
- Naye rules `AGENTS.md` me add honge; har kaam ka detailed log `memory/YYYY-MM-DD/` me rahega.
- `CHECKPOINT.md` = diary, `RESTORE.md` = import/recovery ledger, `harness/data/` = staged evidence.
- `STRATEGY_REGISTER.md` = sab strategies ke tests, coverage, results, capital aur next steps ka central register.
- Bot-ready gate: minimum 2 instruments (preferably 4) par same/consistent result, actual lot/margin/loss-buffer calculation aur strategy finalization ke baad hi bot banana; abhi bot NOT READY hai.

## Repositories

- Ye repository: `arshitasanchit/Call-put-resume-` — current resume bundle aur backtest artifacts.
- Purani repository: `arshitasanchit/-tradebot-call-put` — bot code aur raw packaged datasets (~13.3 GB).
- Plan: jab ye repository complete ho jaye, tab kaam `-tradebot-call-put` mein proper branch + pull request ke through merge/copy kiya jaye. Direct `main`/`master` push nahi karna.

## Start yahan se

1. `STRATEGY.md` — exact expiry-put rules, assumptions, lot sizes.
2. `backtest/RESULTS.md` — verified 2020–2024 aggregate results aur conclusion.
3. `backtest/README.md` — scripts, data restore aur rerun instructions.
4. `backtest/options_lab/RESULTS.md` — candidate #1 exact backtest 2017–2026 with coverage and holdout.
5. `chats/` — dono original chat transcripts, secret-scan ke baad.
6. `backtest/psar/RESULTS.md` — candidate #5 PSAR bounded rerun, year-wise results, capital guidance aur data-coverage limitations.
7. `backtest/deep_otm/RESULTS.md` — deep-OTM research screen, candidates #6–#11, recomputed logs, claim audit aur rejected sources.

## Current verified snapshot

- 2020–2024 baseline: **249 trades**, **228 wins / 21 losses**, **91.57% WR**, net **+₹47,286.25**, chronological max drawdown **₹13,390**, worst trade **−₹11,402.50**.
- 15:00 exit: **224 wins / 25 losses**, **89.96% WR**, net **+₹43,538.75**, max DD **₹12,435**.
- 5× premium stop: **214 wins / 35 losses**, **85.94% WR**, net **+₹42,326.25**, max DD **₹11,017.50**.
- Conclusion: koi universal stop-loss nahi mila. Position sizing drawdown reduce karne ka cleanest way hai bina win rate change kiye.
- Deep-OTM screen (2026-12-24): koi verified high-WR deep-OTM buying candidate nahi mila. #6 negative expectancy, #7 high drawdown/classification uncertain, #8 negative US-stock rerun with 67.6409% skip rate, #9 selected-session claim not proof, #10/#11 not deep OTM and negative. Bot remains `NOT_READY_NOT_APPROVED`.

## Data policy

- Raw multi-GB NIFTY/EOD datasets is repository mein duplicate nahi kiye gaye. Raw NIFTY packaged data purani repository mein remain karta hai.
- Chhoti expiry-day PE settlement CSVs `backtest/data/settlements/` mein include hain.
- Chat transcripts `chats/` mein include hain. Secret scan mein sirf placeholders (`YOUR_API_KEY`, `<access token>`, etc.) mile; koi actual credential include nahi kiya.

## Safety / honesty

- Current backtest zero transaction costs ka model hai with explicit settlement assumptions.
- Results small-sample / in-sample hain; guaranteed profit, 100% win rate, ya proven live performance ka claim nahi hai.
- Missing required data fail closed hona chahiye. L2 snapshots, aggressor-side flow, news sentiment, premiums, lot sizes ya timestamps invent mat karna.
- API keys, tokens, cookies, passwords, private keys ya any secrets chat/files/commits/PRs mein mat rakhna.
