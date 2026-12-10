# BOOK 64 — natenberg_entry_IDENTITY_RESOLVED = Jay Kaeppel, "The Option Trader's Guide to Probability, Volatility, and Timing" (Wiley, 2002)

- Source: books.zip entry labelled "Natenberg Option Volatility" — IDENTITY RESOLUTION: the actual PDF is NOT Natenberg's "Option Volatility & Pricing"; it is Jay Kaeppel's Option Trader's Guide (title pages, Wiley Marketplace Book imprint, PROVEST method appendix). Recorded as Kaeppel.
- Extract: /tmp/natenberg.pdf → natenberg_fulltext.txt (288 pages, 15,362 lines, 20 chapters + 2 appendices)
- Status: READ_COMPLETE_EXP313 — zero-miss stride read (coverage chunks: 1-463 TOC, 463-1300 Ch1-2, 1300-2500 Ch2-3, 2500-3800 Ch3-7 risk curves, 3800-4400 Ch6 implied vol/skew, 5000-6200 Ch7, 6200-7500 Ch8-9, 9000-10200 Ch13-14 strategies, 10400-11500 skew tables, 11500-12700 Ch18 covered call, 12700-14000 PROVEST appendix, index tail)

## Structure
Ch1 Introduction; Ch2 Basics of Options; Ch3 Reasons to Trade Options (leverage, income, neutral); Ch4 Option Pricing; Ch5 Time Decay; Ch6 Volatility (historic/implied/skew); Ch7 Probability; Ch8 Timing; Ch9 Trading Realities; Ch10-11 Strategy selection + Overview; Ch12-19 Strategy chapters (buy naked options, straddle, backspread, calendar spread, strangle, vertical spread, butterly, covered call); Ch20 Conclusion; Appendix A PROVEST criteria; Appendix B.

## TORCH entries

#64-1 [T] ~90% of option traders lose money long-run — the book's sobering anchor. Root causes: buying wasting assets as leverage on market timing (buying calls on optimism, puts on pessimism), no structured plan, no position-management criteria, emotional trading. Structured approach ≠ fully systematic — it means well-thought-out guidelines established BEFORE entry.

#64-2 [T] Plan-each-trade doctrine: examine best-case AND worst-case scenarios for every strategy to derive OBJECTIVE exit criteria (both profit-taking and stop-loss) before entry. Traders are better off adopting ONE consistent approach per strategy than improvising different approaches each time.

#64-3 [T] Vocabulary precision matters: intrinsic value (in-the-money amount) vs extrinsic/time premium (what buyer pays seller above intrinsic; ALL time premium vanishes at expiration = time decay). Naked long/short, spread (different strikes or months), buy premium vs sell premium positions. Implied volatility = the value that must be plugged into the pricing model to reproduce the actual market price.

#64-4 [T] Options' unique capability: NEUTRAL strategies. Stock unchanged = zero P&L for stockholder, but calendar spread (buy far-month, write near-month same strike: April 95 call at 10.50, write Feb 95 call at 6.75, net $375) returns +109% if stock unchanged, +42% if up 10%, −2% if down 10%, −65% if down 20% — a completely different return surface from linear stock. Only option traders can monetize range-bound views.

#64-5 [T] Implied volatility calculation: pass knowns (underlying price, strike, rate, days) + actual option price into the model, solve for volatility. Example: IBM Feb 95 call at 6.88 → IV = 56.20. Requires computer iteration.

#64-6 [T] Volatility skew: different strikes of the same expiration usually trade at DIFFERENT implied vols (demand drives some options artificially high). IBM put skew example: OTM puts at 77.83 IV vs ATM 48-49 — the skew itself is tradeable (buy the cheap vol leg, sell the expensive vol leg in spreads).

#64-7 [T] Relative Volatility Rank: current IV percentile vs the security's own history (24-month window, scale 1-10). Cheap options = low rank → favor BUYERS; expensive = high rank → favor WRITERS. Each strategy chapter carries its own "24-Month Relative Volatility Rank" filter (e.g. calendar spread requires rank below 6, ideally 1-2; covered call requires high IV).

