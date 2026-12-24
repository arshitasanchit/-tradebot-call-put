# memory — DURABLE SESSION LOGS

Har cheez jo hum kar rahe hain, yahan log hoti hai taaki naya session chat se nahi repo se resume kar sake.

## Index

| Date | Log | Cover |
|---|---|---|
| 2026-12-24 | [expiry-put-resume-bundle.md](2026-12-24/expiry-put-resume-bundle.md) | Chats, backtest, results, resume bundle, PR #17 |
| 2026-12-24 | [common-rulebook.md](2026-12-24/common-rulebook.md) | AGENTS.md rulebook, STATE.json, storage layers, memory rule |
| 2026-12-24 | [options-lab-exact-backtest.md](2026-12-24/options-lab-exact-backtest.md) | Candidate #1 exact backtest 2017–2026, data coverage, aggregate and holdout |
| 2026-12-24 | [expiry-condor-backtest.md](2026-12-24/expiry-condor-backtest.md) | Candidate #2 independent condor backtest, raw/filled OI variants, common-date comparison and data gaps |
| 2026-12-24 | [weekly-strangle-backtest.md](2026-12-24/weekly-strangle-backtest.md) | Candidate #3 bounded independent strangle backtest, year-wise results, source-data limitations and resume point |
| 2026-12-24 | [tpmr-backtest.md](2026-12-24/tpmr-backtest.md) | Candidate #4 TPMR source-code rerun, exact 153-trade reproduction, data cutoff validation and rupee risk analysis |
| 2026-12-24 | [psar-backtest.md](2026-12-24/psar-backtest.md) | Candidate #5 PSAR bounded available-bar rerun, NSE-verified roll calendar, timestamp sensitivity and partial-session ledger |
| 2026-12-24 | [strategy-register.md](2026-12-24/strategy-register.md) | Central register for all five strategies, tests, coverage, results, capital and ongoing registration rule |
| 2026-12-24 | [multi-instrument-gate.md](2026-12-24/multi-instrument-gate.md) | Minimum two instruments, preferably four, consistent cross-instrument results, stock-options eligibility, small-capital calculations and bot-ready gate |
| 2026-12-24 | [deep-otm-research.md](2026-12-24/deep-otm-research.md) | Deep-OTM research screen, candidates #6–#11, recomputed logs, offline cached rerun, claim audit, rejected sources and next evidence gate |

## Rule

- **Har chat message process hote hi current memory log + is index update karo.**
- **Active work ke during bhi approx 1 minute ke short interval par update karo.**
- Resume-point change par `STATE.json`, `CHECKPOINT.md`, `RESTORE.md` bhi saath update karo.
- Har milestone/session-end par turant repo commit/push/PR update; session end chahe adhoora ho to `[mid-round] WIP`.
- Naye session ke liye `memory/YYYY-MM-DD/<slug>.md` banao aur is index me link add karo.
