# JOURNEY.md — PICHLI SAARI CHAT KA POORA RECORD (exp1 → exp112)

> **Yeh file poore journey ka transcript-level summary hai** — har round, har number, har seekh.
> **69%-ERA CONTEXT YAHIN PRESERVED HAI.** Fresh chat me sabse pehle STATE.json → RESTORE.md → CHECKPOINT.md →
> is file → harness/README.md → config.example.yaml padho. Phir experiments wahin se aage badho.
>
> 🎉 **RECOVERY EVENT (undo+redo round, user order: 'last two experiments undo, pichli rules se redo'):**
> exp111+exp112 REVERT kiye gaye, aur **69.2% baseline OFFICIALLY RESTORE ho gaya** — exp112 ki
> Nov-30-tak fetch se Nov 25 tak trim karke original window banaya, official stack ne EXACT
> `26 trades net +5598.75 win% 69.2 dd -17.19 boosted 6` reproduce kiya. Canonical window:
> **Sep 4..Nov 25, 58 trading days, 4505 bars** (repo me committed). Nov 26 = Thanksgiving
> holiday, Nov 27 ka -140.20 loss trade recovery-window me nahi hai — wahi difference tha.
> exp112 ka scan naye-restored baseline pe RE-RUN hua — verdicts EXACT same (ZERO bakes).
> Neeche wala 66.7% imaandari-note ab HISTORY hai — official baseline wapas 69% era ka hai.
>
> ⚠️ IMAANDARI NOTE (69 vs 66.7): 69.2% WR **purane (lost) data window** (Feb–Apr era, 26 trades, dd -17.19) ka
> number tha. Wo /tmp data sandbox reset me ja chuka hai — wapas laana IMPOSSIBLE. Naya canonical window
> (Sep 4 – Nov 30, yfinance, repo me committed) par same stack **66.7% WR / +5458.55 / 27 trades** deta hai.
> Shift ka exact reason debug-proved: **sirf ek extra trade (-140.20, Nov 27)** naye window me aaya —
> 5598.75 - 140.20 = 5458.55 ✓. Ye regression NAHI hai — denominator effect. Stack ek-ek tinka same hai.
> **Baseline comparisons ab hamesha naye canonical baseline se** (+5458.55 / 66.7% / -89.88 units / 27 trades).
> dd units = percent×100 (journey convention): -89.88 units = -0.90% actual.

---

## ERA 1 — BOT BUILD (exp0 se pehle)

- User ne Instagram reel + screenshots diye → **naya repo bana**: `arshitasanchit/-tradebot-call-put` (naam me leading dash hai — asli repo naam).
- Dono user-strategies implement + **confluence rule**: dono strategies agree karein TABHI trade.
- Stack: Python, pytest, `tradebot/` package (`smart_exit.py`, `risk.py`, `indicators.py`, `backtest.py`, `strategy.py`, `confluence.py`, `broker/paper.py`), `run.py` + `config.example.yaml`.
- **Android conversion**: Kivy/Buildozer-style source conversion delivered (`android/`, `apk/`); APK build PARKED (Buildozer sandbox me poora nahi chalta — user machine pe build hoga).
- **Delivery rule**: sandbox me git remotes BLOCKED hain. Push hamesha full URL se:
  `git push https://github.com/arshitasanchit/-tradebot-call-put.git master`
- Kaam-branch SIRF `master` (default `main` stale/exp67-era hai — use mat chhedo).

## ERA 2 — BACKTEST HARNESS

- Standard harness bana: **SPY 60d, 5m bars** (`/tmp/spy_60d_5m.csv`, ET timezone, hours 9–15) + **breadth** (`/tmp/breadth_5m.json`, 12 ETFs → `breadth_pos_frac`/`neg_frac` via `fracs_for()`).
- Broker: `PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")`.
- Master harness: `run(label, box_th, ign_th, mult, fl_th, fl_mult, mp_th, mp_mult, gh_mult, riskx=None, **fx)`; `riskx` dict → AdaptiveRiskManager overrides; `fx` → SmartExitConfig overrides. **Ab canonical copy repo me: `harness/verify84b.py`** (sab baked mults via riskx, kuch hardcoded nahi).
- Official invocation: `harness/official_stack.py` → `run_official()` → RX (16 mults) + BASE + POS(3.434, 1.235, 2.0, 1.986, 2.0).
- **DATA EVENT (exp112)**: original /tmp data reset me LOST → **yfinance fallback WORKS** (keys-free, 2026-dated ET data, `droplevel(1)` MultiIndex) → fresh window **2026-09-04..2026-11-30, 4623 bars** + 12 breadth ETFs → **DONO repo me committed** (`harness/data/`). DATA DUTY fulfilled. Restore: `python harness/setup_data.py --from-repo`.

