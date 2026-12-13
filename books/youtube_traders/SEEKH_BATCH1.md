# YouTube Traders Knowledge Base — BATCH 1 (12 videos, exp-watched via getyoutubetranscript.com API)

Sources fetched 2026, transcripts via tubeagentkit skill. Raw transcripts kept locally (not committed).
Purpose: world's trading education distilled into testable rules for the SPY 0DTE engine.

## Videos watched (batch 1)

| Video | Channel | Views | Topic |
|---|---|---|---|
| 0DTE Options Trading Explained With Examples | projectoption | 277K | 0DTE mechanics |
| 0DTE: Inside the Explosion of Ultra-Risky Options Trading | WSJ | 1.35M | 0DTE industry view |
| Small Account 0DTE SPY Option Strategy | Matt Giannino | 93K | SPY 0DTE system |
| How I Mastered Day Trading Options (SPY, QQQ, 0DTE Guide) | EllyDTrades | 71K | trend vs chop |
| Is it Easy to Make Weekly Income Through Options Trading? | SMB Capital | 477K | weekly income truth |
| 15 Years of Trading Risk Management in 20 Minutes | TheOneLanceB (Market Wizard) | 227K | risk rules |
| The Last Risk Management Video You'll Ever Need | Justin Werlein | 102K | dynamic sizing |
| 7 Day Traders discuss Managing Risk & Golden Rules | Ross Cameron / Warrior Trading | 93K | panel |
| Best Risk Management Strategy to Make Millions | fxalexg | 371K | fixed-% risk |
| Path to Profitability: Risk Management & Psychology | TJR | 108K | psychology |
| SELLING OPTIONS FOR INCOME / $1,500 A WEEK | Johannes R. Bartl | 251K | put selling |
| Selling Put Options For $10,000/mo Income | Invest with Henry | 231K | put selling |

## Universal rules found (A-to-Z distilled)

1. **Daily loss limit is rule #1 — enforced, not mental.** LanceB (Trillium-trained market wizard): his firm limit was -$150/day; "every blown-up trader had just one bad day." → **VALIDATES BAKE #56 (daily_stop_pnl -175).** Independent world consensus, discovered by forensics first, confirmed by books-of-traders now.
2. **Trend day vs chop day is the core regime skill.** EllyDTrades: avoid chop (inside days) entirely, push size on trend days; claims +20-40% win rate from avoidance alone. → **TESTABLE: inside-day (prior day range engulfing) veto or trend-day size boost.** NOT yet tested in engine.
3. **Trade the first 90 minutes and the last hour; avoid midday 11:00-2:00 ET (15:00-18:00 UTC).** Giannino + EllyDTrades + WSJ all agree. → Engine enters 13:00 UTC-close, time-slices ALL positive (exp326): engine's window naturally dodges the dead zone. NO new target.
4. **0DTE = max leverage, goes to zero daily. Hard automated stop mandatory** (Giannino: "mental stop on 0DTE never executes"). Engine: ema_breach + time stops + daily stop — automated. Consistent.
5. **Liquidity = SPY/QQQ only for small accounts** (Giannino: wide bid-ask silently costs 10-30% round-trip). Engine: SPY only. Consistent.
6. **Stick to ONE strategy; fewer rules beat more** (Warrior panel: Chris's #1 weapon = one setup; Jess: "too many rules kept me out of good trades"). → Supports minimal-bake philosophy: every bake must beat the 10y bar, not add noise.
7. **Dynamic risk sizing by conviction/regime** (Werlein: fixed % is beginner-tier; size up only when structure is clean). → Engine: vix_band_size FAILED 5/5 (exp325), but regime-gated sizing (trend-day only) untested — links to rule 2.
8. **Never let an external goal size your trade** (LanceB: -$2M in one hour chasing a record; crypto whale -$62M Oct 2025). Engine has no P&L goals — N/A but recorded.
9. **Know your exit before entry** (Kovner via LanceB). Engine: tp_pct/tp_time fixed pre-entry. Consistent.
10. **Put-selling = the most consistent income strategy** (2%/mo claims, Henry; wheel = Bartl). Different strategy class from bot (long 0DTE); recorded for portfolio diversification knowledge, not engine.
11. **Weekly option income is real but tail-heavy** (SMB: the strategy works 12 months, then one week takes multiples back — short-option negative skew). → Bot lesson: our tp_pct=8 harvests tails; beware symmetric "consistency" metrics.
12. **Big-data days (CPI/PCE/FOMC) = the trend days of 0DTE** (WSJ trader: "best time to trade 0DTE"). → exp322 found FOMC veto LOSES -5,241: engine profits ON event days. World agrees with our forensics.

## Score: world-vs-engine

| World rule | Engine status |
|---|---|
| Daily loss limit | BAKED #56 (-175, dd -937→-920) ✅ |
| Event days profitable | Already true (FOMC veto -5,241 refuted) ✅ |
| Avoid midday chop | Structural (13:00-close entries) ✅ |
| Automated exits | tp/time/ema stops ✅ |
| Trend/chop regime filter | **UNTESTED — next candidate test** |
| Regime-gated sizing | **UNTESTED (vix_band_size failed; trend-day sizing is a different, conditional variant)** |

## Pipeline (reusable)

- Agent-Reach `youtube search` (free) → candidate list by views/duration
- tubeagentkit `fetch_transcript.sh <vid>` (1 credit each; ~87 left)
- distill here; raw JSON stays in /tmp/yt_mine/
