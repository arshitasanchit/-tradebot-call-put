# exp441e: DEEP STUDY synthesis — 23,343 transcripts full-read (50,461 knowledge sentences)

Method (SACH): exp441e_deep_study.py ne HAR file 100% padhi, HAR sentence scan
kiya (topic-tag + numbers + times + conditions + buy/sell commands). 50,461
sentences nikle; 12 topic-books (top-2,500 each) repo me staged:
`bot2/harness/data/exp441e_topics/`. Is pass me 5 books line-by-line padhi
(expiry, theta_decay, gap, strike, timing). Baki 7 (straddle, oi_chain, risk,
spread, event, psycho, momentum) staged — next passes me.

## Naye concepts N13-N24 (exp441b ke N1-N12 ke aage)

| # | Concept | Source (channel|video) | Test impact |
|---|---|---|---|
| N13 | **3:15 hard cutoff**: expiry-day pe sab intraday positions 3:15 se pehle close (multiple: OptionSchool, NanditaRai, Groww EOD exit 3:15) | THEOPTIONSCHOOLofficial/vS4wRU6vLVU, NanditaRai/9qgE8qofBz4 | Exit variant: 15:15 cutoff 15:25 ke against |
| N14 | **Gap-day delayed entry**: gap open ke baad settlement ka wait — 9:45-10:00 (extends N2 ka 9:35 delay) | THEOPTIONSCHOOLofficial/komLW4INLWs | T1/T5 entry variant: trigger@9:45 |
| N15 | **First-15-min decay burst, phir flat/range** expiry pe | NanditaRai/Fst5u92yOrA | 9:30-9:45 avoid; fixed entry 09:20 risky |
| N16 | **Pin zone = highest-OI strike + straddle premium** (2 speed-breakers, market in-between expire hone ka chance) | THEOPTIONSCHOOLofficial/SKsg9ppA47c | T7 pin-measure me dono markers use karo |
| N17 | **2-PM straddle-exit rule**: expiry pe straddle/strangle profit 2PM tak aa jaye to book karo | ThetaGainers/GC-KoW7wUTo | T3 exit variant: 14:00 profit-book |
| N18 | **Cost-to-cost (C2C) exit discipline**: trade nahi chal raha to minimal loss ya C2C pe nikal jao | wisetrader2020/NI1DgTxYq1Y | Exit variant: C2C stop for all buys |
| N19 | **Scalping = ATM/ITM only; OTM sirf bade target ke liye** (small target → near money; big target → away) | thetraderoomsss/RMwUsnJB40c, Subasish/djC2hSdNo74 | T4/T6 strike ladder: ATM vs 1-strike vs deep |
| N20 | **5-min breakout close → same-side ATM buy** (Zero-to-Hero setup) | learntradingwithkb/ZuiC6fP38Rk | T5 trigger-entry exact definition |
| N21 | **OTM only on strong momentum/breakout/3PM momentum** | Trader_camohit/Juw7NWs2oHc | T4/T6 condition filter |
| N22 | **Theta rate: 9:15-10:30 heavy, phir slow** (7-DTE me morning theta > afternoon; conflicting: "decay sirf 3:20 ke baad") | Groww/ybRdZNf7zHE vs intradayartist/JfM09XGadxc | CONFLICT note — backtest decay curve hi final judge |
| N23 | **Expiry-day ATM premium 20-30 me decay slow hota hai even volatile din** (deep-OTM hi jalta hai) | Subasish/7cGK_Ouaucg | T4 ke against evidence — honest counter |
| N24 | **Next-expiry on expiry-day = theta enemy se bachav** (TRADINGCAFE ka rule #1) | TRADINGCAFEINDIA/kK-ayoG1kY0 | T6 variant: next-week expiry for holds >2h |

## Purane N1-N12 + 8 tests (T1-T8) ke upar deltas
- T1 (gapdown-PE): entry trigger 9:45 (N14), C2C stop (N18), exit 15:15 (N13).
- T2 (dip-CE): trigger = 5-min breakout close same side (N20).
- T3 (straddle): exit 14:00 profit-book variant (N17).
- T4 (deep-OTM): N19/N21/N23 ke against — sirf momentum-condition ke saath test.
- T5 (morning-momentum): N15 avoid 9:30-9:45 decay burst.
- T6 (afternoon-lottery): 3PM momentum condition (N21), next-week expiry variant (N24).
- T7 (pin): N16 — OI-max + straddle-premium dono markers.
- T8 (OI-momentum): unchanged, Kaggle per-minute OI pe.

## SACH caveats
- Ye sab trader-opinions hai (YouTube), proof nahi — backtest (exp441f) hi judge.
- Multiple-testing trap: matrix pehle se pre-registered, koi baad-me curve-fit nahi.
- 2026 SEBI rules ke baad sirf 2 weekly (NIFTY-Tue, SENSEX-Thu) — wo hi king days.

## N25-N36 (pass 2 — bachi 7 books: straddle, oi_chain, risk, spread, event, psycho, momentum)

| # | Concept | Source | Test impact |
|---|---|---|---|
| N25 | 9:20 short-strangle/straddle rule-based selling (5-10 min settle, decay profit pe exit) | TradingwithGroww/UaQdmqK7SG4 | Sell-side T3 inverse reference |
| N26 | Straddle-vs-VWAP filter: straddle premium VWAP ke neeche = non-directional din | ThetaGainers/2PCXlKwzNms | Directional filter T1/T2/T5 ke liye measurable |
| N27 | Max-OI call strike = resistance, max-OI put = support (write-holders defend karte hai) | Quantsapp/N-X_1ZFkI2w, abhayvarn/Bqd7IwJOkso | T7/T8 markers |
| N28 | OI-shifting: bade move pe sellers unwind → momentum accelerate hota hai | ganeshsharmalive/3R12IWKRFno | T8 OI-momentum mechanism |
| N29 | Scalp SL 10-15 pt (option side), candle-high/low SL; re-entry sirf candle-close ya +10pt bounce pe | hiteshnanwanilive/tYSfSe6e0Lg, rY27kHhOG4Q | SL variants T5/T6 |
| N30 | Trailing SL = candle high/low pe shift after profit | NanditaRai/TE46vids0ZU | Exit variant |
| N31 | Bear-put spread (ATM buy + OTM sell) = slow-move tool; debit spreads low-theta, carry-safe | Quantsapp/SDk738Ft6Xs, vlFgObmP1n4 | GAP-DOWN GADDAR arm design confirm |
| N32 | IV filter: option event se PEHLE sell karo, IV cool hone ke BAAD buy karo | TradingwithGroww/QdHr34Ko_4M | T6 event-variant: post-event entry |
| N33 | Results/budget day = trade mat karo ya momentum ka wait | NanditaRai/Hr8i9Z9KsWs | Event-day exclusion filter |
| N34 | No-averaging, no-early-entry (candle close ka wait, FOMO-entry = naksa); fresh signal pe hi re-entry | learntradingwithkb/9qZ3gimEQpY, UCt6YbtSt7Q | Discipline rules (master ke sath merge) |
| N35 | 3PM profit-booking move: momentum nahi aaya to 3PM tak exit | learnwithmishan/Pf-mexnKWns | Exit variant 15:00 |
| N36 | Groww ka khud ka backtest claim: 90 expiry-day trades = 1,827 pts (~20/trade) put-support-breakdown pe | TradingwithGroww/GgfbSL4mlH4 | Evidence (unverified) — T2 ka support |

## STUDY STATUS: 12/12 books padhi (top layers) ✅ — full corpus machine-read 100%
- Har book top-2,500 highest-signal sentences = corpus ka sabse dense gyan layer.
- SACH: niche layers (lower-scored sentences) bhi vault me safe — exp441f backtest ke baad zaroorat pe dobara mine honge.
