# RESTORE.md — Kya NAHI hai, kya BLOCKED hai, kaise wapas aayega

Ye file ek hi kaam karti hai: **kuch miss na ho.** Har cheez jo is sandbox me
nahi hoti / blocked hai / kho gayi thi, yahan uska status + restore-raasta
+ fallback likha hai. Naya chat ya reset hua? Ye file kholo, top se neeche
chalte jao. (Resume ke general steps CHECKPOINT.md ke top section me hain;
gotchas harness/README.md me.)

---

## A. ABHI MISSING (restore ka intezaar)

### A1. Harness DATA — ✅ SOLVED (exp112 par)
- **Status:** RESTORED — `harness/data/` me canonical copies COMMIT ho gayi
  (spy_60d_5m.csv + breadth_5m.json, yfinance se fresh 60d fetch,
  2026-09-04..11-30). Original /tmp data byte-identical wapas NAHI aayi thi
  — isliye **NAYA OFFICIAL BASELINE: +5458.55 / 66.7% / -89.88 units /
  27 trades** (purana +5598.75/-17.19 historical reference).
- **Ab restore kaise:** `python harness/setup_data.py --from-repo`
  (guaranteed same baseline) — ya re-fetch: `--fetch-yf` (yfinance, keys
  nahi chahiye) / `--fetch` (Alpaca keys).
- **Purana text (history):** original data KHO GAYA tha (sandbox reset);
  baseline reproduce nahi hota tha jab tak yfinance-fallback mila.

### A1-OLD. (archived — original state jab data missing tha)
- **Asar:** official baseline (+5598.75) reproduce NAHI hota; engine verify
  nahi chalega; naya experiment nahi hoga.
- **Restore raasta (best):**
  1. User free Alpaca keys de (alpaca.markets → paper trading account free)
  2. `ALPACA_KEY_ID=... ALPACA_SECRET_KEY=... python harness/setup_data.py --fetch`
  3. Fetch khud `harness/data/` me copies save karta hai → **COMMIT + PUSH karo**
     (CHECKPOINT.md me DATA DUTY rule) → us din se ye gap HAMESHA ke liye band
- **Restore raasta (alt):** user ke paas original files hain to unhe
  `harness/data/` me daal ke commit karo — guaranteed same baseline
- **Fallback:** koi bhi fetch chalega, par naya data = **NAYA baseline** —
  `python harness/official_stack.py` se naye numbers note karke CHECKPOINT.md
  me official baseline update karo. Purane numbers se compare band.
- **IMPORTANT:** original 2026-dated data byte-identical KABHI regenerate
  nahi hoga — isliye hi fetch hote hi repo-copy commit karna mandatory hai.

### A2. Alpaca keys
- **Status:** nahi hain (env me nahi).
- **Kya unlock hoga:** A1 data restore + **10y backtest** (`backtest.py
  --days 3650`) — jispe 32 bakes + observe-list (doji n=5, no-CSD n=10,
  Z_sup n=2, vairagya, ORB) re-verify hone hain.
- **Kaun karega:** USER (free paper-account keys) → agent baaki sab karega.

## B. SANDBOX ME BLOCKED (workaround ke saath chalega)

### B1. Git remotes / push
- **Status:** remotes sandbox me blocked.
- **Workaround (yaad rakho):** FULL URL se push —
  `git push https://github.com/arshitasanchit/-tradebot-call-put.git master`
- Branch sirf **master** (default `main` PURANA hai — use mat chhedo).

### B2. APK build (Buildozer)
- **Status:** Buildozer sandbox me fully nahi chalta.
- **Kya hai:** Android conversion source-level delivered (`android/main.py`,
  `android/buildozer.spec`).
- **Restore:** user apne machine par `buildozer android debug` (docs android/
  me) — ya jis din sandbox me support mile.

### B3. Live/paper LIVE run
- **Status:** sandbox me lambi chalti live process + broker connection nahi.
- **Restore:** user ki machine/Docker (`deploy/tradebot.service`, Dockerfile
  repo me hain) — paper mode pehle, phir real-money (dekh C-section).

## C. USER KE DECISION PE PENDING (bot-side sab ready hai)

### C1. Real-money deployment
- **Status:** parked. SEBI 2025 algo-approval rules — user ko apne broker se
  confirm karna hai. Stage-A (1-2% cap) vs current aggressive sizing ka
  risk-profile decision bhi user ka hai (exp109 finding, config.example.yaml
  me documented).

### C2. 10y backtest
- **Status:** A2 keys ka intezaar. Concept-level koi kaam nahi bacha.

## D. DATA LIMITATIONS (harness me HAMESHA rahenge — concepts untestable)

Ye galti se "missing" mat samajhna — ye structure ki limit hai, restore nahi
honge, sirf naya data-source laane par khulenge:

| Kya nahi hai | Kaunse concepts atke | Exp reference |
|---|---|---|
| Tick/footprint/order-flow/delta data (sirf 5m OHV hai) | real order-flow, POC precision | exp94 |
| DXY / USDT.D / BTC.D correlators | macro-filter | exp106 |
| Asia/London pre-market session bars (9:30-15:00 ET only) | ILM session levels (Asia/London H/L) | exp111 |
| Intraday news-release timestamps | red-folder intraday blackout | exp106 |

## E. KHO GAYA THA — AUR KYA BACHA (history, taaki dubara confusion na ho)

Sandbox reset(s) me ye gaye aur inka kya hua:

- **/tmp harness scripts** (exp1-81 scripts, scan82-111, verify84.py, v*.py,
  data files) — GAYE. **Kya bacha:** har round ka poora data-curve COMMIT
  MESSAGES me permanent hai; scan/verify ka PATTERN `harness/verify84b.py` +
  `harness/scan_template.py` me preserved; official stack
  `harness/official_stack.py` me. Byte-identical scripts ki zaroorat nahi —
  results aur pattern dono safe.
- **/tmp/verify84b.py** — gaya, PAR repo copy (harness/verify84b.py) canonical
  master ban gaya hai (run() logic byte-same, sirf friendly data-missing guard).
- **Original data files** — A1 me covered.
- **Repo code/docs/tests** — KUCH NAHI GAYA (sab GitHub pe, verified recovery
  simulation pass).

## F. RESTORE PRIORITY ORDER (jab bhi kaam resume ho)

1. ~~Alpaca keys~~ (ab OPTIONAL — yfinance fallback hai) → 2. data check:
   `python harness/bootstrap.py` (khud restore/kar deta hai) → 3. baseline
   verify (`official_stack.py` — STATE.json se match) → 4. `pytest` (110
   pass chahiye) → 5. normal rounds (naya concept → OFFICIAL BAKE BAR) →
   6. 10y backtest ab bhi keys/intezaar pe pending.
   ROUND-CLOSE RULE har round ke end me (CHECKPOINT.md).

---
*Ye file har round ke baad update hoti hai agar koi naya gap khule ya band
ho. Imaandari rule: "kuch reh gaya?" ka jawab yahan se aata hai.*