## ERA 3 — INDICATOR EXPERIMENTATION (exp2 → exp103 bulk)

- exp2→exp111 scan era: **32 bakes total (30 active after exp103 audit)** through exp107.
- Baked family (names user ke diye, Hinglish metaphors): flash-sale sizing, min_flags=1, chumbak/round-near 2.5x, secret-handover 2.5x, bullseye 5x (th 0.3), gas-ignite 2x, crook-up 2x, operator 2x, gamma-expiry 2x, delta-fade 2x, va-breakout 2x, tight-cross 1.5x, crowd-rush 2x, gap-dn 2x, block_call_after 13.5, min_truth_score 3, rsi_block 75/25, **doji 2x (bake #31)**, **no-CSD 2x (bake #32)**.
- **exp102 KEY LESSON (sabse badi seekh)**: Stoch RSI scan estimate +5132/81.8% WR tha, par engine verify pe blocking se poora trajectory cascade → +1891.17, dd -18.43 = FAIL. Engine `_stoch_rsi_state` scan-math se byte-identical tha — pure cascade effect. **SEEKH: scan-side blocking estimates on small n LIE; ENGINE IS GROUND TRUTH.** Isliye engine verify mandatory hai BAKE BAR me.
- **exp103 ENGINE BAKE-AUDIT** (user-requested): saare 30 bakes ka stack-minus-one audit → 17 KEEP re-verified, 2 dd-protectors documented (min_truth_score: -273 net but dd -48→-17; block_call_after: -155 net but dd -90→-17), **2 UN-BAKED** (tpo_single 2x: -19.39; consec_loss 1.5x: exact no-op). Interaction seekh: 4 suspects combined un-bake → +4957 (individual deltas don't sum).
- **69%-ERA BASELINE TIMELINE** (purane window pe):
  - post-exp103: **+5096.13 / 69.2% / -17.19**
  - exp104 (doji 2x bake #31): **+5232.36 / 69.2% / -17.19**
  - exp107 (no-CSD 2x bake #32): **+5598.75 / 69.2% / -17.19 / 26 trades** ← 69%-era ka final official number

## ERA 4 — ROUNDS exp104 → exp112 (har round ka record)

### exp104 — candlestick-reading video (7 concepts) — **1 BAKE**
- **BAKE #31: doji/indecision 2x** — video claim INVERTED (video: doji pe trade mat karo; data: doji-last entries 5/5 WINS avg +361). Engine verify 2x/3x/4x → +5232.36/+5358.26/+5484.72, dd exactly -17.19; bullseye-independent contribution +126.
- Rejects: strength-candle (holds monsters +1039/+1254), flat-top/bottom, engulfing (n=2 0/2), pin-bar (no edge), demand-zone retest (n=0), speed comparison (volatility-magnet).
- Commit `cc806cb`.

### exp105 — psychology/mental-game video — **ZERO bakes**
- Bot already passes har mechanical rule: revenge trade (loss ke 15min andar entry) n=0, 2-loss days n=0, 3rd+ trades/day n=0, re-entry within 15min n=0.
- 1-loss-day-stop would remove +956 doji-boosted win. 2:1 R:R via tighter SL (27→13.5→9.0) EXACT no-op (stop 60d me kabhi trigger nahi hota). Morning contract/journal/desk-leave = human rules N/A.
- Commit `7e82746`.

### exp106 — Ty Reynolds roadmap video — **ZERO bakes**
- 200 EMA bias claim INVERTED (anti-EMA entries 60% WR positive +1826 with +1039 monster; with-EMA side holds both top monsters).
- ORB aligned 3/3 but holds +1273.88 = biggest monster (monster-check reject). Day-of-week INVERTED (Mon 5/5 100% WR +741; koi net-negative day nahi). FVG variants covered (exp79/96/100). DXY/USDT.D/BTC.D no data. 1R-2% sizing = wholesale change unjustified.
- Commit `24c2917`.

### exp107 — TTrades top-down video — **1 BAKE**
- **BAKE #32: no-CSD 2x** — CSD (change in state of delivery) claim INVERTED: WITH fresh CSD WR 56.2% (n=16, holds 3 monsters), WITHOUT CSD WR 90.0% (n=10, avg +150.67, monster-free max +316). Direction-split: CALL 5/5 +754 / PUT 4/5 +752. Engine: 2x → +5598.75 (+366.39), 3x → +5917.63 monotonic, dd -17.19.
- Rejects: NWOG (volatility-magnet), prev-day bias (negligible), 0.5-wick rule (n=1), propulsion block (exp96), 3-TF (exp97/100).
- Commit `d1df1d9`.

### exp108 — Sweeps & Displacements video — **ZERO bakes**
- Sweep-align WR 80% vs anti 50% real-looking THA, par direction-split ne maara (separation sirf PUT side n=4 holding +956 #3 monster; CALL n=1). Teesra sweep-family rejection (exp95/96 ke baad).
- Displacement n=2 one-sided (PUT +1303.50 NAYA TOP MONSTER; CALL -15.44). 200-EMA/ILM/ORB covered (exp106/107).
- Commit `bbeaa03`.

### exp109 — Umar Ashraf risk-management video — **ZERO bakes, 1 BADA HONEST FINDING**
- Per-trade planned risk measured: **median 20.92%, max 27.00%, min 0.20%** (video ka 1-2% rule se 10-25x zyada) — par realized losses TINY (worst -18.08, worst R-mult -0.08) kyunki **stop kabhi trigger nahi hota**.
- Risk-cap curve (engine, WR identical 69.2%): 2% cap → +343.63 (93% cut), dd -15.39 (sirf 1.8pts better); 5% → +950.40/-14.89; 10% → +1934.31/-17.74 (dd WORSE).
- **KEY INSIGHT: max-dd cumulative givebacks se banta hai, single-trade risk se NAHI.** 1-2% rule = Stage-A capital-preservation profile for REAL MONEY — documented as USER DECISION, NOT baked. Daily-cap 2%/1% exact no-op.
- Scan impl (reuse ke liye): planned risk = `stop_loss_pct/100 × premium × 100 × qty / pre_buy_balance × 100`; `pre_bal = broker.balance` BEFORE `buy_option` (balance post-deduction hota hai).
- Commit `63c9318`.

### exp110 — SMC masterclass video — **ZERO bakes**
- Structure concepts = **volatility-magnets** (doni directions positive). **BOS claim INVERTED**: align WR 54.5% vs anti 87.5%. Z_sup n=2 monster-free but too small → observe-list.
- Commit `1d45f30`. (Is round ke baad SANDBOX RESET hua — /workspace + /tmp wipe. Recovery: repo re-clone, master branch, /tmp harness files lost.)

### exp111 — Ewen Collier ILM + ORB video — **ZERO bakes**
- ORB skip-day filter (2.5h me no breakout → skip day) = **EXACT NO-OP (n=0)**. ILM = sweep+FVG+IFVG combo — teeno components pehle reject (covered-reference). ORB covered exp106. Fib SD stop/targets untestable (fixed design).
- Reset se pehle mile scan111 results use kiye; fresh sandbox me tests re-run: 110/110. Commit `30a1816`.

### RESUME-KIT + SELF-BOOTING SYSTEM (housekeeping rounds, exp112 se pehle)
- `harness/verify84b.py` (canonical engine harness, friendly data guards), `harness/official_stack.py` (RX/BASE/POS + run_official), `harness/setup_data.py` (--from-repo / --fetch-yf / --fetch), `harness/README.md`, `harness/data/README.md` (DATA DUTY), `harness/scan_template.py`, `harness/STATE.json`, `harness/bootstrap.py` (one-command auto-setup), `AGENTS.md` (auto-applying standing rules), `RESTORE.md` (gaps-and-restore master), CHECKPOINT.md me ROUND-CLOSE RULE + resume section, README boot section.
- Commits: `bc948f6`, `907a5c8`, `c9fcd51`, `11c9ec5`, `c6a44a6`, `9875cf7`.
- FRESH-CHAT SIMULATION PASSED: gh clone → checkout master → pip install → pytest 110/110 → setup_data self-documenting → friendly errors.

### exp112 — Craig Percoco TradingView tutorial — **ZERO bakes + DATA RESTORATION MILESTONE**
- Video 90% UI/UX = bot N/A. Covered: FVG (exp79/96/100/106), SMC BOS/CHoCH (exp110), multi-TF (exp97/100), position-size (exp109), RSI 75/25 gate (baked), paper trading = bot ka apna PaperBroker.
- **DATA RESTORED via yfinance** → NAYA OFFICIAL BASELINE: **+5458.55 / 66.7% / -89.88 units / 27 trades** (debug-proved: ek extra -140.20 loss Nov-27 11:10; dd -89.88 units = -0.90% actual, -140.20/15598.75 = -0.898% exact).
- Scan: Fib-0.618 pullback n=1 untestable; RSI divergence DIV_bull_call n=2 2/2 +268.24 monster-free but too small (observe-list); DIV_bull_anti holds +956.65 #3 monster → reject.
- ROUND-CLOSE RULE followed poora: STATE.json + CHECKPOINT.md + RESTORE.md (A1 SOLVED) + config.example.yaml + harness READMEs. Commit `feb0191`.

## MONSTER-CHECK LIST (scan stage pe in trades wale sets = leverage not edge = reject)

`+956.65` (#3) · `+1039.37` · `+1273.88` (biggest) · `+1303.50` (top, displacement PUT)

## OFFICIAL BAKE BAR (8 steps — HAR BAKE KE LIYE MANDATORY)

1. Scan full current stack: n/WR/net/avg + full pnl lists + monster-check
2. Direction-split: doni directions win = volatility magnet → reject
3. **Engine verify MANDATORY** (scan estimates lie — exp102)
4. Stack-minus-one contribution check (dead-weight = un-bake candidate, exp103)
5. Interaction check (individual deltas don't sum, exp103)
6. dd bar: **net rises AND dd not worse** (naye baseline pe dd bar = -89.88 units); dd-protectors allowed
7. Rejected wirings disabled-by-default (0.0/false/1.0) + tests
8. Re-audit/re-baseline duty — bake contributions stack-dependent hain

## COVERED CONCEPTS (dobara mat test karo — reference de ke reject karo)

FVG variants (79/96/100/106) · order blocks/propulsion (96) · sweeps (95/96/108/110) · 200 EMA bias (106) · temporalidades/3-TF/multi-TF (97/100) · h4_align + 4H candle (100) · session blocking (101) · Stoch RSI (102) · ICT patterns (102) · day-of-week (106) · R:R tightening (105) · risk caps/1-2% rule (109, user decision) · psychology rules (105 — bot already passes) · SMC structure/BOS/CHoCH (110) · ILM/OR-models (106/111) · ORB skip-day (111 exact no-op) · Fib SD targets (111) · Fib 0.618 pullback (112 n=1) · RSI divergence (112 n=2 observe-list) · TradingView UI/UX (112 N/A)

## VERIFY GOTCHAS (baar-baar kaam aaye)

- `bullseye_th=0.3` + full stack HAMESHA include karo (bhoolne pe silently revert)
- Engine run ~35s; batch 3-4 per call
- `PaperBroker.balance` post-buy-deduction — pre-buy capture karo risk calc ke liye
- `direction.value` lowercase ("call"/"put")
- `_atr14` needs 15+ bars; `_bars(20)` last bar 10:27 (3-min spacing from 9:30)
- Scan conventions: causal state machines (closed bars = `window[:-1]`, pivot confirm at i+lb), tag entries, pnl trade-close pe, groups + sorted pnl lists
- Config layout: thresholds `strategy:` section, mults `risk:` section

## ABHI PENDING (yahi se resume hota hai — STATE.json bhi dekho)

1. ~~FRESH-WINDOW RE-AUDIT~~ — RESOLVED: baseline 69% pe RESTORE ho gaya (window recovery), re-audit ki zaroorat khatam. 10y re-verify chhote-n bakes ke liye abhi bhi khada hai.
2. **10y backtest**: Alpaca keys (ya yfinance 730d limit tak) — chhote-n bakes re-verify (doji n=5, no-CSD n=10, Z_sup n=2, DIV_bull_call n=2).
3. User decisions parked: real-money SEBI algo approval, Stage-A 1-2% cap vs aggressive sizing, APK build (user machine), live paper-mode validation.
4. Agla concept = exp113, OFFICIAL BAKE BAR se, NAYE baseline (+5458.55) se compare.
