# Central strategy register created

Date: 2026-12-24

## What changed

- Created root `STRATEGY_REGISTER.md` as the single durable index for all five strategy candidates.
- Each entry records source, test type, exact data coverage, headline results, capital assumptions, limitations, evidence path and next action.
- Added an ongoing registration rule to `AGENTS.md`: every new strategy/backtest/variant/holdout/data validation must update the register, memory and resume state; old variants must not be overwritten by only the best result.
- Added the register to session-start order, storage layers, round-close checklist, root README and backtest guide.

## Registered candidates

1. options-lab expiry-put — independent reimplementation and holdout; 92.54% rupee WR, +₹83,709.49, max DD ₹17,298.38; regime/data limitations retained.
2. expiry-morning-range-condor — independent raw/filled OI variants and original comparison; filled 81.25% WR, +₹28,431.88; missing sessions and OI assumptions retained.
3. weekly-atr-band-strangle — bounded independent rerun through 2024-10-31; 82.39% WR, +₹42,358.38; full period remains data-blocked.
4. Nifty-Algo-Engine TPMR — unchanged-source exact rerun; 153 trades, 72.55% WR, +₹393,882.32/lot; actual execution margin/basis/rollover not modelled.
5. PSAR always-in-futures — bounded aligned/raw available-bar variants; primary 39.28% WR, +₹246,233.09; partial sessions and timestamp sensitivity retained.

## Capital register

The register also records the ₹20,000 answer: none of the five standard one-lot strategies is suitable for live deployment with only ₹20,000 under the current margin/risk assumptions. Paper trading or a separately researched smaller instrument would be a different test.

## Resume point

Use `STRATEGY_REGISTER.md` as the central index for future strategy work. Candidate #5 full-period F1 data remains the next external data blocker; no live-trading proof is claimed.

## Delivery verification

- PR #1: `arshitasanchit/Call-put-resume-`, branch `vibe/rulebook-72a178`, commit `4ce2c08169242c699f872fb5ccf920bbde7279c2` — https://github.com/arshitasanchit/Call-put-resume-/pull/1
- PR #17: `arshitasanchit/-tradebot-call-put`, branch `vibe/resume-bundle-72a178`, commit `4ab0da6b29c38f93ccae0cf30040acd657fc4f89` — https://github.com/arshitasanchit/-tradebot-call-put/pull/17
- All 10 register/rulebook files were fetched from both remote branches and matched local bytes exactly.
