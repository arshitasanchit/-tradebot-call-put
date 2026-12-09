# exp313 READ notes - charts_book (Ashwani Gujral & Prasanna Khemariya, "How to Make Money Trading with Charts" 3rd ed 2018, Vision Books)

**Status:** READ COMPLETE - 9484/9484 lines, 459 PDF pages, zero-miss
**Edition/context:** Indian-markets technical analysis, 175+ charts (Nifty/Sensex/Indian stocks), 2008/2016/2018 editions. Practical pattern-trading tier with explicit rules; almost all stats/rules UNVERIFIED narrative tier (no backtests given).

## FRAMEWORK
1. Chart patterns = 3 classes: reversal (H&S, double top/bottom, basing, broadening), continuation (flags, pennants, wedges, triangles, rectangles), trend (trend lines, channels, gaps).
2. Four phases of every trend: accumulation -> rally (Phase 2 = trade long here) -> distribution -> decline (Phase 4 = short here). Applies to market/sector/stock alike.
3. **Top-down selection doctrine:** market trend (Nifty 50DMA) -> sector trend (12 major Indian sectors; ~half of a stock's move is sector-driven) -> strongest stock in strongest sector. "Choose the most powerful stock in the sector, not the best bargain."
4. Multiple time frames: daily signal valid only if weekly agrees; higher timeframe always prevails on conflict.

## RULES GOLD (testable ideas for our equity-intraday track)
5. ADX first: ADX>30 = trending (use trend-following: EMA/MACD); ADX<30 falling = range (use oscillators RSI/stoch, buy support sell resistance, 60% position size of trending size).
6. EMA regime rules: 20EMA short, 50EMA medium, 200EMA long. EMA rising -> long side, buy dips to EMA; flat/wiggling EMA = no trades. Stop 3-4% below crossover. 23-30 EMA band (Kleinman): signal only when close exits band + next day confirms.
7. Railway-Line Theory (own chapter): 20DMA x 50DMA crossover, then BOTH lines parallel same slope = confirmed trend; enter each pullback to 20/50DMA on a "big green/red candle" breakout of prior days' highs/lows; exit on break of parallel structure/20EMA. 2016 examples: LIC Housing +30%, Kajaria GST theme, metals +67%.
8. Triangle trading: place order just beyond boundary, cancel orders when price enters last third of triangle (breakouts from last third unreliable); stop slightly INSIDE triangle; pullback to apex on heavy volume = add point.
9. Volume doctrine: breakout without above-average volume = suspect (false-breakout family - our parked cell); topping breakdowns can occur WITHOUT volume; rising volume + falling price = weakness (unless climactic spike = short-term bottom).
10. OBV divergence (Granville): OBV flat/falling while price rises = distribution warning (Siemens example - fell after); OBV = 14/28-day volume-MA oscillator form.
11. OI 4 quadrants (futures): OI+price up = strong longs; OI up + price down = shorts dominate; OI down + price down = short covering; OI down + price up = long liquidation.
12. H&S specifics: neckline slope down = more bearish; broken neckline = resistance retest = second sell chance; FAILED H&S (price rallies above head after right shoulder) = strong long signal (contrarian); patterns fail when timeframes contradict.
13. Money management (Ch11): drawdown asymmetry tables - 5 losses @5% (-22.6%) needs only 5 wins to STILL be down (-1.2% after 5 wins from 77.38); "take profits OUT of the account, don't pump back"; consistency = Tendulkar average lesson; Nifty rules: max 50-point risk/trade, breakeven-stop raises odds 60:40 -> 80:20 claim, cut losers same day.
14. Pyramiding: standard/scaled-down (add 50% of prior add each level - stable avg cost) vs inverted/equal-amount (higher avg cost, small reversal kills profit) vs reflecting (add to level then scale out); add near bases (breakouts), never chase; MARTINGALE = "should not be adopted at any cost" (double-after-loss banned).
15. Margin call doctrine: DO NOT meet margin calls - exit ("adding margin to a losing position is throwing good money after bad").
16. Trading psychology (Ch14): euphoria vs confidence (confidence = sure of strategy but aware of risk); greed = fear of missing out; hope/pray = unprepared trader's mantra; individual trades are RANDOM - only the edge distribution is yours; revenge trading banned (Gatting reverse-sweep story); don't marry trades; intuition = experienced pattern-response, not hope.
17. "Price makes news, not vice versa" - act on market REACTION to news, don't react to news.

## EXTERNAL-CLAIMS SCOREBOARD
- 60:40 odds on technical Nifty trade, breakeven stops -> 80:20 (UNVERIFIED arithmetic).
- "Half of any individual stock's move is sector-driven" (UNVERIFIED, plausible, citable).
- Drawdown tables 11.5-11.8 (arithmetic CORRECT - verified: 5% risk 5L5W -> 98.76 both orders; geometric asymmetry).
- All pattern success claims qualitative only - no backtests anywhere.

## RELEVANCE TO BOT
- Railway-Line 20/50 parallel-slope state = implementable as a trend-regime filter (record-only).
- ADX>30 gate before any MA-crossover logic = matches our per-market-type doctrine (Tharp).
- Volume-confirm-breakout rule = the parked false-breakout family cell again (candle_bible + grimes Wyckoff + now Gujral x3 - strongest cross-book candidate when baking resumes).
- Pyramid sizing table (halving adds) = concrete position-sizing ladder.
