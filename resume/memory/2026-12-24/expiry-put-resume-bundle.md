# 2026-12-24 — Expiry-put resume bundle

## Kya kiya

- Dono chat transcripts fully read; `chats/chat1.txt` + `chats/chat2.txt` secret-scan ke baad repo me durable kiye.
- Expiry-day NIFTY short-put backtest scripts aur 2020–2024 results banaye; raw multi-GB data duplicate NAHI kiya.
- Compact expiry-day PE settlements + data manifest + expiry-day list add kiye.
- Resume docs banaye: `README.md`, `STRATEGY.md`, `backtest/README.md`, `backtest/RESULTS.md`.
- Staged evidence `harness/data/` me copy kiya.

## Verified results

- Baseline: 249 trades, 228/21, 91.57% WR, net +₹47,286.25, max DD ₹13,390, worst −₹11,402.50.
- 15:00 exit: 224/25, 89.96% WR, net +₹43,538.75, max DD ₹12,435.
- 5× stop: 214/35, 85.94% WR, net +₹42,326.25, max DD ₹11,017.50.
- Position sizing 0.50× / 0.25×: win rate same, drawdown down.
- Conclusion: no universal stop-loss; position sizing cleanest DD lever.

## Delivery

- Naya repo: `arshitasanchit/Call-put-resume-`, `main` par resume bundle.
- Purani repo: draft PR #17, branch `vibe/resume-bundle-72a178`, files `resume/` me.

## Next

- Common rulebook PR review/merge.
- 2025 Dhan rolling data validation with bounded parallel chunks; parser blindly reuse NAHI.
