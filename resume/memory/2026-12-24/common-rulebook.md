# 2026-12-24 — Common rulebook + memory layer

## User rules add kiye

1. Sandbox low-pressure rahe; chhote batches/bounded parallelism; huge full clone NAHI.
2. Download/API se pehle repo skills: `api-anything`, `obscura`, `reverse-api-engineer`, fir repo skill search.
3. Backtests chunks me, bounded parallel chunks, genuine results hi accept.
4. Setting already on ho to pehle settings inspect; baseline blindly rerun NAHI.
5. Chat transient, repo durable; har kaam `memory/` me log hoga.
6. Storage layers: REPO (`AGENTS.md`, `CHECKPOINT.md`, `RESTORE.md`, `JOURNEY.md`, `harness/data/`), `STATE.json`, `/tmp` scratch.
7. MID-ROUND BACKUP 4 triggers + `[mid-round]` commits.
8. ZERO-LOSS IMPORT 5-sawaal sweep + `RESTORE.md` UNIMPORTABLE LEDGER.
9. CONTINUOUS MEMORY UPDATE: har chat message process hote hi + active work ke ~1 minute interval par `memory/` update; resume-point change par `STATE.json`/`CHECKPOINT.md`/`RESTORE.md` saath update; session-end par turant durable commit.

## Files banaye

- `AGENTS.md` — common rulebook.
- `STATE.json` — exact resume-point.
- `CHECKPOINT.md`, `RESTORE.md`, `JOURNEY.md`.
- `memory/README.md` + `memory/2026-12-24/*.md`.
- `harness/data/README.md` + staged expiry-put JSON copies.

## Delivery

- Naya repo branch: `vibe/rulebook-72a178` → draft PR.
- Purani repo existing PR #17 branch `vibe/resume-bundle-72a178` me same files `resume/` me + root `AGENTS.md` pointer update.

## Next action

`STATE.json` → `next_action`: rulebook PR review/merge, phir 2025 Dhan rolling validation.
