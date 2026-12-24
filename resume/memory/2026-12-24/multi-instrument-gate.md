# Multi-instrument, small-capital and bot gate

Date: 2026-12-24

## Rule set before bot work

User requested that future strategy testing must cover multiple instruments, support independent stock-options evaluation, and consider starting with small capital such as ₹2,000 or ₹5,000. The request was recorded as a strategy-finalization rule only; **no bot was built, approved or deployed**.

## Durable rules added

- Minimum **two genuinely different instruments, preferably four**, must be tested with the same finalized strategy rules, with separate results and cross-instrument consistency/combined robustness in `STRATEGY_REGISTER.md`. Results must be same/consistent in direction and broad WR/net/DD behaviour; exact identical rupee P&L is not required, but differences must be explained. More instruments provide better robustness; never hide a failing instrument.
- Index/NIFTY-only results cannot be generalized to stock options. Stock-options tests require genuine expiry, strike, lot multiplier, unit price/premium, margin, liquidity and cost data.
- Actual capital must be calculated as `quantity × unit price/premium + applicable margin + brokerage/taxes + loss buffer`. Small-capital scenarios are valid only if exchange/broker quantity and margin permit them; fractional lots are not assumed.
- Instrument selection must not be based only on maximum leverage, high lot value or low unit price. Risk-adjusted capital efficiency, liquidity, maximum loss, tail reserve and data quality are required.
- Bot-ready requires finalized rules, at least two instrument tests (preferably four) with same/consistent results, out-of-sample/holdout validation, costs, capital/risk validation, complete data coverage and independent verification. Until then the status is **NOT READY / NOT APPROVED**.

## Current status

Candidates #1–#5 remain single-underlying/index research and **do not meet the multi-instrument gate**. Their research results remain registered, but none is marked bot-ready or live-ready.

## Resume point

Next strategy work must first identify two to four suitable instruments with genuine contract data and executable small-capital specifications, then test and register all of them with cross-instrument consistency. Do not start bot development until the gate passes.

## Delivery verification

- PR #1: `arshitasanchit/Call-put-resume-`, branch `vibe/rulebook-72a178`, commit `f8dcc3bcee200e0c311a5353cccd634dc6ae14c6` — https://github.com/arshitasanchit/Call-put-resume-/pull/1
- PR #17: `arshitasanchit/-tradebot-call-put`, branch `vibe/resume-bundle-72a178`, commit `6831c73c7c7cb755244409151ee5cc8ab5441bba` — https://github.com/arshitasanchit/-tradebot-call-put/pull/17
- All 8 gate/rulebook files were fetched from both remote branches and matched local bytes exactly. Bot status remains `NOT_READY_NOT_APPROVED`.

## Refinement — minimum 2, preferably 4, consistent results

User clarified that the minimum remains two instruments, but four is better. The strategy must produce same/consistent results across the tested instruments; exact identical rupee P&L is not required because instruments behave differently. Every instrument's metrics and differences must be registered, more instruments improve robustness, and no failing instrument may be hidden. This refinement does not change the bot status: **NOT READY / NOT APPROVED**.

- PR #1 commit `85ecd36f2befc920d2749a86a6186ecf5163a34b` — https://github.com/arshitasanchit/Call-put-resume-/pull/1
- PR #17 commit `4dfd1c0a6ae9433b4a2f5ff6b2768f02fa830d4a` — https://github.com/arshitasanchit/-tradebot-call-put/pull/17
- All 8 refinement files were fetched from both remote branches and matched local bytes exactly. Bot status remains `NOT_READY_NOT_APPROVED`.

## Small-capital / fractional-lot clarification

User asked to consider starting with ₹1,000–₹5,000 and buying/selling sub-lots when one lot has a higher value. Clarified that standard exchange option contracts use integer lots; fractional lots are not assumed. Added a worked example: 1 lot = 100 units and premium = ₹10/unit means one whole lot costs ₹1,000 before charges; ₹1,000–₹5,000 cannot buy 0.1/0.5 lot, and a ₹10,000 one-lot contract cannot be bought with ₹1,000–₹5,000. A ₹1 unit move changes P&L by `integer lots × lot multiplier × ₹1` before costs. Higher lot value can increase both profit and loss and does not guarantee a higher percentage return. Capital below one whole lot plus margin and costs is paper-trading-only. Bot status remains **NOT_READY_NOT_APPROVED**.

- PR #1 commit `4192c26f0626f750d9a5c7d001f81beeb2cb1a46` — https://github.com/arshitasanchit/Call-put-resume-/pull/1
- PR #17 commit `ed85ea2bab99f790afb20b8fb5f690d358199ec3` — https://github.com/arshitasanchit/-tradebot-call-put/pull/17
- All 5 clarification files were fetched from both remote branches and matched local bytes exactly. Bot status remains `NOT_READY_NOT_APPROVED`.

## High-notional / low-premium leverage concept

User requested that the high-lot-notional-value / low-unit-premium leverage concept be fixed as the first concept to test. It is recorded as a **research/backtest hypothesis only**, not real-money live-trading approval. High leverage and low premium outlay do not guarantee profit or low risk; the opposite premium move can lose the entire premium plus costs. Every candidate must still pass integer-lot capital, applicable margin, costs, maximum-loss/tail-reserve, liquidity, genuine-data and multi-instrument consistency gates. Missing required data fails closed. Bot status remains **NOT_READY_NOT_APPROVED**.

- PR #1 commit `0907cff43512af53887b4a018f6f4b680d077843` — https://github.com/arshitasanchit/Call-put-resume-/pull/1
- PR #17 commit `0cbd6f3c8f4e20068ebfe5e6ab6bd0a5b94e6dbf` — https://github.com/arshitasanchit/-tradebot-call-put/pull/17
- All 5 leverage-rule files were fetched from both remote branches and matched local bytes exactly. Bot status remains `NOT_READY_NOT_APPROVED`.
