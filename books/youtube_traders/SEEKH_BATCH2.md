# YouTube Traders Knowledge Base — BATCH 2 (30 videos: ORB, ICT/order blocks, backtesting, GEX, Minervini, hedge funds)

## Universal rules found

1. **ORB (Opening Range Breakout) — the world's favorite intraday system.** Consensus: first 5/15/30-min range after 9:30 ET open; breakout entry; stop below range; 15-min ORB most popular. LanceB: "ORB long during steady downtrend is far less appealing — alignment between stock, setup, and broader market." Trade with Pat: backtested 1,000x, 79.45% win rate BUT only with **session analysis** (avoid chop windows).
2. **Fake breakout is the #1 ORB killer** (Moving Average channel: "they fake the breakout, grab the stop-losses, reverse"). ICT calls it liquidity grab / turtle soup (Uhl/ICT: false breakout above highs then rip opposite).
3. **Trend filter multiplies any setup** (LuxAlgo backtest: viral strategy 55% win rate → 65% with a simple 200-EMA trend filter). → ENGINE TEST CANDIDATE: regime filter.
4. **Order blocks / ICT**: price is a magnet between liquidity pools (stop-loss clusters); high-probability block = fresh zone + liquidity taken + displacement; 34% WR can break even via R:R 1:3; avoid 1-2min timeframes for entries (Smart Risk backtest: 43% WR, +47%/yr, 10% maxDD).
5. **Curve-fitting is the death trap** (Multi Strat Mark, 1,000 strategies tested): "run test, tweak parameter, filter to best trades" = overfit; the edge that scales is boring; if it trades once a week with 98% WR and 20:1 RR — it's curve-fit. → Validates our plateau/gauntlet philosophy (neighbors, not single best).
6. **Minervini rules** (Uhl interview): never add to a losing trade; 50/80 rule — after a parabolic top, leaders give back 50-80% of the move; wait for base before entry; sell rules beat buy rules for keeping gains. → Engine give-back pool was empty (exp325), tp_pct=8 already harvests.
7. **Hedge fund risk view** (Paolucci/SMB): objective = survive + choose desirable risk; diversify idiosyncratic away, undiversifiable (market beta) remains — hedging via short leg; epistemic risk = everyone watching same indicators. → Engine: SPY-only by design = concentrated beta; sizing is the only risk lever.
8. **GEX (gamma exposure) levels for 0DTE** (Tradytics, Trading Litt): dealer gamma walls = key intraday S/R; near zero edge between walls, edge appears at wall breaks. → TEST CANDIDATE but needs options-chain data (kaggle parquet pending user).
9. **Session analysis beats signal quality** (Pat: session analysis is how the 79% WR survives; trade only high-expectancy windows). → Already structurally true in engine (13:00-close entries, all slices positive).
10. **Two-timeframe rule** (Trader Mayne): HTF for bias/structure, LTF for entry/stop; never one timeframe.

## Score: world-vs-engine (updated)

| Rule | Engine status |
|---|---|
| Regime/trend filter (200-EMA class) | **UNTESTED — top candidate (trend/chop day filter from batch 1 + LuxAlgo backtest evidence)** |
| Fake-breakout protection | Engine enters on pullbacks/confirmations, not raw breakouts — partially structural |
| Curve-fitting discipline | Gauntlet + plateau method ✅ |
| Never add to losers | Engine never adds (no pyramiding) ✅ |
| GEX levels | Blocked on options-chain data (user kaggle) |
| Session windows | Structural ✅ |

## Pipeline note
42 transcripts total (12 + 30), 57 credits left. Batch 3 topics queued: prop firms, scalping discipline, backtesting tutorials, psychology deep-dives, top channel deep-cuts (SMB, Warrior, LanceB, Brad Goh full catalogs).
