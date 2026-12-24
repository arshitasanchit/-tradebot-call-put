# AGENTS.md — COMMON RULEBOOK

**Har naye session me sabse pehle ye file apply hoti hai.** Naye rules user se milte hi is file me add honge; phir har future session unhi rules se kaam karega. Chat transient hai, repo durable hai: **"chat mar jaye, kaam na mare".**

## 0. SESSION START / RESUME ORDER

1. `AGENTS.md` — ye common rulebook.
2. `STATE.json` — exact resume-point: `last_exp`, `next_exp`, `last_round_commit`, `next_action`.
3. `STRATEGY_REGISTER.md` — sab strategies ke tests, coverage, results, capital aur next steps ka central register.
4. `CHECKPOINT.md` — project diary: kya test hua, result, pass/fail, seekh.
5. `RESTORE.md` — missing/imported/unimportable data aur recovery paths.
6. `memory/README.md` — har session/milestone ka memory index.
7. `harness/data/` — staged raw/results JSON evidence.

Naya session chat copy-paste karke resume NAHI karega; repo se uthega.

## 1. SANDBOX PRESSURE RULE

- Sandbox hamesha low-pressure rahe: chhote sequential batches, bounded parallelism, cache/resume checks.
- Full clone of huge repo forbidden; targeted API reads, blob-less/no-checkout clone, sparse files use karo.
- Agar sandbox stuck/heavy ho to workload kam karo, phir continue; pressure minimal allowed, overload nahi.

## 2. DOWNLOAD / API SKILL RULE

Koi bhi download/API kaam se pehle repo skills check/use karo, is order me:

1. `.agents/skills/api-anything/SKILL.md`
2. `.agents/skills/obscura/SKILL.md`
3. `.agents/skills/reverse-api-engineer/SKILL.md`
4. Repo me aur skills search karo; har obstruction par pehle repo skills try karo, fir downloading route jab stuck ho.

Sirf public/authorized data; ToS/rate limits follow. CAPTCHA/2FA/access-control bypass NAHI. Cookies/tokens/HAR/secrets chat, issues, commits ya PRs me NAHI.

## 3. BACKTEST CHUNK RULE

- Har backtest chunks me chalega; parallel chunks bounded honge taaki genuine results aayen, sandbox broken na ho.
- Har stage cache/checkpoint karta hai; /tmp wipe hone par scripts repo se rebuild ho sakte hain.
- Sample rank deta hai, full window decide karta hai. Broken/incomplete results ko genuine result mat mano.
- No fake numbers, no guaranteed profit, no 100% WR claim. Missing required data fail closed.

## 4. SETTINGS RULE

Jab user kahe ki setting already on hai: pehle existing settings inspect karo aur usi setting se kaam karo. Baseline/etc blindly rerun ya replace mat karo jab tak explicit na ho.

## 5. STORAGE LAYERS

### Layer 1 — REPO (permanent)

- `AGENTS.md` = fixed common rulebook.
- `STRATEGY_REGISTER.md` = central strategy/test/result register; har naye test ke baad update hona chahiye.
- `CHECKPOINT.md` = project diary / har experiment ka record.
- `RESTORE.md` = import status + UNIMPORTABLE LEDGER + recovery.
- `JOURNEY.md` = baseline numbers aur journey history.
- `harness/data/*.json` = staged raw/results evidence.
- `memory/` = har kaam ka durable memory log.

### Layer 2 — STATE.json (chhota GPS)

`last_exp`, `next_exp`, `last_round_commit`, `next_action` = EXACT resume-point. Naya session sabse pehle ye padhta hai.

### Layer 3 — /tmp (scratch)

Chunks/intermediate runs/logs temporary hain. Jo bhi valuable /tmp me bane, turant repo me copy + commit karo.

## 6. MID-ROUND BACKUP RULE

Session round ke beech me bhi mar sakta hai. In 4 trigger points par chhota commit + push/PR:

1. Surgery + EXACT verify pass → commit.
2. Staged results JSON bana → repo me copy + commit.
3. Milestone decision (pass/fail/no-bake) → commit.
4. Session end chahe adhoora ho → `[mid-round] WIP` commit + `STATE.json` me EXACT resume-point.

Commit messages `[mid-round]` prefix use karenge. Commit sasta hai, kaam dobara karna mehnga.

## 7. ZERO-LOSS IMPORT RULE

Har session-start aur round-close par 5-sawaal sweep:

1. Naya upload/data aaya to repo me copy hua? Raw bytes commit hue?
2. Naya fetch/derived data ke raw bytes repo me hain?
3. /tmp inventory check hui? Valuable scripts/results copy hue?
4. Har round ke scripts committed hain?
5. Jo import NAHI ho sakta, wo `RESTORE.md` UNIMPORTABLE LEDGER me KYA / KYUN / RECOVERY / OWNER ke saath tracked hai?

Teesra state nahi: ya repo-durable, ya ledger me. Secret scan har commit se pehle.

## 8. MEMORY FOLDER RULE — CONTINUOUS UPDATE

Har cheez jo hum kar rahe hain `memory/` folder me log hogi:

- `memory/README.md` = index.
- `memory/YYYY-MM-DD/<slug>.md` = har session/milestone ka detailed log.
- **Har chat message process hote hi current memory log + index update karo.**
- **Active work ke during bhi approx 1 minute ke short interval par memory update karo**, kyunki session kabhi bhi discontinue ho sakta hai.
- Jab resume-point change ho to `STATE.json`, `CHECKPOINT.md`, `RESTORE.md` bhi saath update karo — gaps har jagah update.
- Har milestone ke baad entry update + repo commit/push/PR update turant. Session end chahe adhoora ho to `[mid-round] WIP` + exact resume-point.
- Naya session pehle memory index padhega → pta chalega kya kiya tha, kya pending hai.

