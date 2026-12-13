# IG Traders — SPOKEN-CONTENT Batch 1 (exp329 source)

Source: TranscriptFetch device-login (agent-approved, 1 credit/reel AI transcription).
45 reels fetched, 27 with spoken content (~29k chars). Topics: 0DTE, ORB, VIX, theta,
gaps, sizing, psychology. Raw transcripts in /tmp/ig_spoken/t_<id>.json (sandbox).

## Naye sach (world-confirmation + actionable)

### W1 — "Chase the gap or wait for VWAP" (Brian Shannon, DCPs-2nvhUb)
Gap buy MAT karo. Buyers jab daily VWAP ke upar control wapas le lein tab entry,
stop low-of-day ke neeche. **ENGINE KA CORE YHI HAI** — entry = EMA9 × session-VWAP
cross (tradebot/strategy.py:45-53). World-confirmation #N of engine entry. No bake.

### W2 — Opening range din ka tone set karti hai (fxscouts DId3usGMhja, ewen_collier DIOhxfai_v5)
"Opening range often set the tone for the market's trend for the rest of the day."
ORB 15-min high/low + 0.5 SD stop / 1.5-2 SD TP = mechanical model, 67% WR claimed.
**ACTIONABLE → exp329 ORB gate** (dir-bias / breakout-gate). Engine me orb_hi/lo
(first 35m) tracked hai par entry gating me use NAHI hota.

### W3 — 0DTE me IV expiry tak tighten hoti hai (option.hub C_1Elm8S4ev)
Monday→Friday IV 20→18→15→14→13; 0DTE pe lowest. Long-premium buyer ke liye
0DTE me premium sasta par gamma tez. Descriptive — engine already 0DTE.

### W4 — Theta buyer ka dushman hai (CyOQs3cSkPb, DKbu_ksTFeJ)
Option buyer: momentum/confirmation ke bina entry = theta kha jayega.
"Trading without confirmation = capital loss." World-confirmation for midhold_cut
(BAKE #54) + time stops. Koi naya bake nahi.

### W5 — VIX spikes short-lived, 12-19 pe mean-revert (C-lEpglJo3p, thedoctorj DFV2J4cSij4, matthewstgeorge DJ6TlByvzED)
VIX 30/50 sirf kuch din-week tikta hai, phir 15-19 normal. Spike→cooldown→rally
pattern (Nifty VIX 23 resistance wala analysis DIJhmDPTnE_). Descriptive —
season_veto (BAKE #53) ka regime logic isi baat pe hai. Double hone pe 50% book
karo (thedoctorj) — tp_pct bake (#55) fail ho chuka, skip.

### W6 — Sizing discipline (4 sources)
- DA13zJyJvjv: 4% daily risk = 4 trades × 1%, kabhi 1 trade me nahi.
- DH7l_ffRDpT: 1%/trade start; prop challenge me 0.5%, no rush.
- DJcp61zz3vL: confirmation ke saath scale-in, stop move.
- DIrKHmFA8VZ: 2 losses → aadha risk ya din khatam; 2R profit → walk away.
World-confirmation: daily_stop (BAKE #56) = "2 losses → stop" ka engine form.
Streak-size mult (STREAK_SIZE_*) pehle se hai, default-OFF — exp326 me refuted,
retest nahi.

### W7 — Gap-fill magnet (DU1Grg3E-PY) + gap-down recovery (DIJhmDPTnE_)
"Gap always filled" magnet effect; panic gap-down overdone, rally follows.
exp328 me gap-down veto/boost DONO refuted — IG seekh bhi "trade the fill" kehti
hai jo options-chain data mange (fill level pe entry). Descriptive. Close-run
 absence in gap-down days exp328 me measured (5.16 vs 6.4 per-trade).

### W8 — Equity curve variance (DZFaYJqMd9V)
Same strategy, wins/losses ka order alag → 14% dd vs breakeven after 80 trades.
Seekh: short streaks pe system doubt mat karo; stats pe judge karo. Descriptive —
10y windows + to-the-cent exact match isliye use karte hain.

### W9 — Patterns decay (Roland Wolf C_3reItoRpa)
"Gap-and-crap reversals 3 baar fail hua — adaptation needed." Descriptive —
harness me har bake ka 10y + exact retest isi liye.

## Verdict
- Bake candidates: W2 (ORB gate) → exp329.
- World-confirmations: W1 (VWAP entry), W4 (theta/time stops), W5 (VIX regime),
  W6 (daily stop #56).
- Refuted-again / skip: W5 tp, W6 streak sizing, W7 gap trades.
