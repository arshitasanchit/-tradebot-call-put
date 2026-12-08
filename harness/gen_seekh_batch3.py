import json

P = 'harness/data/setu_chakra_seekhs.json'
s = json.load(open(P))

batch3 = [
    {"exp": "exp298", "line": 6112,
     "text": "SEEKH: all-bars scan edge (+7bps down-bounce) engine entries par transfer nahi hota - AUDIT-R != ENGINE-R 3rd confirm; official n=3 NOISE band",
     "status": "APPLIED-REJECT (engine surgery no-transfer)"},
    {"exp": "exp299", "line": 6119,
     "text": "SEEKH: lagged non-overlap RV -> next-day TR +29% (J5); Brower rule-9 +65% (J6); noise continuation = coin-flip (J8); vol-magnet asymmetry (J4). J7 scan-pass par engine NO-transfer = AUDIT-R != ENGINE-R 4th confirm",
     "status": "CLOSED-WITH-PROOF (cells informational + J7 withdrawn exp301)"},
    {"exp": "exp300", "line": 6130,
     "text": "SEEKH: teeno SETU bridges dead -> TERMINAL CAUSE hankar-0: scan edge tha hi nahi (artifact + beta-disguise). Engine PUTs VIX-fade days profitable = hypothesis ka exact ulta",
     "status": "CLOSED-WITH-PROOF (chakra closed, BETA-DISGUISE BAR born)"},
    {"exp": "exp301", "line": 6147,
     "text": "SEEKH (5 doctrines): C1 INDICATOR CROSS-IMPLEMENTATION CHECK (RSI 100x bug live catch); C2 BETA-DISGUISE BAR; C3 DAILY-CONTEXT REDUNDANCY (book stats engine-population pe test karo, AUDIT-R!=ENGINE-R 5th); C4 FAMILY CONSOLIDATION; C5 BOTH-ERA FOR CALENDAR CLAIMS",
     "status": "ADOPTED-DOCTRINE (C1-C5 registry)"},
    {"exp": "exp302", "line": 6174,
     "text": "SEEKH: KAUFMAN ADJUSTED BAR (grid avg - 1SD >= 0) strictly stronger than 70%-prof bar (L2/L3 flip); equal-return params -> less exposure choose karo (time-in-market rule); unsigned-returns bug = C1 ka pehla live catch",
     "status": "ADOPTED-DOCTRINE (adjusted bar + time-in-market registry)"},
    {"exp": "exp303", "line": 6202,
     "text": "SEEKH: MASTER BAKE GAUNTLET 14-step a-to-z pipeline OFFICIAL - monster-check, direction-split, adjusted bar, beta-disguise, both-era, engine-population, engine-verify, stack-minus-one, interaction, dd bar, 4y chunk, reject wiring, re-audit, ILAAJ",
     "status": "ADOPTED-DOCTRINE (official pipeline)"},
    {"exp": "exp303-rule", "line": 6249,
     "text": "RULE: UNIVERSAL MANTRA (USER RATIFIED) - bake-koshish -> pass=BAKE; fail -> cause -> apply -> cause-till-core; learning -> turant apply -> recursion; approaches exhaust = FINAL FAIL par SETU NO-EXIT BRIDGE-PENDING. Scope: har book page + books ke bahar sab kuch",
     "status": "ADOPTED-DOCTRINE (AGENTS.md section 9, sabse upar)"},
    {"exp": "exp304", "line": 6258,
     "text": "SEEKH: martingale scan illusion (top5 128.8% of net); C10 EXPOSURE-ACCOUNTING RULE (holding>1bar = units*ret daily); C11 sizing overlays = highest-risk disguise class; C12 n<10 = MONITOR",
     "status": "ADOPTED-DOCTRINE (C10-C12)"},
    {"exp": "exp305", "line": 6303,
     "text": "SEEKH: stops 'nearly every case' claim SPY par NOT confirmed (58%); C13 IDENTITY-VARIANCE CHECK (2/2 live catches: stagger self-trigger, vol-stab floor); C14 entry/exit timing = same disguise class (3rd confirm); 12-losses-in-15 monitor",
     "status": "ADOPTED-DOCTRINE (C13-C14 + monitors)"},
    {"exp": "exp306", "line": 6356,
     "text": "SEEKH: mean-variance all-day cov poisons mix risk (co-active -0.778 vs all-day -0.618); vol-targeting = risk-normalizer not alpha; GA allocation LOSES OOS (0.208 vs 0.268); C15 allocation overlays 4th disguise confirm",
     "status": "ADOPTED-DOCTRINE (C15 + intermittent-cov doctrine)"},
    {"exp": "exp307", "line": 6407,
     "text": "SEEKH: pagination-switch without TOC cross-check = 175-page unread hole; audit must cross-check fulltext TOC vs batch boundaries; mantra compliance matrix artifact born",
     "status": "CLOSED-WITH-PROOF (hole exp308 me fill)"},
    {"exp": "exp308", "line": 6443,
     "text": "SEEKH: Fib retracements = RW-parity coincidence (descriptive); gaps DEAD on liquid index; weekday claims era-fragile; adaptive-period overlays (KAMA/VIDYA/McGinley) = BETA-DISGUISE 5th confirm - adaptation = risk-normalizer",
     "status": "ADOPTED-DOCTRINE (C15 5th + C9 pattern-prevalence synthetic control)"},
    {"exp": "exp308b", "line": 6501,
     "text": "RULE: UNIVERSAL MANTRA TORCH - har page/figure/formula pe 3 warning-sawaal: (1) LOSS-KAM? (2) PROTECT/BACHAO? (3) RIGHT-DIRECTION? Warning-class lessons = seekh-jaisa disposition",
     "status": "ADOPTED-DOCTRINE (STATE.rules_fixed, added_after_exp 308)"},
    {"exp": "exp309", "line": 6541,
     "text": "SEEKH: FFD d*=0.25-0.35 (stationarity-memory tradeoff real); purging/embargo leakage 0.082 MSE real; CUSUM-fade scan-kill (monsters 259% of net); bet-sizing overlays ALL FAIL tv bar = C15 6TH CONFIRM; PSR/DSR + entropy machinery CONFIRMED",
     "status": "ADOPTED-DOCTRINE (C15 6th + AFML machinery confirmed)"},
    {"exp": "exp309b", "line": 6584,
     "text": "SEEKH: zero-loss import = byte-exact Range-extraction (EOCD -> central directory -> per-member inflate); mislabeled-file lesson (Natenberg-named zip entry = Kaeppel) - identity asserts mandatory on recovery",
     "status": "CLOSED-WITH-PROOF (B1-B4 recovered, identity verified)"},
    {"exp": "exp310-pending-cleanup", "line": 0,
     "text": "SEEKH: backfill hygiene - pagemap holes (b5/b6 entries=null, b3/b4/b7/b8 seekh+torch missing) user-order audit se pakde gaye; content-based renumbering (old 1561p vs new 1232p fulltext) = metadata me explicit hona chahiye; SETU registry sync = har round-close ka standard step",
     "status": "CLOSED-WITH-PROOF (b5 74p + b6 60p entries, 326 seekh + 447 torch backfill, registry exp298-309b, B1/B2 torch PASS upgrade)"},
]

known = {(l['exp'], l['text'][:60]) for l in s['lines']}
added = 0
for e in batch3:
    if (e['exp'], e['text'][:60]) not in known:
        s['lines'].append(e)
        added += 1

counts = {}
for l in s['lines']:
    counts[l['status']] = counts.get(l['status'], 0) + 1
s['counts_final'] = dict(sorted(counts.items(), key=lambda kv: -kv[1]))
s['counts_total_lines'] = len(s['lines'])
s['batch3_note'] = ('SEEKH-CHAKRA batch-3 (exp310 pending-cleanup): exp298-exp309b + exp310 ke saare '
                    'seekhs/doctrines inventory me add - lines %d -> %d' % (len(s['lines']) - added, len(s['lines'])))

json.dump(s, open(P, 'w'), indent=1, ensure_ascii=False)
print('batch-3 added:', added, '| total lines:', len(s['lines']))
print('top statuses:', dict(list(s['counts_final'].items())[:6]))
