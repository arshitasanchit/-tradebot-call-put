# BOOK 61 — donnelly_currency = Brent Donnelly, "The Art of Currency Trading: A Professional's Guide to the Foreign Exchange Market" (Wiley Trading, 2019)

- Source: books/donnelly_currency.pdf → donnelly_currency_fulltext.txt (12,758 lines, 16 chapters + appendix)
- Status: READ_COMPLETE_EXP313 — zero-miss stride read (coverage chunks: 1-340 TOC, 340-1100, 1100-1900, 1900-2800, 2800-3800, 3800-4800, 4800-5800, 5800-6800, 6800-7800, 7800-8800, 8800-9900, 9900-11000, 11000-12758 + index tail)

## Structure
Part I FX 101 (history, basics, market structure); Part II Trade the FX Market (fundamental, technical I/II, correlation/intermarket, behavioral finance, trading the news); Part III Risk Management (free capital, position sizing); Part IV Understand Yourself (successful trader traits, common weaknesses, voice of experience, conclusion); Appendix: 25 Rules of FX Trading.

## TORCH entries

#61-1 [T] FX market history eras: Telex (1971-81), Direct Dealing (1981-92), Electronic (1992-2001), Algo (2001-present). Primary algo families today: data trading, market making, correlation, arbitrage, trend following, mean reversion, gamma trading.

#61-2 [T] Spot FX = $2.0T of $5.1T/day BIS 2016 turnover; spot does not depend on interest differentials, forwards do. Quote convention priority: EUR > GBP > AUD > NZD > USD > CAD > CHF > JPY — always long/short the NUMERATOR currency; never flip pairs ("JPYUSD" = amateur).

#61-3 [T] 2018 FX liquidity providers: JPMorgan 12.1%, UBS 8.3%, XTX Markets 7.4% (non-bank HFT market maker in top 3 — electronic LP disruption), then BofA/Citi/HSBC/GS/DB/StanChart/State Street.

#61-4 [T] FX player taxonomy: banks (price discovery, interbank market), corporates (operational conversion + M&A flows, methodical), hedge funds (discretionary macro/"fast money", CTAs/systematic), real money (asset-backed FX hedging: pension/mutual/bond funds), HFT (noise contribution, not directional), central banks (4 channels: monetary policy, moral suasion, FX intervention, reserve diversification; intervention recycling is the biggest regular driver), retail (Mrs. Watanabe: Japan >1M accounts vs US ~150k; Japanese housewives trading FX for yield).

#61-5 [T] Every currency has a personality; DM/EM split, The Majors (EURUSD, USDJPY, GBPUSD, AUDUSD, USDCHF, USDCAD); similar-personality currencies correlate → grouping helps analysis AND hedging. Dollar smile theory: USD strengthens in both risk-off (safe haven) and US-boom regimes, weakens when global growth is synchronized.

#61-6 [T] Volatility-liquidity relationship: volatile currencies have wider spreads and lower liquidity; volatility varies by regime and time of day. Key intraday times: London open, NY open, 8:30 ET data releases, overlaps produce peak volume. Position sizing must respect daily range vs spread ratios (rank currencies by daily range/spread to find efficient trading vehicles).

#61-7 [T] CRITICAL CONCEPT — market trades the DELTA, not the LEVEL: poor-but-improving fundamentals beat great-but-worsening; prices are set at the margin; only unpriced information moves markets. What matters vs expectations, not vs history. Long-run PPP reversion only helps multiyear horizons; short-term traders should be equally comfortable long or short regardless of valuation.

#61-8 [T] Four global FX drivers: global growth (money flows, safe havens JPY/CHF in weakness), commodity prices/terms of trade (exporters CAN/AUD/CAD/BRL up, importers TRY/INR hurt), risk aversion (flight to low-yield safe havens — 2008 CHF/JPY/USD), geopolitics (regional risk reduction: RUB/PLN/TRY). Three domestic drivers: monetary policy (rates, balance sheet, growth/inflation, CB currency preference), capital flows, trade balance. Market oscillates between domestic-focus and global-focus regimes — in high risk aversion domestic drivers become irrelevant.

#61-9 [T] Central bank bias matters more than history: Bundesbank's hawkish memory (Weimar hyperinflation) vs Fed's Keynesian easy bias. Hawkish/dovish bias changes are traded in anticipation — currency reacts to the bias CHANGE, then barely moves at the actual rate decision (RBNZ 2013-14: four statements progressively telegraphed the 2014 hikes, AUDNZD moved on the statements).

#61-10 [T] Technical analysis branches: traditional (trend, breakouts, cycles, retracements, momentum, S/R, MAs, OB/OS), candlestick charting (visual clarity, doji identification), Elliott Wave/cycles (subjective, confirmation-bias-prone: "convincing, highly intelligent, and totally useless" — Donnelly knows no successful FX trader using it).

