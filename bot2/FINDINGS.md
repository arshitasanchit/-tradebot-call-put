# BOT 2 "KING DAY" — FINDINGS TILL DATE (exp424 → exp442)
_Ye file har bade finding ka master record hai. Update: exp442 ke baad._

## 1. Kya test hua (poora safar)

| Round | Kya kiya | Result |
|---|---|---|
| exp437 | Day-level 10y king-day test | Buy-side sab negative (costs ke baad) |
| exp438 | Premium-level 2022-26, fixed entries | Sab negative — fixed 09:20 entry = bura |
| exp441a | Web knowledge round | 4 profit engines, SEBI 93% loss study, Zerodha decay split |
| exp441b | Purane 1,672 YT transcripts mine | N1-N12 concepts + 8-test matrix pre-registered |
| exp441c | 33 channels se 22,844/24,223 transcripts (94.3%) | Vault 23,343 files — chocolatemoo+UA jugaad |
| exp441d | Poora vault indexed (91.6M words) | 3,032 rule-sentences |
| exp441e | Har transcript padha (50,461 sentences) | N1-N36 concepts, 12 topic books |
| exp441f | **10 SAAL BACKTEST** (3 stages: kaggle 2020-24 full-chain, dhan 2021-26, zenodo 2017-20) | 845 king days, 3 instruments |
| exp442 | Deep-dive: exit variants, regime filters, cross-source, multiple sweep | X4 exit = game-changer, inventory exhausted |

## 2. FINAL VERDICT (sirf 2 plays zinda)

### 🥇 PLAY #1: BREAKOUT KING (T5-X4) — robust winner
```
1. Sirf king day (NIFTY=Tue, SENSEX=Thu in 2026)
2. 9:15-9:45 box banao
3. 9:45+ pehla 5-min CLOSE box se bahar → ATM buy (CE upar, PE neeche)
4. Target = premium 2x (small account: 1.5x, win-rate 51-62%)
5. Warna C2C (entry-price) pe exit — chhota nuksan (N18)
6. Warna 15:25 pe square-off. 15:15 ke baad kuch naya nahi (N13)
```
- Numbers: **+₹463/trade avg (NIFTY, full costs ke baad)**, 41% win @2x | 62% @1.5x
- Robustness: kaggle 6/6 era-cells + dhan 6/6 + zenodo direction — **12/12 era-cells positive, 3 instruments**
- BN pe bhi kaam karta hai X4 ke saath (-₹268 → **+₹1,021/trade**)

### 🥈 PLAY #2: GAP-DOWN GADDAR v2 (T1-bear50) — secondary
- Gap-down ≤-0.3% + NIFTY 50-DMA ke neeche + sirf NIFTY → ATM PE @09:20, exit 15:25
- +₹686 (kaggle n=15) / +₹1,663 (dhan n=28) — chhota size, low priority
- Purana unconditional gapdown-PE 2017-21 me FAIL tha — filter ke bina mat khelna

### ❌ DEAD (kabhi mat khelna — proof-failed)
- **DIP KA DANA** (dip-CE): kaggle FAIL + bull-filter pe bhi FAIL
- **Straddle buy** (T3): 2/3 sources FAIL
- **Deep-OTM lottery / afternoon lottery** (T4/T6): FAIL
- **BANKNIFTY naked buys**: Stage-A me sab weak (X4 ke saath hi bacha)

## 3. PAISON KA SACH (capital ladder)

| Capital | SACH |
|---|---|
| ₹500-2,000 | ❌ Locked out — ATM premium × lot > capital; jo afford hoga wo losing play hai |
| **₹7,000** | ✅ MINIMUM VIABLE — T5-X4 ka poora stream (208 trades fit) |
| ₹15,000+ | T5-X4 + T1-bear50 dono, comfort |

- Expectation: ~₹187-463/trade × ~40 king days/saal ≈ ₹7.5K-18K/saal (1 lot)
- 40-60% trades FAIL hote hai — losing streaks aayenge; 20% max-loss + no-revenge rules ZAROORI

## 4. Measurements (bonus gyan)
- **Pinning SACH:** 69% expiry-closes max-OI strike ke 1-step andar (44% half-step) — pinning real hai par moderate
- **OI-change vs gap:** r = -0.214 (weak)
- **Theta-rate conflict:** sources disagree (morning vs 3:20 decay) — backtest ne X4-exit ko jeetaya, timing-theory nahi

