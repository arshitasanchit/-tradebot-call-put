# exp313 READ notes — aziz_day_trade ("How to Day Trade for a Living", Andrew Aziz, 75p)

Status: READ COMPLETE (971-line fulltext, all 75 pages, 2026-12-09 session)

## Book structure
Ch1 market context (COVID 2020 volatility), Ch3 risk/reward (3:1 example MOH trade, <2:1 = no-trade), Ch4 Stocks in Play (float/price/strategy map, scanners), Ch5 brokers+Level 2+hotkeys, Ch6 candlesticks, Ch7 strategies (7 patterns), Ch8 ORB case studies, Ch9 John's Break of High of Day, Ch10 trade plan (if-then), final: 10 Rules.

## Key content (TORCH)
1. **Float-based strategy map (p10):** low float <20M + <$10 = only Momentum long; medium float 20-500M + $10-100 = all, mostly VWAP/Support-Resistance; large float >500M + >$20 = all, mostly MA/Reversal. Regime-matching = same idea as our session/state-dependent bot.
2. **John's Break of High of Day stats (p70):** success 78%/79%/84% (Mar/Apr/May 2020), avg R 0.28/0.24/0.63, ~5 trades/day. EXTERNAL-CLAIMS caution: 3 consecutive good months only, small window — not a bake bar.
3. **Min win:lose 2:1 (Rule 5);** MOH example: 3:1 tradeable, <2:1 skipped. Matches our R:R discipline.
4. **Strategies catalogued:** ABCD, Bull Flag (consolidation periods + volume increase), Top/Bottom Reversal (shooting star/hammer indecision entry), MA Trend (1m/5m), VWAP long/short, Support/Resistance (daily lines + 5m execution), Red-to-Green short, ORB 5m/1m (Gappers watchlist 9:00-9:20 ET).
5. **Stocks in Play (Rule 7):** high relative volume + fundamental catalyst + trades independent of overall market. Rel-volume marked FB days (Fig 4.1) = tradeable days only.
6. **Overnight ban (Rule 3):** never hold positions overnight, sell at loss if needed — matches our intraday-only bot.
7. **Catalyst question (Rule 4):** "market moving or unique fundamental catalyst?" — pre-filter before any setup.
8. **Emotion ban (Rule 10) + risk-management-only job (Rule 6).**
9. Infrastructure: Level 2 (size in x100), DAS hotkeys (Ask+0.05 limit entries, Bid-0.05 exits, SSR-aware shorts), direct-access brokers, PDT restriction table.
10. Chapter 10: pre-market if-then trade plan written BEFORE open (DKS example: watchlist 6am, pre-market 5m chart, if-then branches, result annotated).

## Relevance to bot
- Float/catalyst filters = candidate universe gating (we lack float+news data — permanent data limitation noted in chats).
- ORB/BOHD = opening-range logic already tested in earlier exps (b-cells); book gives no verified edge numbers beyond John's small sample.
- No backtests, no parameter tables — narrative book; visual sweep of its figures low-priority (mostly trade screenshots).

Verdict: no bake candidate; 2 TORCH-worthy disciplines (float map, if-then pre-market plan).