#61-11 [T] Four explanations for support/resistance: (a) large limit orders = liquidity pockets that stop the market (corporate 1B€ order at 1.3335 absorbs all selling until filled, then break accelerates), (b) self-fulfilling prophecy (stops cluster below obvious levels), (c) option strikes/barriers create hedging flows, (d) ROUND NUMBER BIAS — empirically verified: daily highs/lows occur at round numbers more than chance (50 more probable than 49/51). Practical corollary: buyers place limits just ABOVE round numbers (1.3001 not 1.2999), sellers just below; stops get 20+ pips of leeway past the round level (1.3129 vs obvious 1.3150 cluster).

#61-12 [T] Technicals are for ENTRY/TACTICS, never for VIEW formation: "You have your view already; you don't come up with your view using technical analysis." Entry precision determines permissible leverage: tighter stop = bigger position, but too-tight = stopped by noise ("it's not bad luck — your idea was wrong, your stop level was wrong, or your stop ignored current volatility").

#61-13 [T] Deviation-from-MA tool: USDCAD mean-reverter; deviation from 100-hour MA oscillates ±100 pips; >1% (110 pips at 1.10) = overdone; enter at 1% deviation with stop 0.7% beyond (rubber band + overshoot room). Deviation closes either by price reverting OR by MA catching up (no-profit resolution). Also a take-profit guide. Never initiate on deviation alone.

#61-14 [T] Volume spike at price extreme = capitulation setup (weak hands → strong hands transfer). FX volume via futures as proxy — only RELATIVE volume matters. Trade protocol: wait 2-3 bars (60-90 min) of falling volume after the spike, enter with stop below the extreme low, target retrace toward the waterfall top. Example: USDJPY Oct 15 2014 (Ebola headlines + weak retail sales + record short-bond unwind): buy 105.70, stop 105.14, target 107.40. Never trade the spike alone — needs corroborating fundamentals.

#61-15 [T] Broken triangles = second-derivative pattern: triangle breaks one way, fails, reverses through the whole triangle — trapping breakout traders whose stops fuel the move.

#61-16 [T] Lead/lag divergence trading: EURUSD vs DAX/DJI ratio (Jan 2 2012, US holiday → thin market inefficiency; DAX +3% unmatched by EURUSD → buy the lag, long 1.2870 stop 1.2839, target 1.3170 → +150 pips next day, risk 100 to make 150 with P(success) > 50% = positive EV). USDCAD vs crude dislocation confirmed by BA futures (rate expectations), DXY triple top at 81.50, Shanghai reversal, resource stocks, US homebuilders: short 1.0278 stop 1.0326 target 1.0156. Multi-factor confluence rule: bring as many factors as possible; act when everything points the same way.

#61-17 [T] Correlation regimes die: correlations flip or fade without notice; the currently-relevant correlation must be learned by listening (news, desk chatter, "what are traders worried about TODAY"). Sustainable correlations have fundamental underpinning. DIVERGENCE TRAP: bigger divergence = more attractive trade = temptation to add as it widens ("loved it at 10, gotta love it at 2") — the stop is set at initiation and NEVER moved regardless of how the divergence behaves.

#61-18 [T] Behavioral finance toolkit: positioning vs sentiment distinction (COT non-commercial net position as positioning proxy); confirmation bias; overconfidence. Anecdotal evidence (Gisele paid in euros, Jay-Z making it rain euros, 2007 weak-dollar memes → EUR all-time high within months... but 12 big figures and 6 months LATER — accurate but untimely; last euphoria wave is the most violent). December 2017 bitcoin = anecdotal top call that worked. Robust version: count bullish vs bearish WSJ front pages, NLP sentiment feeds.

#61-19 [T] THE CHEER HEDGE: traders cheering/pumping fists at winning positions = reliable contrary signal (desk manager took opposite positions against cheering traders — always made money, verified over 15 years). Emotional extremes and price extremes coincide. Same trigger: counting P&L before bed → morning stop-out. Countermeasure: have Hong Kong cut 30-50% of positions when you catch yourself counting.

#61-20 [T] WTF indicator: when many people are confused/angry about a move, the move has farther to run (only wrong-side traders ask WTF; the move making people viscerally angry continues — 2014-2016 equity rally). IPO indicator: monster IPOs mark industry/market tops (Glencore 2011 = exact CRB top tick; insiders sell only into strength; "smart money selling to dumb money").

#61-21 [T] News trading framework: trade the MISS vs expectations (economist forecast distributions, Citi Economic Surprise indices); 12-month cumulative retail-sales misses trended with USD. Position sizing from EV: RBA example — risking 75 pips to make 50 is fine when P(win) > 50% and P(full loss) < 20% ($200k at risk → $26.7M AUDUSD position: size = risk/stop distance). "Risk/reward worse than 1:1 acceptable once in a while; not the path to long-run success."