## 5. Key lessons (#17-#24 + naye)
- #24 rolling-ATM → fixed-strike reconstruct zaroori (dhan data)
- Kaggle symbol month ALPHA (01JUL21); NIFTY lot 25→75 (Dec-24), BN 25→15 (Jul-23)
- Dhan rolling-marks vs kaggle traded-prices: kaggle primary, dhan sirf corroborating
- Zenodo sparse-traded data: sirf fixed-time tests genuine
- Multiple sweep (1.5/2/3x) sab positive = structure asli, single-number cherry-pick nahi

## 6. Data assets (sab DATA_MAP.md me re-download commands)
- Kaggle 6.7G (full-chain 2020-24), Zenodo 2.8G (2017-20), Dhan 1.3G (2021-26), EOD 2015-26, spot 1-min 2015-26
- Vault: 23,343 transcripts + 12 topic books + 50,461 knowledge sentences

## 7. Ab kya bacha (next)
- exp443: BOT2_MASTER.md me ye 2 plays permanent + paper-trade plan
- Angel One SmartAPI keys pending (user side) — live paper trading king days pe
- Bot 1 (SPY) untouched — baseline 94t +2,132.40, Alpaca keys pending

## UPDATE (E7 — user ke sawaal se naya experiment): MULTIPLE TRADES per king day ✅
_User poocha: "din bhar ek hi trade kyu? market to same hai, Bot1 jaisa condition re-read karke 2-3 baar kyu nahi?" — TEST kiya, user SAHI nikla._
- Rule: exit ke baad NAYA box = pichle 30 min ka high-low; agla signal = 5-min close box ke bahar; window 09:50-14:30; max 3 trades/din; same X4 exits (2x target else C2C else 15:25).
- Result: **12/12 era-cells POSITIVE**:
  - NIFTY #1/#2/#3: +441/+397/+357 per trade (eraz: 299/372/681, 213/400/586)
  - BANKNIFTY #1/#2/#3: +1,049/+1,032/+877 (eraz sab positive)
- 90% din 3 trades bane; exits: 801 C2C, 485 target-hit, 1 EOD.
- Din-bhar expectation (1 lot): NIFTY ~₹536/din (~₹21K/saal), BN ~₹1,315/din (~₹52K/saal, bada lot = bada capital).
- FINAL SYSTEM v2: king day pe max 3 breakout trades (fresh 30-min box re-arm), X4 exits. 1-trade limit hata di jata hai — data ne bola.

## UPDATE (E8+E9 — user ke 2 sawaal): sasti premium + pichle din ka market
- **E9 DYNAMIC LOTS (user sahi):** expiry-day ATM premium median sirf Rs38 (NIFTY) / Rs123 (BN) — min Rs5! Same capital me zyada lot = compounding turbo. Sim (max 3 lots, compound): **Rs7,000 -> NIFTY Rs7.8 lakh / BN Rs19.1 lakh** (2020-24, 646 trades, full costs).
- **E8 PREV-DAY DIRECTION (Bot1-style):** with-bias NIFTY +447 vs anti +348 (mild), BN ulti (+889 vs +1,095) — **INCONSISTENT = rule nahi banega.** Pichle din ka direction akele kaam nahi karta; asli "identify" breakout khud karta hai.
- SACH: E9 sim me slippage/execution assume ideal; 3-lot cap conservative; live paper-trade pe verify karna hai.

## PENDING IDEA (user, exp443 ke baad — "let's do it" ka wait)
- **Least-price entry plan:** "din ke sabse saste premium pe kharido — loss kam, profit max." 
- SACH abhi ka: deep-OTM (₹5-20) sasta option TESTED = FAIL (95% zero hota hai). Par ATM ko "din ke cheapest premium point" pe kharidna (premium-dip entry) ABHI TEST NAHI HUA — ye pending experiment hai, system v2 me abhi breakout-time entry hai.
- E9 ne dikhaya: ATM premium median ₹38 (min ₹5) — kam price ka fayda dynamic lots me already hai.

### exp444 (user idea TESTED — verdict aa gaya)
"P DIN KE SABSE SASTE PRICE PE KHARIDO" — TEST HO GAYA. **FAIL.**
Paired test (same option, same exit, sirf entry alag): dip-entry har variant me breakout-entry se KAM kamaya. Bhagwan-mode (perfect dip chunna) pe bhi haara (NIFTY −₹92/trade, BN −₹219/trade). Kyun: sasta premium = girta hua premium; aur entry late = 2x target ka time kam. SACH: sasta kharidna nahi, SAHI SIGNAL pe kharidna hi paisa hai. Breakout entry (System v2) hi king. DEAD PLAY #6.
