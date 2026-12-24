# JOURNEY.md — BASELINE NUMBERS + JOURNEY

## Historical Bot-1 reference (purani repo se)

- **22t +5,731.07 / 77.3% / −17.19**
- **10y reference +9,093.68**
- **Bakes: 38**

Ye numbers historical bot-1 reference hain, expiry-put backtest baseline NAHI. Purani detailed history: `arshitasanchit/-tradebot-call-put` ke `JOURNEY.md` / `CHECKPOINT.md`.

## Current expiry-put baseline (2020–2024, zero costs)

- **249 trades, 228 wins / 21 losses, 91.57% WR**
- **Net +₹47,286.25**
- **Max drawdown ₹13,390 (chronological)**
- **Worst trade −₹11,402.50**

Position sizing reference:

- 0.50× → net **+₹23,643.13**, max DD **₹6,695**
- 0.25× → net **+₹11,821.56**, max DD **₹3,347.50**

Full tables: `backtest/RESULTS.md`. Session evidence: `memory/2026-12-24/expiry-put-resume-bundle.md`.

## Options-lab exact backtest (2026-12-24)

- **2020–2026 rupee: 335 trades, 92.54% WR, net +₹83,709.49, max DD ₹17,298.38**.
- **2017–2026 index points: 369 trades, 92.95% WR, net +1,607.87 points**.
- Last-30 rupee holdout: **86.67% WR, net +₹5,366.92**; 2022 net negative aur 2026 holdout degraded = regime-dependent.
- Detailed results: `backtest/options_lab/RESULTS.md`.
