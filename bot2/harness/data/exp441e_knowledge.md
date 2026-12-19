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
