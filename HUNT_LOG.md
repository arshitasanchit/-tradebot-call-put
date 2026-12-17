# HUNT LOG — AUTOPILOT (exp386/387 series)

**Mission: hunt → test → repeat until a strategy beats the bot (Sharpe 1.67, 10y honest rig).**
Rules baked: 1-day lag on close-signals (MAHA-SEEKH #10), costs 1bp/side, stress-fill for options (MAHA-SEEKH #9), wing-cost audit (MAHA-SEEKH #8).

## STATUS: 22 systems tested — ZERO beats bot ✅ (hunt continues)

### Honorable (no alpha, but useful traits)
| System | Trait | Numbers |
|---|---|---|
| 200DMA (exp386) | dd-halver | 6.92% CAGR 99y, dd −51.6 vs B&H −86.2 |
| VIX/VIX3M contango (exp386b) | CAGR +1.4pt | 7.38% CAGR, dd −34.8 |
| MA 50/200 cross (exp387-A) | CAGR +0.4pt, dd −34 | +429.6% 25y |
| PCR vol >1.2 hold5 (exp386c, apna data) | ≈B&H | 8.93% CAGR, dd −48.4 |

### Failures (all tested with honest rig)
| System | Result |
|---|---|
| Connors RSI2 | +127% 25y ❌ |
| Connors Double7s | +205% ❌ |
| Connors 3-5-10 (TPS) | +258%, dd −18.9 (dd-reducer, no alpha) |
| Turn-of-month | era-specific ❌ |
| TSM 12-1 | ≈B&H ❌ |
| Overnight drift | −41% (costs) ❌ |
| Intraday-only daily | −46% ❌ |
| Crabel ORB (10y, 2483 trades) | −37.9% ❌ |
| VWAP mean-reversion (10y) | −36% ❌ |
| Power hour 14:00-15:30 (10y) | −15.6% ❌ |
| Raschke Holy Grail (ADX) | +13.8% 25y ❌ |
| Fisher ACD | −92.7% ❌ |
| Pairs SPY/QQQ z-60 | −58.9% ❌ |
| Turtle 20/55 | +71% ❌ |
| Sector rotation top-2 (9 ETFs) | +23.5% ❌ |
| Abraham ATR trend | +198.5% ❌ |
| RSI2 + VIX<20 filter | +58.4% ❌ |
| Zweig-proxy sectors | +2.9% ❌ |

### Untested (data/source pending)
- Dual momentum SPY/IEF — IEF fetch suspicious (0 trades bug) — FIX+RETEST
- Zweig classic — NYSE adv/decline history free me nahi milta (Barchart paid, Yahoo ^ADV dead)
- PCR z-score variants — tested, weak; OI-based PCR variants — PENDING
- Reddit/forums harvest round — PENDING (wallstreetbets-signal quality low, academic subs better)

### Queue (next rounds)
1. FIX dual-momentum fetch, retest
2. PCR OI-ratio variants (chains me OI hai)
3. Reddit r/algotrading / r/quant top strategy threads harvest → test
4. MA 50/200 + VIX-contango COMBO overlay (dd-stack idea)
5. Bot ke signals pe 200DMA position-sizer (bot quality × regime filter)
