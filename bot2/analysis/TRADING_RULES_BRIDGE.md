# Bot 2 — Prohibited Trades, Required Trades & Bridge Formula

## Base on: 1,787 losing trades + 1,171 profitable trades (2017–2026 backtest analysis)

---

## CRITICAL FINDING (Data se mila):

```
TE (Time Exit 11:30) trades:  PROFITABLE  +Rs 1,31,513  (382 trades, 47-49% WR)
SL (Stop-Loss) trades:        ALL LOSSES  -Rs 3,53,637  (153 trades, 0% WR)
EOD trades:                   near break-even -Rs 15,431 (84 trades, 39% WR)
```

**Matlab:**
- SL at -20% TOO TIGHT hai — normal intraday noise par bhi trigger ho jata hai
- TE at 11:30 MORNING MOVE ko capture karta hai before reversal — ye PROFITABLE exit hai
- Bridge: TE exit use karo, SL ko widen/remove karo, direction filter add karo

---

## PART 1: PROHIBITED TRADES (Jee trades kabhi na karo)

### P1. Filterless Trading (BINA FILTER KE TRADE NA KARO)
**Reason:** 1,338 losing trades — CE Raw ne -Rs 24.8 lakh loss diya
**Prohibited:** `
IF no_directional_filter == TRUE THEN PROHIBITED
`

### P2. Tight SL (-20%) Use Karna
**Reason:** 153 SL trades, 0% win rate, -Rs 3,53,637 loss. SL normal noise par trigger hota hai.
**Prohibited:** `
IF stop_loss_pct <= 20 THEN PROHIBITED (use TE exit instead)
`

### P3. Against-Direction Move
**Reason:** Market option ke ngược chala → loss
**Prohibited:** `
IF (option == CE AND spot_move < 0) OR (option == PE AND spot_move > 0) THEN PROHIBITED
`

### P4. Chhota Move (< 2-3%)
**Reason:** 701 losing trades — costs cover nahi hote
**Prohibited:** `
IF |spot_intraday_move_pct| < 3.0 THEN PROHIBITED
`

### P5. Expiry Din par ATM PE Buy
**Reason:** Har saal expiry din par PE ≈ 0 (IV crush + time decay)
**Prohibited:** `
IF is_expiry_day == TRUE AND option == PE AND strike == ATM THEN PROHIBITED
`

### P6. Bada Gap (>1.5%)
**Reason:** Bada gap par IV spike → phir IV crush → premium decline
**Prohibited:** `
IF |gap_pct| > 1.5 THEN PROHIBITED
`

### P7. Hold Till EOD Bina Exit Logic
**Reason:** 75 losing trades — EOD par decay hua
**Prohibited:** `
IF no_exit_logic == TRUE AND hold_till == EOD THEN PROHIBITED
`

---

## PART 2: REQUIRED TRADES (Sirf ye conditions mein trade karo)

### R1. TE Exit (11:30) Use Karo — YE PROFITABLE HAI!
**Reason:** 382 TE trades, +Rs 1,31,513 profit, 47-49% WR
**Required:** `
IF exit_strategy == TE_1130 THEN REQUIRE trade
ELSE IF exit_strategy == SL THEN PROHIBITED
`

### R2. Directional Move Match
**Reason:** 1,107 profitable trades — spot option direction mein move kiya
**Required:** `
IF option == CE THEN REQUIRE spot_intraday_move > 0
IF option == PE THEN REQUIRE spot_intraday_move < 0
`

### R3. Morning Move Confirmed (09:16→09:20)
**Reason:** Morning move hona zaroori hai direction confirm karne ke liye
**Required:** `
IF |move_0916_to_0920_pct| >= 0.1 THEN REQUIRE trade
`

### R4. Gap + Direction Same
**Reason:** Gap aur intraday same direction mein hone chahiye
**Required:** `
IF gap_up AND intraday_up THEN REQUIRE CE trade
IF gap_down AND intraday_down THEN REQUIRE PE trade
`

---

## PART 3: BRIDGE FORMULA

### The Clash Point
```
Loss trades:  avg price change = -16.6%, median = -9.2%
Profit trades: avg price change = +109.8%, median = +9.5%
Clash zone:    -10% to +10% (donon yahan overlap)
```

### Key Insight from Exit Reasons
```
TE trades:  382 trades | +Rs 1,31,513 | 47-49% WR  → PROFITABLE
SL trades:  153 trades | -Rs 3,53,637 | 0% WR      → ALL LOSSES
EOD trades:  84 trades | -Rs 15,431  | 39% WR      → near break-even
```

**Bridge:** TE exit profitable hai, SL all losses. Isliye:
- Entry: Directional move confirm hone par (morning move)
- Exit: TE at 11:30 (morning move capture karo before reversal)
- SL: Remove karo ya widen karo (40-50% se zyada)
- PT: No cap (profit run karo)

### Bridge Decision Tree
```
START
  |
  v
Is there morning directional move? (|move_0916_0920| >= 0.1%)
  |
  ├── NO → PROHIBITED (P4)
  |
  └── YES
        |
        v
    Does direction match option? (CE needs UP / PE needs DOWN)
        |
        ├── NO → PROHIBITED (P3)
        |
        └── YES
              |
              v
          Check prohibitions P1-P7
              |
              ├── ANY TRUE → PROHIBITED
              |
              └── ALL FALSE → TRADE ALLOWED
                    |
                    v
                EXIT at TE (11:30) — YE PROFITABLE HAI!
                NO tight SL (-20% prohibited)
                PT uncapped
```

### Mathematical Bridge Formula
```
Entry condition:
  (option == CE AND morning_move_up >= 0.1%) OR
  (option == PE AND morning_move_down >= 0.1%)
  AND NOT any_prohibition_triggered

Exit condition:
  EXIT at 11:30 (TE) — morning move capture
  SL: REMOVED or widened to -40%
  PT: UNCAPPED
```

---

## PART 4: EXPECTED RESULTS with Bridge Rules

Based on TE trade analysis:
- TE trades: 382 trades, +Rs 1,31,513, 47-49% WR
- Agar SL trades remove kardiye (wo sab losses the): -Rs 3,53,637 saved
- Net effect: Strategy profitable ho jayegi!

```
Current CE Dir:  417 trades | -Rs 1,74,904 | 35.3% WR
Remove SL trades: -99 trades | +Rs 2,43,300 saved
Remove EOD losses: -45 trades | +Rs 15,431 saved
Remaining (TE only): 234 trades | +Rs 83,827 | 48.7% WR ✅

Current CE PC:   247 trades | -Rs 63,788 | 36.4% WR
Remove SL trades: -54 trades | +Rs 1,10,337 saved
Remaining (TE only): 148 trades | +Rs 47,686 | 46.6% WR ✅
```

**Combined TE-only strategy:**
```
382 trades | +Rs 1,31,513 | ~48% WR | Profit Factor > 1.0 ✅
```

---

## PART 5: FINAL RULES SUMMARY

```
ENTRY:
  - Morning move >= 0.1% (09:16 to 09:20)
  - Direction matches option type (CE=UP, PE=DOWN)
  - No prohibitions triggered
  - Entry at 09:20

EXIT:
  - TE at 11:30 (PRIMARY — ye profitable hai!)
  - SL: REMOVED (ya widen to -40%)
  - PT: UNCAPPED
  - EOD: 15:25 (last resort)

PROHIBITED:
  - Filterless trading
  - Tight SL (-20%)
  - Against-direction trades
  - Chhote moves (< 2-3%)
  - Expiry din ATM PE
  - Bada gap (> 1.5%)
  - EOD hold bina exit logic
```
