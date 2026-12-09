# exp313 READ notes — candle_bible ("The Candlestick Trading Bible", 168p)

Status: READ COMPLETE (4119-line fulltext, all 168 pages, 2026-12-09 session)

## Book structure
History (Homma Munehisa, Nison), candle anatomy, 10 patterns (engulfing, doji, dragonfly/gravestone doji, morning/evening star, hammer/pin bar, shooting star, harami/inside bar, tweezers), market structure (trend/range/choppy), S/R + trendlines, top-down multi-timeframe, 4 strategies (pin bar, engulfing, inside bar, inside-bar false breakout), money management.

## Key content (TORCH)
1. **3-element framework: trend + level + signal.** Entry only when all three align (trend direction, major S/R or dynamic level, candle signal). Same skeleton as our multi-filter bot (session/state + level + trigger).
2. **Pin bar entries:** aggressive (at close of pin bar) vs conservative (50% retrace of pin range, claims up to 5:1 R:R "one trade a month is enough"). Stop above/below tail, target next opposing level.
3. **21-MA as dynamic S/R** for pullback entries when static levels unavailable; 50%/61% Fibonacci as confluence; Bollinger-band false-breakout as range-market confirmation only (explicitly NOT a signal generator).
4. **Inside-bar false breakout = stop-hunting narrative:** big players drive price through stops to create liquidity, then true move. Testable idea: failed-breakout reversal cells (we have breakout infra from baseline exps) — BAKE CANDIDATE for future cell, deferred with gauntlet.
5. **Cited stats, UNVERIFIED:** trends ~30% of time, ranges ~70%; Bulkowski: bearish inside bar in bull market = bearish reversal ~65%, continuation ~52%; abandoned baby 70%/55%. No methodology given — external-claims scoreboard: anecdotal.
6. **Money management:** min 2:1 R:R floor, risk <=2% equity per trade (1% beginner), no mental stops, position size in dollars not pips, math example: 3/10 wins at 3:1 still profitable (+400 on 10 trades).
7. **Choppy market ban:** no S/R identifiable = stay away. Regime-gating matches our session filters.
8. **With-trend only for beginners;** counter-trend only after mastery — matches our long-side bias discipline.

## Relevance to bot
- No backtests, no parameter tables, no code — pure narrative price-action. Patterns (pin bar/engulfing/inside bar geometry) COULD be encoded as candle-geometry features (body/wick ratios), but book gives no edge numbers to verify against.
- One genuine bake-candidate concept parked: inside-bar false-breakout reversal (failed-breakout) cell — deferred per gauntlet order.

Verdict: no bake now; 1 parked cell idea (failed-breakout reversal), 2 disciplines confirmed (R:R floor, regime gating).
