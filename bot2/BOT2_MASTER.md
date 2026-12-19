# BOT 2 MASTER — "KING DAY" 🎯👑
### (Bot 2 ka official master strategy — FIXED 2026-12-19, user-ratified)

## Naam
**KING DAY** — sirf expiry-din trade, baaki dino chutti. 👑

## Strategy (2 candidate arms — dono buy-only, debit-only, margin NAHI chahiye)

### ARM-1: "GAP-DOWN GADDAR" (12y-verified candidate)
- **Kab:** Spot pichle close se ≥0.3% NICHE khule (gap-down)
- **Kya:** ATM PE BUY + (ATM−300) PE SELL (bear-put spread), 09:20-09:25 entry, 15:20-15:29 exit
- **Capital:** ₹1,200-4,000/lot | **Max loss:** spread debit + costs (~₹2,200)
- **Evidence:** 2023 1-min: +₹98/din (n=77) | 12y EOD proxy: +₹62/din (n=449), tail −₹1,942

### ARM-2: "DIP KA DANA" (expiry-day special, exploratory)
- **Kab:** DIN KE ANDAR spot day-open se ≥0.3% gire + shaant market (range < rolling-median)
- **Kya:** ATM+300 CE BUY next-bar, 15:25 exit | Expiry-din variant: 09:20 me deep-OTM 0.5% CE/PE
- **Capital:** ₹300-1,500/lot | **Max loss:** premium (~₹500-1,135)
- **Evidence:** 2023 1-min: +₹110/din (n=124, wr 31%) | Expiry-day OTM: +₹580-1,280 (n=12, EXPLORATORY)

## HUKUMNAAMA (FIXED rules — todne ki permission kabhi nahi)
1. **Sirf BUY-side.** Short/SELL-leg margin (₹1.2L+) wale structures Bot 2 me KABHI nahi.
2. **Overnight NAHI** — sab trades 15:25-15:29 pe band. (Bot 1 ka IC-intraday lesson)
3. **Sirf expiry din** Arm-2 ke expiry-variant ke liye; Arm-1 gap-down par har din eligible.
   **3A. TRADE DIN FIXED (exp435b FINAL, SEBI-proof): sirf TUESDAY (MEGA KING — NIFTY weekly + 218 stocks monthly) aur THURSDAY (KING #2 — SENSEX weekly, ₹500 fit).** Mon/Wed/Fri = koi trade NAHI (Arm-1 gap-down bhi in dino pe skip — 2023-era "har din" eligibility 2026 me legal nahi bacha, SEBI single-weekly rule). Teesra koi din LEGALLY possible nahi (SEBI circular May-2025: monthly sirf Tue/Thu). Ye rule todne ki permission KABHI nahi.
4. **Position-size:** ek trade ka max loss = account ka 20% se zyada nahi. ₹500-account me ek hi lot.
5. **No doubling after loss, no revenge trade.** Miss hua trade = miss hua, chase nahi.
6. **SACH ledger:** har trade log hoga (date, entry, exit, PnL, reason). Fake number kabhi nahi.
7. Costs model fixed: brokerage ₹20/leg + 0.05% exch + 0.0625% STT-sell + 18% GST.

## STATUS (SACH — jhoot nahi likhenge)
| | |
|---|---|
| Abhi | **MASTER-CANDIDATE** — data-backed par poora proof PENDING |
| Verified | Arm-1: 12y direction ✅; Arm-2: 2023 only (n=12/124) ⚠️ |
| Proof baaki | NIFTY-weekly 1-min data (52 expiry din) hunt → verify |
| Phir | Paper trading 1-2 mahine (₹0 risk) → pass ho tabhi asli paisa |
| Bot 1 jaisa banne se pehle | ~55 crore variants ka patience chahiye — 2 session/me se nahi hota, LAMBI race hai |

## Kaun banega khaan (comparison — SACH)
| | Bot 1 (SPY) | Bot 2 (India) |
|---|---|---|
| Master | 55 bakes, 12y verified | KING DAY — 2 arms, verification chalu |
| Data | SPY 30y + options 13y + 1-min | India 12y EOD + 2023 1-min |
| Sharpe | 1.67/12y ( undefeated) | NOT YET — abhi candidates |
| Capital | $10k+ engine | ₹500-7,000 se start possible |

**Master banne ki definition:** 52-weekly-expiry verify + paper-positive + 3 mahine clean log. Tab tak ye DOCUMENTED CANDIDATE hai — aur ye bhi ek SACH hai jo repo me permanent hai.

## KING DAY CALENDAR (FIXED 2026-12-19, SEBI rules verified)
- **TUESDAY = King Day #1:** NIFTY weekly (NSE). Lot 75. Deep-OTM ₹750-1,500/lot.
- **THURSDAY = King Day #2:** SENSEX weekly (BSE). Lot 20. Deep-OTM **₹300-600/lot — ₹500 start ka asli rasta**.
- Monday/Wednesday/Friday/Saturday: KOI EXPIRY NAHI — trade nahi, chutti.
- BANKNIFTY/FINNIFTY/MIDCPNIFTY: ab MONTHLY-only (last Tuesday) — weekly khatam (SEBI).
- ~100 king days/saal = 52-day proof target asani se cover hoga.

## KING DAY CALENDAR — DEEP RESEARCH (exp435, 2026-12-19 web-verified)

Sirf index nahi — SAB expiry instruments check kiye:

| Instrument | Exchange | Frequency | Expiry Day | Bot 2 verdict |
|---|---|---|---|---|
| NIFTY 50 | NSE | WEEKLY | har TUESDAY | KING #1 ✅ |
| ~218 F&O stocks + BANKNIFTY/FINNIFTY/MIDCPNIFTY/NXT50 | NSE | Monthly | last TUESDAY (same din) | Tuesday = MEGA KING (220+ instruments) |
| SENSEX | BSE | WEEKLY | har THURSDAY | KING #2 ✅ (₹500 fit) |
| SENSEX50 + BANKEX | BSE | Monthly | last THURSDAY (same din) | Thursday liquidity boost |
| USDINR (+ currency pairs) | NSE | Monthly | 2 working days before month-end (FLOATING) | OUT — fixed day nahi, lot bada |
| GOLD/SILVER/CRUDE/NATGAS options | MCX | Monthly | per-commodity scattered (~16th/23rd/month-end) | OUT — lots bade (₹500-7k budget se bahar) |

**FINAL HUKUM:** Bot 2 sirf TUESDAY + THURSDAY trade karega. Baaki din = data/plan/review. Naye fixed king days ka koi legal raasta nahi bacha (SEBI single-weekly rule) — ye FINAL hai, fantasy nahi.

Sources: quantsapp.com/expiry-calendar, quantpower.tech/fo-expiry-calendar, nseindia.com (currency contract specs), algotest.in/blog/mcx-expiry-dates, groww.in/blog/f-and-o-monthly-expiry.
