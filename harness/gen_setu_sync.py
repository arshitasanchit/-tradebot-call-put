import json

REG_PATH = 'harness/data/setu_chakra_registry.json'
reg = json.load(open(REG_PATH))

new_rounds = [
    {"exp": "exp298", "title": "K5-H8 ENGINE SURGERY (chat-4 resume): volspike worker knob + causal expanding IV baseline - NO BAKE",
     "status": "PENDING",
     "next_bridge": "b8x +7bps all-bars down-bounce edge engine entries par transfer nahi hota (AUDIT-R != ENGINE-R 3rd confirm; official n=3). SETU BRIDGE-PENDING: spike-bar EXIT/TP vehicle change; engine-entry coincidence structural study."},
    {"exp": "exp299", "title": "BOOK#5 KAUFMAN b10 - CH18 Price Distribution + CH19 Multi Time Frames + CH20 Advanced Techniques (114p zero-miss) - ZERO BAKE",
     "status": "PENDING",
     "next_bridge": "J7 Connors VIX-RSI2 scan-pass (n=19 +556.6bps) engine me NO-transfer (AUDIT-R != ENGINE-R 4th confirm; +0.08%/+0.16% on 10y, dd unchanged). SETU BRIDGE-PENDING: swing/daily vehicle (engine scope ke bahar). J5 lagged-RV +29% next-TR aur J6 Brower +65% informational CONFIRMED."},
    {"exp": "exp300", "title": "J7 SETU BRIDGE CHAKRA - teeno bridges (PUT-block / CALL-boost / standalone swing book) ALL DEAD -> TERMINAL CAUSE",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "TERMINAL CAUSE (hankar-0): J7 scan +556bps = RSI data-gap artifact (baad me exp301 me asli root = 100x formula bug) + BETA-DISGUISE (post-2022 drift capture, pre-era negative). Engine PUTs VIX-fade days par avg +107 PROFITABLE (Bridge A ka exact ulta). Chakra CLOSED, no cause left. NEW DOCTRINE CANDIDATE: BETA-DISGUISE BAR."},
    {"exp": "exp301", "title": "ILAAJ TWO WHEELS on exp299+exp300 causes - 5 causes, dono wheels - ZERO BAKE",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "BREAKTHROUGH: J7 root cause = ONE-LINE RSI 100x BUG (rs=100*ag/al); fix ke baad J7 n=113 +11.4bps (exp300 clean +10.1 match), scan-pass VERDICT WITHDRAWN. Doctrines: C1 INDICATOR CROSS-IMPLEMENTATION CHECK, C2 BETA-DISGUISE BAR, C3 DAILY-CONTEXT REDUNDANCY RULE (AUDIT-R!=ENGINE-R 5th), C4 FAMILY CONSOLIDATION, C5 BOTH-ERA FOR CALENDAR CLAIMS."},
    {"exp": "exp302", "title": "BOOK#5 b11 - CH21 System Testing (78p zero-miss) - ZERO BAKE; impl-erratum = C1 rule ka pehla live catch",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "eval_system v1 unsigned-returns bug caught by C1 cross-check (L1==L2 nets). L2/L3 adjusted-bar FAIL, L4 fade timing BETA-DISGUISE, L5 both-era FAIL, L6 inverted-era. NEW DOCTRINE: KAUFMAN ADJUSTED BAR (grid avg - 1SD >= 0) strictly stronger than 70%-prof bar; time-in-market rule registry."},
    {"exp": "exp303", "title": "MASTER BAKE GAUNTLET - a-to-z bake pipeline (14 steps) formalized + live-applied - ZERO BAKE",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "B11-C1 fade timing KILLED at 4 bars (monster top5=62.7% net, direction-split INVERTED, adjusted pass par timing 19/20 negative, post-2022 20/20 negative). B11-C2 KAUFMAN ADJUSTED BAR ADOPTED as scan-stage bar. ILAAJ C6-C9: engine-validation doctrine, shock-bar monitor, adjusted-bar adoption, SYNTHETIC-SIGNAL SANITY (C9)."},
    {"exp": "rule-universal-mantra", "title": "[RULE] UNIVERSAL MANTRA - USER RATIFIED (exp303 ke baad) - SABSE UPAR-WALA MASTER RULE",
     "status": "ADOPTED-DOCTRINE",
     "next_bridge": "bake-koshish -> pass=BAKE; fail -> cause -> apply -> fail -> cause-till-core; beech me learning -> turant apply -> same recursion; approaches exhaust = documented FINAL FAIL par SETU NO-EXIT BRIDGE-PENDING. Scope UNIVERSAL: har book page/diagram/formula + books ke bahar sab kuch. Location: AGENTS.md section 9. Quality dwar: bake-bar 5/5 + MASTER GAUNTLET unchanged."},
    {"exp": "exp304", "title": "BOOK#5 b12 - CH22 Practical Considerations (44p zero-miss) - ZERO BAKE",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "M2 Martingale SCAN ILLUSION (top5=128.8% of net, BETA-DISGUISE -5.11bps/day); M4 Gustafson timing -902bps; M5 zones BETA-DISGUISE. ILAAJ: C10 EXPOSURE-ACCOUNTING RULE (holding>1bar = units*ret daily accumulation), C11 BETA-DISGUISE 2ND CONFIRM (sizing overlays), C12 RARE-EVENT NOISE CEILING (n<10 = MONITOR)."},
    {"exp": "exp305", "title": "BOOK#5 b13 - CH23 Risk Control (72p zero-miss) - ZERO BAKE",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "N3 stops 58% only (book 'nearly every case' NOT confirmed); N4 averaging-in non-monotone; N5 wait-entry gauntlet KILLED (C14 3RD CONFIRM). ILAAJ: C13 IDENTITY-VARIANCE CHECK (identical grid outputs = dead-wired parameter; 2/2 live catches), C14 BETA-DISGUISE 3RD CONFIRM (entry/exit timing). Monitors: 12-losses-in-15, PLR duty."},
    {"exp": "exp306", "title": "BOOK#5 b14 - CH24 Diversification and Portfolio Allocation (48p zero-miss, LAST CHAPTER) - ZERO BAKE",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "O4 mean-variance intermittent-cov failure CONFIRMED (all-day -0.618 vs co-active -0.778); O5 vol-stabilization = risk-normalizer not alpha (C13 2nd catch); O6 GASP OOS 0.208 vs equal 0.268 = optimization LOSES OOS. ILAAJ: C15 BETA-DISGUISE 4TH CONFIRM (allocation overlays join sizing+timing; 4 independent kills)."},
    {"exp": "exp307", "title": "BOOK#5 UNIVERSAL MANTRA RETRO-AUDIT - PARTIAL verdict + CRITICAL FINDING: 175-page UNREAD HOLE (CH14-CH17open, PDF 637-811)",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "Root cause: b1-b9 lost 1561p /tmp extraction, b10 switched to 1232p fulltext without TOC cross-check. ILAAJ = exp308 b15 hole-fill (DONE, ZERO BAKE). Minor gaps queued: b5/b6 aggregate-only, b3-b8 seekh backfill, SETU registry sync."},
    {"exp": "exp308", "title": "BOOK#5 b15 HOLE-FILL - 175p zero-miss (CH14 Behavioral + CH15 Pattern + CH16 Day Trading + CH17 open) - ZERO BAKE, HOLE CLOSED",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "P1 Fib = RW-parity coincidence (descriptive); P2 gaps DEAD on liquid index; P3 weekday claims era-fragile; P5 shocks REVERSE on SPY. Gauntlet: mcginley60/kama_er20 KILLED at scan stage (timing -3.4/-3.8 per day). ILAAJ: C15 BETA-DISGUISE 5TH CONFIRM (adaptive-period overlays). BOOK#5 TRULY COMPLETE."},
    {"exp": "exp308b", "title": "UNIVERSAL MANTRA TORCH - rule add + Books #1-5 retro-audit (B3/B4/B5 PASS, B1/B2 PARTIAL-PASS)",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "Torch ka kaam pehle se ho raha tha (bars/guards/governance) par ab NAMED RULE - har page pe warning-tag mandatory. Zero-loss GAP: B1/B2/B3 fulltexts + Book#4 PDF missing -> exp309b Drive recovery DONE (byte-exact). B1/B2 fulltext torch sweep pending -> exp310 cleanup."},
    {"exp": "exp309", "title": "BOOK#6 AFML (Lopez de Prado, 481p zero-miss, torch-tagged) - ZERO BAKE; C15 6TH CONFIRM",
     "status": "PENDING",
     "next_bridge": "P1 FFD CONFIRMED (d*=0.25-0.35); P2 purging/embargo leakage CONFIRMED (MSE 0.918 vs 1.000); P5 CUSUM-fade scan-stage KILL (59 monsters = 259.2% of net); P7 bet-sizing ALL FAIL tv bar = C15 6TH; P8 PSR/DSR + P9 entropy machinery CONFIRMED. SETU NO-EXIT BRIDGE-PENDING: event-timing class (meta-labeling / triple-barrier engine-scope ke bahar)."},
    {"exp": "exp309b", "title": "Drive recovery - B1-B4 zero-loss re-import byte-exact (books.zip Range-extraction trick)",
     "status": "CLOSED-WITH-PROOF",
     "next_bridge": "Sinclair 298p + Kaeppel 288p (Natenberg-named entry = mislabeled-file finding CONFIRMED) + Gatheral 210p + Carver systematic_trading 348p PDFs + fulltexts repo me. torch_audit recovery_status = RECOVERED. Remaining: B1/B2 fulltext torch upgrade."},
]

known = {r['exp'] for r in reg['rounds']}
added = 0
for r in new_rounds:
    if r['exp'] not in known:
        reg['rounds'].append(r)
        added += 1

zero_bake_added = sum(1 for r in new_rounds if r['exp'] not in known and r['exp'].startswith('exp'))
reg['counts']['total_no_bake_rounds'] = reg['counts'].get('total_no_bake_rounds', 0) + zero_bake_added
reg['updated'] = '2026-12-08'
reg['sync_note'] = f'exp310 pending-cleanup sync: exp298-exp309b + rule-universal-mantra appended ({added} entries); last_swing unchanged (no new bake since exp297g BAKE #50).'

json.dump(reg, open(REG_PATH, 'w'), indent=1, ensure_ascii=False)
print('added', added, 'entries; rounds now', len(reg['rounds']), '; no_bake_rounds', reg['counts']['total_no_bake_rounds'])
