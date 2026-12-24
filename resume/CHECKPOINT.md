# CHECKPOINT.md — PROJECT DIARY

Scope: `arshitasanchit/Call-put-resume-`. Bot-1 ki purani detailed history purani repo `arshitasanchit/-tradebot-call-put` ke `CHECKPOINT.md` me rahegi; ye file is resume repo ka current diary hai.

## 2026-12-24 — Resume bundle + common rulebook

- Dono Google Docs chats fully read kiye; transcripts secret-scan ke baad `chats/` me durable kiye.
- Expiry-day NIFTY short-put backtest 2020–2024 reproduce kiya: scripts `backtest/`, per-trade results `backtest/results/`, staged evidence `harness/data/`.
- Aggregate baseline: **249 trades, 228 wins / 21 losses, 91.57% WR, net +₹47,286.25, max DD ₹13,390, worst trade −₹11,402.50**. Zero transaction costs; chronological drawdown.
- Variants: 15:00 exit **89.96% WR / +₹43,538.75**; 5× premium stop **85.94% WR / +₹42,326.25**. Koi universal stop-loss nahi mila.
- Position sizing baseline: 0.50× → net **+₹23,643.13**, max DD **₹6,695**; 0.25× → net **+₹11,821.56**, max DD **₹3,347.50**. Win rate unchanged.
- Resume bundle banaya: README, STRATEGY, backtest guide/results, chat transcripts, compact settlements, manifest.
- Common rulebook banaya: `AGENTS.md`, `STATE.json`, `RESTORE.md`, `JOURNEY.md`, `memory/` folder, `harness/data/` staging.
- Continuous memory-update rule add kiya: har chat message process hote hi + active work ke ~1 minute interval par `memory/` update; resume-point change par `STATE.json`/`CHECKPOINT.md`/`RESTORE.md` saath update; session-end par turant durable commit.
- Delivery: new repo branch `vibe/rulebook-72a178`; purani repo existing draft PR #17 branch `vibe/resume-bundle-72a178` me same bundle add kiya.

## Resume point

Authoritative exact next step: `STATE.json` → `next_action`. Detailed session logs: `memory/2026-12-24/`.