#64-8 [T] PROVEST Option Trading Method (the book's framework): PRO = probability (delta as probability proxy; ITM options reduce time premium as % of price and raise P(profit)); V = volatility (cheap favors buyers, expensive favors writers); E = expiration (time decay direction; careful in final 2 weeks when decay accelerates); S = skew (edge by spreading cheap vs expensive options); T = timing (market conditions per strategy). A structured zero-in-on-high-probability-trades checklist replacing gut feel.

#64-9 [T] Calendar spread rules (Ch14, the book's signature neutral trade): enter only when option sold trades at IV ≥15% ABOVE the option bought; overall IV rank low (≤6, ideally 1-2 — vol increase after entry = windfall because the long far-month rises more than the short near-month); sell options with ≤45 days left; trade deltas 35-65 (or within one strike of spot); two dangers = large underlying move (either direction) and a sharp volatility decline ("a decline in volatility lowers all boats").

#64-10 [T] Covered call doctrine (Ch18): only when implied volatility is HIGH; sell only OTM calls to maximize time-deay harvest. Covered call = trading upside potential for limited downside protection — NOT free money. Both failure modes need pre-plans: sharp drop → stop-loss on stock + buy back the call simultaneously (never hold a naked short call); sharp rally → let stock be called away, or buy back (possibly at loss), or roll up/out. Automatic exercise: OCC exercises any long option ≥1/8 point ITM at expiration — shorts must buy back ITM options before expiration close or get assigned.

#64-11 [T] Exercise/assignment mechanics (Ch9): American style (any time, most stock options) vs European style (expiration only, many index options); assignment via lottery among shorts; deep-ITM short legs in spreads get assigned EARLY, breaking the spread's planned expiration risk curve — a real and under-appreciated spread risk.

#64-12 [T] Bid-ask spread realities: option volume matters because thin options have wide spreads; spread cost can dominate a round-trip trade; limit orders essential; factor the spread into expected return BEFORE entry. Day-to-day mechanics can kill a method (an approach needing 1hr/day when you have 30min = fatal flaw).

#64-13 [T] Risk curves as the core tool: every strategy is illustrated with expected P&L across price range + probability readings (Above: 63%/Below: 37%, % move required to break even). Decision-making = compare risk curves across candidate positions (stock vs naked call vs spread) on capital, max loss, breakeven distance, P(profit).

#64-14 [T] Timing chapter: no mystical secrets — match timing method to trade time frame (short-term move vs long-term trend need entirely different entry triggers); ADX/DMI and overbought filters for covered-write timing examples.

## 10 takeaways
1. Most option traders lose because they buy wasting assets to leverage direction opinions — premium-selling and spread structures invert the odds.
2. Implied volatility is a solved-for variable, not an input: compare it to the security's OWN 24-month history (Relative Volatility Rank) to classify cheap/expensive.
3. The volatility skew means the same underlying offers both expensive and cheap volatility simultaneously — spread them.
4. Calendar spread edge = IV disparity ≥15% between near and far month + low overall vol rank; dangers = big moves and vol collapse.
5. Delta ≈ probability of expiring ITM; ITM buying reduces time-premium percentage and raises P(profit) (PROVEST PRO).
6. Write options when vol is expensive (covered calls at high IV, OTM only); buy when cheap (naked longs, ITM preferred).
7. Automatic exercise (OCC ≥1/8 ITM) and early assignment on deep-ITM short legs are real position risks — close or plan before expiration.
8. Neutral strategies monetize what stock traders cannot: an unchanged market (calendar +109% on flat stock).
9. Every trade gets pre-committed objective exits — best-case and worst-case define stop-loss and profit-taking rules.
10. Zip-entry filename ≠ content: "Natenberg" zip entry was actually Kaeppel — identity verification by title page is part of the ledger protocol.

## Duplicates / cross-refs
- Strategy overlaps with Steenbarger/Pompian psychology angle (deferred reading) and BOOK 56 Douglas discipline.
- IV/skew material complements Springer energy options section (BOOK 59) and Harris microstructure (next).