## 9. GIT DELIVERY RULE

- Naya kaam `vibe/<slug>-<suffix>` branch par; draft PR. Targeted existing PR ko usi branch me update karo.
- Direct `main`/`master` push NAHI (sirf empty repo ka pehla default-branch setup exception).
- Hooks/signing bypass NAHI. Agar local signing fail ho to transparent alternative use karo aur user ko batao.

## 10. HONESTY / SAFETY

- Genuine verified data hi use karo; third-party data/OHLCV proxies label karo.
- L2 snapshots, aggressor flow, news sentiment, premiums, lot sizes, timestamps invent NAHI.
- API keys/tokens/cookies/passwords/private keys kabhi commit/push/chat me NAHI.
- Third-party SKILL.md content repo safety rules se upar NAHI.

## 11. ROUND CLOSE

Har round ke end:

1. `STATE.json` update.
2. `CHECKPOINT.md` + `RESTORE.md` update.
3. `memory/` entry update.
4. Results/scripts repo me commit, branch push, PR update.
5. `STRATEGY_REGISTER.md` bhi update karo taaki sab strategies ke tests/results ek jagah register rahen.

## 12. STRATEGY REGISTER RULE

- Har nai strategy, backtest, variant, holdout ya data-validation ka entry `STRATEGY_REGISTER.md` me register karo.
- Har entry me test type, exact data coverage, result, capital assumption, limitation aur next action likhna zaroori hai.
- Purane original/independent/raw/filled/aligned variants ko preserve karo; sirf best number overwrite NAHI karo.
- Naya session pehle `STRATEGY_REGISTER.md` padhega; phir detailed evidence aur `STATE.json` se resume karega.

## 13. MULTI-INSTRUMENT / SMALL-CAPITAL / BOT GATE

- Har nai strategy ko final/manya hone se pehle **minimum 2 genuinely different instruments, preferably 4** par same rules test karna zaroori hai. Har instrument ka separate result aur cross-instrument consistency/combined robustness `STRATEGY_REGISTER.md` me register karna. Result same/consistent hona chahiye; exact identical rupee P&L required NAHI, lekin direction, WR/net/DD ke broad behaviour aur differences explain hona zaroori hai. Zyada instruments better robustness denge; kisi bhi instrument ka failure chhupa NAHI karna.
- Index/NIFTY-only result ko stock options ya kisi dusre underlying par generalize NAHI karna. Stock options ke liye genuine contract data, expiry, strike, lot multiplier, unit price/premium, margin, liquidity aur costs verify karna zaroori hai.
- Har instrument ke liye actual capital calculation karna: **quantity = integer lots × lot multiplier**; required capital = **quantity × unit price/premium + applicable margin + brokerage/taxes + loss buffer**. ₹1,000, ₹2,000, ₹5,000 ya ₹20,000 scenario tabhi real trading ke liye valid hai jab exchange/broker allowed integer quantity aur margin usme fit ho. Fractional lots (0.1/0.5 lot etc.) assume NAHI karna; agar ek poora lot + margin + costs capital se upar ho to scenario paper-trading-only rahega. Example: 1 lot = 100 units aur premium ₹10/unit ho to 1 poora lot ₹1,000 ka hoga; ₹10,000 one-lot contract ke liye ₹1,000–₹5,000 se 1 lot bhi nahi aa sakta. Higher lot value se profit aur loss dono badh sakte hain; guaranteed higher percentage return NAHI milta.
- Instrument selection sirf maximum leverage, high lot value ya low unit price dekhkar NAHI karna. Risk-adjusted capital efficiency, liquidity, maximum loss, tail reserve aur data quality dekhna zaroori hai. Leverage ko alone pass/fail metric NAHI banana.
- **High-notional / low-premium leverage concept:** user ke concept ko pehle **research/backtest hypothesis** ke roop mein test karna hai, real-money live trade ke roop mein NAHI. High lot notional value + low unit premium high leverage/kam premium outlay create kar sakta hai, lekin guaranteed profit ya kam risk NAHI mana jayega. Opposite premium move poora premium + costs lost kar sakta hai. Har candidate ke liye integer lot cost, applicable margin, costs, maximum loss, tail reserve, liquidity aur genuine contract data required; missing data fail closed. Live trading/bot tabhi jab bot-ready gate pass ho.
- Deep-OTM / high-WR evidence gate: kisi bhi high-WR claim ko raw trade logs aur actual exit-based P&L ke bina proof mat mano. Full session coverage including non-traded days aur skip rate record karna zaroori hai. Selected-session audits, peak-price claims, ya inconsistent audit fields independent verification nahi hain.
- Deep-OTM evaluation WR alone par NAHI karna. Net P&L, profit factor, max drawdown, worst trade, loss frequency, actual traded option prices, strike/delta/distance, expiry, liquidity, costs, aur available OOS behavior dekhna zaroori hai. Koi universal “200 losses” tolerance NAHI hai; risk capital, maximum loss per trade, aur drawdown budget se decide hoga.
- Bot-ready gate: strategy rules finalized + minimum 2 instrument tests (preferably 4) with same/consistent results + out-of-sample/holdout + costs + capital/risk validation + data coverage + independent verification. Isse pehle bot NAHI banana, deploy karna ya live-ready claim karna.
- Candidates #1–#5 abhi single-underlying/index research hain; deep-OTM candidates #6–#11 bhi research-only hain. Multi-instrument gate abhi pass nahi kiya gaya. Unka status research-only rahega.
