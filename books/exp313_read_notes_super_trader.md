# exp313 READ notes - super_trader (Van K. Tharp, "Super Trader" style edition)

**Status:** READ COMPLETE - 10099/10099 lines, 256 PDF pages, zero-miss (chats-read pending list -> done)
**Edition flag (IMAANDARI #3):** 256p / 414.6k-char condensed edition (Tharp's full expanded "Super Trader" is ~325p+). Content internally complete (5 parts + glossary + index); read as-is zero-miss. Claims = UNVERIFIED narrative tier unless noted.

## QUANT GOLD (implementable)
1. **Market-type table (58yr US):** volatile-bear 10.08%, volatile-sideways 20.31%, volatile-bull 10.96%, quiet-bear 1.83%, quiet-sideways 37.98%, quiet-bull 18.84%. Classifier: 13-week rolling window, |change| threshold 5.53% x ATR% threshold 2.87%. **DIRECTLY IMPLEMENTABLE with our data** -> per-market-type bake stratification (record-only for now).
2. **Table 4-1 System Quality (E/SDe ratio):** 0.16-0.19 poor-but-tradable, 0.20-0.24 average, 0.25-0.29 good, 0.30-0.50 excellent, 0.50-0.69 superb, >=0.70 Holy Grail. SQN = quality metric computable from any bake's trade R-distribution -> add to bake-report schema later.
3. **Marble game:** 20% 10R / 70% -1R / 10% -5R => expectancy 0.8R; 1% risk => ~+80% per 100 pulls. Table 4-4 1%-risk sim: +24R total -> +22.99%, equity low $91,130.99 after 9-loss streak (survives, dd bounded).
4. **Optimizer example (goal +100%, ruin -35%):** risk 1.7% = 37.9% goal-prob vs 11.1% ruin (26.8% spread, best); 0.9% -> 10.5%/0.8%; 0.6% -> 1.7%/~0%. Multi-position rule: 5 simultaneous positions -> per-position risk /5 (1.7% -> 0.35%).
5. **Tharp arithmetic:** 1% risk/trade + 8R/month => 100%/year. 0.8R system x 100 trades/yr @1% compounding => ~100%/yr.
6. **Mistake cost:** avg 4R/mistake (leveraged) / 0.4R long-term. 1 mistake/WEEK on 0.8R system = -208R => net loss despite +100% potential; 1/month = -48R => 32R kept = 40% profit-efficiency at 87.5% execution-efficiency. Mistakes-per-100-trades is the second efficiency metric.
7. **Tight-stop R math:** $50 stock, $1 stop, +$10 move = 10R; 3 losses then 10R = +7R at 25% win rate. Wide vs narrow 1R trade-off explicit. After 4R: tighten 3x20d-ATR stop -> 1.6x ATR (locks ~3.5R).
8. **R math:** 10-bagger $40->$400 with $10 initial risk = 36R (10R framing easier to attain). Table 3-1: 8 trades mean 0.68R, SD 1.86R, ratio 0.36 "excellent". Min 30 trades for stats, 100-200 ideal.

## SYSTEM DESIGN TORCH
9. **Six keys:** reliability (can be right only 30% and win), R-size ratio (golden rule), trading costs, opportunity frequency, account size, position sizing (~90% of performance variability).
10. **10 common elements of successful traders:** tested positive-expectancy system FOR ITS MARKET TYPE; system fits beliefs; understand concepts; define 1R before entry; R:R evaluated per trade; business plan; position sizing toward written objectives; psychology work; total responsibility (no blame/justify/guilt); **not-following-own-rules = the mistake definition**.
11. **Random-entry proof:** random entry + initial stop 3x20d-ATR + trailing 3x20d-ATR from close (moved only in favor) => profitable via exits + sizing alone. Cuts losses, rides trends; entry myth deflated.
12. **Exit purposes (4):** reduce initial risk / maximize profits / avoid giving back / psychological. Only the closest-to-price exit is ever active.
13. **Per-market-type systems doctrine:** one system across all market types = "insane"; build near-Holy-Grail system per market type and sit out non-fitting types. Confined to one type, Holy-Grail range is attainable.
14. **Position sizing model catalog (20):** units-per-fixed-money, equal units/leverage, % margin, % volatility, group risk, portfolio heat, long/short offset, equity crossover, benchmark over/underweight, fixed-ratio (Ryan Jones), two-tier/multi-tier, scale-out, scale-in, optimal f, Kelly, Basso-Schwager reallocation, market's-money, max-drawdown-constrained. 3 equity models (core / total / reduced-total). Definitive Guide = 31 models x 3 equity = 93 combos.
15. **R-multiple simulator LIMITS (torch for our Monte Carlo):** single-trade basis, no temporal dependencies, independence assumption => too-optimistic; scale-in/out breaks R-comparability; blocked/clustering sims show larger dd + vol. Our exp-level sims must respect this.
16. **Mutual-fund myth:** fully-invested mandate => no position sizing possible; Brinson 1991: 91% of PM performance variability = asset allocation = "how much" = position sizing.
17. **"It didn't work" mentality:** forbidden phrase; must be "it didn't work because...". MAE example: fails because (1) losers stopped at MAE that larger stops survive, (2) big winners cut to losses.

## PSYCHOLOGY / PROCESS TORCH
18. "You trade your beliefs about the market" - 200+ written beliefs exercise; trend-following and value-trading are belief systems.
19. Objectives = ~50% of system development; 5 objective types (max goal-prob, max dd-cap, min ruin-prob, max year-end equity, max goal-prob/min worst-dd combo).
20. Worst-case contingency planning: 6 categories (personal emergency, market disaster, equipment/data, life change, discipline, broker); list 100 items x 3 solutions; rehearse. Mental rehearsal daily; **daily debriefing: "did I make a mistake?" -> never-repeat protocol (claimed +20-50%/yr, unverified)**.
21. Trader quadrants (Kiyosaki x Basso): employee-trader works for system, self-employed IS the system (perfectionist, Grail-hunter, usually fails), business-owner OWNS systems (automate everything), investor INVESTS in systems. Right-side = target.
22. Four kinds of exits/1R framing, 25% trailing stop as novice default (equity) or 3x20d-ATR (futures).

## EXTERNAL-CLAIMS SCOREBOARD (all UNVERIFIED)
- Table 4-2 "Holy Grail" forex: $13,688 -> $2,234,472 in 107 days, 103 trades, 88.3% wins, E/SD 1.53, annualized 55,344% - Tharp himself flags unaudited self-report; treat as fiction-tier.
- "People making 1,000%/yr exist" - anecdote.
- 60/30/10 psychology/sizing/system importance split -> revised to 100% psychology claim - rhetorical.
- Daily debriefing +20-50%/yr - plausible mechanism, unverified magnitude.

## RELEVANCE TO BOT
- Market-type classifier (5.53% / 2.87% thresholds, 13-week window) = directly buildable; future: stratify bake results by Tharp market type.
- SQN / E-SD ratio = cheap robustness metric for every bake report (post-deferral, when baking resumes).
- 1%-risk floor + max-drawdown-constrained sizing + per-market-type routing = aligns with house risk doctrine.
- R-multiple ledger discipline = our per-trade %R accounting (grimes g7_59/60) already implements this.
