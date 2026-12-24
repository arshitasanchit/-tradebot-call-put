# 2026-12-24 — Expiry-morning-range-condor independent backtest

## Candidate and source

Candidate #2 is `sachin80d/all-common-nifty-strategy-backtests` → `strategies/expiry-morning-range-condor`, period 2021-10-01 through 2026-09-30. Source files inspected: `backtest.py`, `strategy.json`, `intra_options.py`, `pos_options.py`, `fut_common.py`, `ta.py`, `costs.py`, and the original trade log.

Implemented rules: 09:15–09:44 spot range; previous-day open-inside-range filter; latest pre-09:45 PCR 0.7–1.4; rounded range strikes plus 50-point buffer and 100-point wings; entry at first leg open at/after 09:45; positive credit; 60% credit target with no stop; 14:30 time exit; fixed qty 65; eight orders; source cost model.

## Data work

- Candidate inventory: 261 sessions; source files 157 Kaggle / 92 HF / 12 missing.
- Extracted eight HF 2024-11/12 parquet files from already downloaded `part_010.tar`.
- Directly downloaded and SHA256-verified four additional HF files: `2022-12-29`, `2024-07-11`, `2024-07-18`, `2024-07-25`.
- Full NIFTY spot CSVs used for range/previous-day filters.
- Kaggle symbol parser fixed for contiguous expiry-year + strike digits.
- HF OI inspection found zero-filled samples. Both variants are preserved: literal raw OI and last-observed-nonzero-OI forward fill per contract.
- Partial Dhan rolling chains were not used to invent full-chain PCR. Missing/incomplete HF expiry-day files remain skips.

## Results

Original log: 107 trades, 87/20, 81.31% WR, net +₹30,725.91, max DD ₹7,570.49.

Raw-OI independent covered result: 69 trades, 55/14, 79.71% WR, net +₹16,872.41, max DD ₹7,578.92.

Forward-filled independent covered result: 96 trades, 78/18, 81.25% WR, net +₹28,431.88, max DD ₹7,578.92, worst −₹5,037.61; 78 target / 18 time.

Common-date filled comparison (95 dates): independent 82.11% WR / +₹29,124.14 versus original 82.11% WR / +₹28,911.38; difference +₹212.76. Full-period comparison remains limited by missing data and OI treatment.

Twelve original dates were not reproduced: PCR filter on 2025-07-17 and 2026-05-26; missing/incomplete options data on 2026-06-09, 2026-06-16, 2026-07-14, 2026-07-21, 2026-07-28, 2026-08-04, 2026-08-11, 2026-08-25, 2026-09-01, 2026-09-22. One extra independent date is 2021-11-25 (net −₹692.26).

## Verification

- Full independent run completed sequentially; no full clone or multi-GB repo duplication.
- Refactor regression run produced identical JSON.
- `python3 backtest/expiry_condor/aggregate_results.py` recomputes and verifies stored summaries and comparison metrics: PASS.

## Resume point

Scripts/results/docs: `backtest/expiry_condor/`. Staged comparison: `harness/data/expiry_condor_comparison.json`.

Next action: deliver through existing PR #1 (`arshitasanchit/Call-put-resume-`, branch `vibe/rulebook-72a178`) and PR #17 (`arshitasanchit/-tradebot-call-put`, branch `vibe/resume-bundle-72a178`), then candidate #3 only after user direction. Do not claim live edge or guaranteed profit.

## Delivery record

- PR #1: https://github.com/arshitasanchit/Call-put-resume-/pull/1 — API commit `89b00db3759c765a7851ebf7106e133ae372d334`.
- PR #17: https://github.com/arshitasanchit/-tradebot-call-put/pull/17 — API commit `020f11edfefd2772298295b1a5d6942185814c33`.
- Remote comparison JSON, independent script and STATE content matched local hashes. PR descriptions were updated.
- Local commit signing remained broken, so these are transparent unsigned GitHub API commits. PR #17 `test` check run `159402958789` / workflow `51575079680` was pending at last check; PR #1 has no check runs.