#61-22 [T] RULE #9: Never fade unexpected central bank moves — JUMP ON THEM. BoC Jan 21 2015 surprise 25bp cut: USDCAD 1.2070 → 1.2230 in seconds, closed 1.2340, trended to 1.2800. "A totally unexpected move like this comes infrequently and this is a time to go all in." Even partially-priced cuts (RBNZ Jun 2015, ~50/50 odds) are go-withs. Central bank speeches: trade like mini-meetings (title + speaker bias + audience telegraph content: Bernanke Jackson Hole 2010 = QE2 pre-announcement, Draghi "whatever it takes" 2012); speeches can't easily be algo-traded — advantage humans.

#61-23 [T] Free capital: measure what you can actually lose before sizing anything; know your max affordable loss. P&L analysis: Donnelly's own hedge-fund P&L by time-of-day showed everything after 12pm ET was net negative → square up by 11am (also better liquidity at 11am than 4pm). Data-collection discipline: investigate sensible hypotheses only; don't drown in a firehose of useless data.

#61-24 [T] RULE #13: Keep a trading journal — "thoughts are abstract and fuzzy; writing is concrete and solid." Journal columns: $target, $atRISK, factor buckets (CORR/TECH/...) to see which styles work; written plans are 100× more likely to be followed; the act of writing filters weak trades before they consume risk capital. Donnelly's own AM/FX newsletter = his daily written plan; stopping it at the hedge fund degraded his trading into reactive buying/selling.

#61-25 [T] Stop losses: slippage is apocalyptic in gaps (SNB Jan 15 2015 EURCHF floor drop: many lost 5× their accounts); stops sit on the weak side and cluster = negative gamma for market makers — both sides often lose on stop executions. Take profits: err conservative side of levels (buy order at 1.1511 not 1.1500 to front-run the herd). RULE #16: It always looks bid at the highs, always looks heavy at the lows. Moving TP orders = emotional monkey on tilt.

#61-26 [T] RULE #17: You control the process, not the outcome. Rule-based risk management; outsource enforcement if undisciplined (execution person as risk manager; rules said out loud are more likely followed). Luck dominates short-term: 55% win rate days → ~60% weekly, ~75% monthly, >90% yearly odds of profit. Poker analogy: aces vs drunk guy's runner-runner trips = good decision, bad outcome — start thinking about the next hand. RULE #18: Each trade is a drop of water; the market is an ocean.

#61-27 [T] Slump protocol: (1) square up all positions, (2) cut size to ~20% of normal until a Five-Star idea (full stop only for genuine state-of-mind problems — trading small keeps feel), (3) talk about the slump (frustration releases when spoken), (4) read/research (Market Wizards re-reads), (5) perspective (7.6 billion people on a spinning rock; markets always get better).

#61-28 [T] Emotional asymmetry warning: traders feel bad days fully but refuse to feel good days (fear of jinxing) → chronic negative-only emotional diet. Prescription: take profit FIRST, then celebrate (never while in a winning position — celebrating in-position is pre-disaster); make lower highs and higher lows EMOTIONALLY as P&L makes higher highs. Feel bad only when you risked $200k and lost $1M (process violation), never for a planned loss. "You don't learn anything when you win. Every loss is a lesson. Every gain is a blessing."

#61-29 [T] Life hygiene: money-happiness correlation breaks above ~$75k (US); don't check a one-week view every two seconds; phone OFF 10pm-4am (night trades have no upside justifying fatigue-degraded next-day decisions); alternate finance and non-finance books; get away from the screen intraday (clarity moments happen walking to lunch); "THANK GOD IT'S MONDAY" banner test — if you don't feel it, find another job. RULE #25: Have fun. If you don't enjoy it, what's the point?

## 10 takeaways
1. The market trades the delta, not the level — improving-beats-good; only expectation-relative surprises move price.
2. Technicals pick entries and stops; fundamentals/positioning/news form the view. Never the reverse.
3. Round-number bias is empirically real — work around the herd: entries inside, stops with 20-pip leeway, TPs ahead of the level.
4. Unexpected central bank moves are go-withs, not fades; surprise cuts/hikes trend for days (BoC 2015, +730 pips).
5. Position size = risk budget ÷ stop distance; EV logic can justify <1:1 R/R when win probability is high, but it's not the default.
6. Volume-spike capitulation and broken triangles are the highest-power technical setups — but only ever as confirmation, never standalone.
7. Divergence trades need a fixed stop from initiation: widening correlation dislocations are the classic adding-into-losses trap.
8. Behavioral tells are tradeable: the Cheer Hedge, the WTF indicator, monster IPOs, anecdote saturation (with untimeliness caveat).
9. Written plans and journals turn fuzzy intent into enforced process; time-of-day P&L audit found Donnelly's afternoons were net negative → square by 11am.
10. Process over outcome: 55% daily edge compounds to >90% yearly; judge decisions, not results; slumps are handled by squaring up, sizing down 80%, and talking.

## Duplicates / cross-refs
- Complements Harris Trading and Exchanges (BOOK-read microstructure) with FX-specific players/liquidity.
- Position sizing / risk-of-ruin math parallels Van Tharp (super_trader) and Douglas (titz, BOOK 56) psychology rules.
- Central bank reaction doctrine echoes Steenbarger psychology and exp313 regime discipline.
