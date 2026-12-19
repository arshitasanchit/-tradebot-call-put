# exp435 — KING DAY DEEP RESEARCH (poora record, 2026-12-19)

User order: "deep research kyuki sirf inka na dekho — aur bhi stocks hote hai jinka expiry ho sakta hai."
Yahan SAB kuch record hai jo web-search se nikla — 6 searches, 7 sources. Kabhi dobara search na pade.

## 1. NSE — Index + Stocks
- NIFTY 50 weekly options: har TUESDAY (SEBI single-weekly rule, effective 1-Sep-2025).
- All NSE monthly contracts: BANKNIFTY, FINNIFTY, MIDCPNIFTY, NIFTYNXT50 + **~218 single-stock F&O options** → **last TUESDAY of month** (holiday ho to previous trading day).
- Stock-weekly options 2024-25 me SEBI ne discontinue kar diye (sirf 1 benchmark index per exchange weekly rah sakta hai).
- BANKNIFTY/FINNIFTY/MIDCPNIFTY weekly bhi 20-Nov-2024 se band (NSE circular FAOP64506).
- **Verdict: Tuesday = MEGA KING** — us din 220+ instruments expire = India ka max-liquidity expiry day.

## 2. BSE — Index + Stocks
- SENSEX weekly options: har THURSDAY. Lot 20 (Dec-2026), 25 (Jan-2027+).
- BANKEX + SENSEX50 stock/index options: MONTHLY, last THURSDAY (same din).
- **Verdict: Thursday = KING #2**, SENSEX weekly ke saath stock-monthly liquidity bonus.

## 3. Currency (NSE)
- Weekly currency derivatives: SEBI ne discontinue kiye.
- USDINR (+INR pairs) options: MONTHLY, expiry = **2 working days before last business day of month, 12:30pm** (NSE contract specs) → FLOATING din (Tue/Wed/Thu me koi bhi).
- Lot = USD 1,000 → ₹500-7,000 budget ke liye OUT.
- **Verdict: fixed king day NAHI banta — OUT of Bot 2.**

## 4. MCX — Commodity options
- GOLD/SILVER/CRUDE/NATGAS options: MONTHLY, **per-commodity ALAG din** (Dec-2026 example: crude options 16th, futures 18th; natgas options 23rd; gold ~month-end 31st).
- Koi fixed weekday NAHI — scattered mid-month days.
- MCX weekly commodity options 2026 me CONFIRM NAHI (CME US weekly ≠ MCX India — CME ka result galat source tha, ignore).
- Lots bade (gold 100, crude 100) → ₹500-7k budget se bahar.
- **Verdict: OUT of Bot 2.** Future seed: mid-month expiry days pe NIFTY behavior alag hota hai kya (exp-later).

## 5. FINAL SACH
- Naya FIXED expiry weekday koi NAHI bacha — SEBI single-weekly rule FINAL hai. Fantasy nahi, reality.
- **Bot 2 hukum: sirf TUESDAY (MEGA) + THURSDAY (₹500 fit) trade.** Mon/Wed/Fri = data/plan/review din.

## Sources (web-search verified 2026-12-19)
1. quantsapp.com/expiry-calendar — NSE 218 stocks monthly last-Tuesday
2. quantpower.tech/fo-expiry-calendar — BSE Bankex/Sensex50 last-Thursday
3. ezyoptions.com/education/expiry-days — NIFTY Tue / SENSEX Thu
4. strota.in/india-expiry-schedule — 2026 SEBI rules
5. algotest.in/blog/sensex-expiry-day — SENSEX lot 20→25
6. nseindia.com/static/products-services/currency-derivatives-contract-specification-inr — USDINR 2-working-days-before-month-end @12:30pm
7. nseindia.com circular FAOP64506.pdf — BANKNIFTY/FINNIFTY/MIDCPNIFTY weekly discontinuation
8. algotest.in/blog/mcx-expiry-dates — MCX crude 16th/natgas 23rd Dec-2026
9. groww.in/blog/f-and-o-monthly-expiry — Sensex50/Bankex monthly

Files updated: bot2/BOT2_MASTER.md (calendar table), bot2/harness/data/exp435_expiry_calendar.json, bot2/HUNT_LOG.md, bot2/harness/STATE.json.
