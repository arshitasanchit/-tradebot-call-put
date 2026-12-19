# exp441 KNOWLEDGE BASE — "KING DAY pe profit kaise banta hai" (deep study, sab sources)

Study date: 2026-12-19. Sources: repo YouTube vault (1,672 transcripts), repo books (Kaeppel/Gatheral ledgers),
internet (SEBI official, Zerodha research, academic JFE paper, India expiry guides). Sab cite ke saath.

## A. PROFIT KE 4 ENGINES (theory — har expiry din inhi se banta hai)

1. **THETA (seller ki income, buyer ka zeher):**
   - Expiry day pe time value din bhar me 0 pe land karti hai. Decay minute-by-minute hota hai.
   - **Zerodha's own NIFTY test (In The Money, Ep.60-61):** din ka decay ~30% morning, ~22% midday,
     **~48-52% AFTERNOON (1:30-3:30 = collapse zone)**. Source: inthemoneybyzerodha.substack.com/p/we-tested-nifty-theta-decay-heres
   - ATM expiry-day option: flat market me **1PM tak 50-60% premium gayab**; 2PM ke baad decay vertical.
     Sources: arthalearn.com, incredmoney.com, stockmojo.in/premium-decay
   - BUYER ke liye: flat market = guaranteed bleed. Buy ke baad har slow minute paisa jalata hai.

2. **GAMMA (buyer ka EKLA hathiyar):**
   - Expiry day ATM gamma MAX — chhota move bhi delta ko turant badal deta hai; position minutes me directional.
   - 0DTE academic: market-maker net gamma intraday realized volatility ka robust predictor
     (Adams et al. 0DTE paper; Cboe gamma-squeezes research).
   - Gamma window: 1PM se pehle gamma acceleration <2x (sirf theta bechna fayda, buyer ke liye ulta).
     Last hour: gamma-flip breakouts pe dealer cascades = fast moves (FlashAlpha 0DTE playbook).
   - BUYER profit = SIRF tab: move > breakeven (premium+costs) AUR FAST (theta khane se pehle).

3. **PINNING / MAX PAIN (seller ki tailwind, buyer ka dushman):**
   - **Ni-Pearson-Poteshman (Journal of Financial Economics 2005):** delta-hedge rebalancing se
     expiry-day closes STRIKE PRICES pe cluster karte hain — academically proven.
   - India: NIFTY close max-pain ke ~50pts andar 35-45% of time — suggestive, reliable NAHI
     (niftypaperpapertrade.in); pin round-strikes pe jyada hota hai (StreetAlpha, ApexVol: "partly, not reliably").
   - BUYER ke against: market expiry ko strike ke paas "kheenchta" hai = OTM buyer ka sabse bada enemy.

4. **VOL CRUSH (IV girna):** expiry din open pe IV high, din bhar girta hai → buyer ko double hit
   (direction sahi ho tab bhi premium IV-crush se kha sakta hai). Natenberg/Kaeppel (repo books) ka core.

## B. KAUN KAMAATA HAI (SACH evidence)

- **SEBI official (Sep-2024, FY22-24): 93% individual F&O traders LOSS me; aggregate ₹1.8 LAKH CRORE.**
  Option buyers sabse bura haal. Source: sebi.gov.in press release + study PDF.
- Sellers: theta income + pinning tailwind, par tail-risk unlimited (humein lena NAHI hai — buy-only hukum).
- **Humara apna data (exp437 day-level + exp438 premium-level 2022-26):** sab buy-side structures
  negative after costs — THEORY SE EXACTLY MATCH karta hai. Fake nahi, consistency proof.

## C. BUYER-SIDE PROFIT KE SIRF 3 RAASTE (theory-backed)

1. **Fast directional move, EARLY (09:15-10:30):** gap-continuation/momentum — gamma > theta jab tak move zinda.
   (EliteAlgo: 10AM OTM 2PM ITM possible; exp438 ka +₹1,584 T1 = sirf yehi tails the)
2. **Cheap lottery, tails (deep OTM):** last-day last-hour sasta lottery, 10x-30x banta hai PAR rare —
   negative EV after costs jab tak tails genuinely fat na ho. (Zerodha varsity EP7: "buying a cheap lottery")
3. **Last-hour gamma-flip momentum:** MM gamma cascades = fast afternoon breakouts (0DTE research).

## D. HUNMAGENIUS METHOD (user-named YouTube system — SACH)

- Video: dzvH5_3y1Ps.txt — "हुमांजिनियस विधि" by **Mahesh Chandra Kaushik** (name = Honma + Genius;
  Munehisa Honma = 1755 candlestick inventor, "Fountain of Gold" book).
- **Kya hai:** WEEKLY candle (Mon-Fri) bullish/bearish direction → NIFTYBEES **ETF cash** me trade.
  Start Friday (kyunki Thursday expiry ke baad nayi weekly series Friday se).
- Rules: **NO stop loss** (index ETF hamesha bounce karta hai uske hisaab se), capital 12 parts,
  har week buy, **3% profit target**, money rotation → ~15%/year claim.
- **CRITICAL SACH: ye system OPTIONS ke liye NAHI hai — khud video me 3 baar bola:
  "we will NOT use this in Nifty options, NOT intraday, NOT futures."** Ye cash-ETF swing system hai.
- **Jo kernels humare use ke hain:** (1) weekly-candle direction filter (higher-timeframe bias),
  (2) chhota fixed target 3% (rotation), (3) capital slicing 12 parts (overload protection).
  Bot 2 ke options context me: weekly-candle direction = king day pe trade/no-trade filter ka candidate.

## E. exp441 TEST DESIGN (theory-derived, PRE-REGISTERED — multiple-testing guard)

Purane 4 (exp438 se): T1 gapdown-PE | T2 dip-CE | T3 straddle | T4 deep-OTM.
NAYE theory-derived tests (10y data pe pehli baar):
- **T5 morning-momentum:** 09:30 tak 30-min move > threshold → same-direction ATM option 09:30→11:30 (gamma window).
- **T6 afternoon-lottery:** 13:00+ deep-OTM (ATM±2-3) entry, expiry settlement tak (sasta lottery, decay-curve derived).
- **T7 pin-measure (free lunch nahi, MEASURE):** apne 10y data pe close-to-strike clustering test —
  pinning India me kitna sach hai khud verify karo (Ni-Pearson-Poteshman ka India version).
- **Entry-window slicing:** har test ko morning (09:20) vs afternoon (13:00) dono me — decay curve kehta hai
  buyer ke liye afternoon = theta death; agar koi edge hai toh morning me hi hoga.
- **Time-stop theory:** holding 13:00 se aage = collapse zone; time-stop 13:00 variant bhi test.

## F. SOURCES LIST
- SEBI: sebi.gov.in PR No.22/2024 (93% loss, ₹1.8L cr)
- Zerodha: inthemoneybyzerodha.substack.com theta-decay test (30/22/48 split); varsity theta chapter
- Academic: Ni-Pearson-Poteshman JFE 2005 (strike clustering); 0DTE vol papers (Adams et al., Cboe)
- India: arthalearn.com, incredmoney.com, oidata.in, marketseasy.in gamma-blast, elitealgo.in
- Repo: yt_transcripts/ 7_dm5yh6RQ8 (Ravi Bhatt masterclass), 5duf8z1o3NQ+T__n_OANVMc (Zerodha EP7/8),
  dzvH5_3y1Ps (Hunmagenius), kmYXItkzyv8 (Sensex hedge); books book2 Kaeppel (26/288 engine-aligned),
  book3 Gatheral ledger
