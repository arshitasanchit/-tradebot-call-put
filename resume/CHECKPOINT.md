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

## 2026-12-24 — Options-lab exact backtest 2017–2026

- Candidate #1 options-lab expiry-put 0.75% OTM ko exact parity-forward, nearest-strike, 15:00–15:30 parity-settlement, dated lot aur quoted costs ke saath backtest kiya.
- Coverage: 2017–2019 Zenodo monthly index-point; 2020–2024 Kaggle full-chain; 2025–2026 HF + Dhan union (**93 usable sessions, 86 trades, 7 skipped**). 2024 Nov–Dec missing; 2026 ke 10 expiry days ka source nahi mila.
- Aggregate index 2017–2026: **369 trades, 92.95% WR, net +1,607.87 points, max DD 306.18**.
- Aggregate rupee 2020–2026: **335 trades, 92.54% WR, net +₹83,709.49, max DD ₹17,298.38, worst −₹11,800.90**.
- Last-30 holdout (2026-01-27..2026-12-01): rupee **86.67% WR, net +₹5,366.92**; train 93.11% WR. Regime-dependent result; live edge prove nahi.
- Full scripts/results: `backtest/options_lab/`; detailed table: `backtest/options_lab/RESULTS.md`.

## 2026-12-24 — Candidate #2 expiry-morning-range-condor independent backtest

- Source rules aur original 107-trade log inspect kiye; independent runner banaya with exact range/PCR/leg/target/time-exit/cost logic.
- Coverage: **261 candidate sessions; 157 Kaggle / 92 HF / 12 missing source files**. Eight 2024 Nov–Dec HF files extracted from existing part_010; four additional HF files downloaded with SHA256 verification.
- HF OI zero-filled samples ko donon variants mein preserve kiya: raw literal result **69 trades / 79.71% WR / +₹16,872.41**; disclosed forward-filled result **96 trades / 81.25% WR / +₹28,431.88, max DD ₹7,578.92**.
- Common-date comparison (**95 dates**): independent **82.11% WR / +₹29,124.14** versus original **82.11% WR / +₹28,911.38**; difference **+₹212.76**.
- 12 original dates not reproduced: two PCR-borderline dates and ten missing/incomplete options sessions; one extra independent date `2021-11-25` retained and documented.
- Verification: refactor rerun identical; `backtest/expiry_condor/aggregate_results.py` recomputation **PASS**.
- Full scripts/results/coverage: `backtest/expiry_condor/`; memory log: `memory/2026-12-24/expiry-condor-backtest.md`.
- Delivery: PR #1 commit `89b00db3759c765a7851ebf7106e133ae372d334`; PR #17 commit `020f11edfefd2772298295b1a5d6942185814c33` (GitHub API unsigned commits because local signing is broken). Remote key-file hashes matched. PR #17 `test` CI was pending at last check.

## Resume point

Authoritative exact next step: `STATE.json` → `next_action`. Detailed session logs: `memory/2026-12-24/`.
