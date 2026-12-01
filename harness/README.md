# Harness — poora experimentation setup (repo-persisted)

Ye directory ka maqsad: **fresh chat ya sandbox reset ke baad bhi ek ek tinka
resume ho jaye.** /tmp wipe ho jaye to bhi sab yahan se wapas aata hai.

**Kya missing/blocked hai aur kaise restore hoga: repo-root ke `RESTORE.md`
me** (data, keys, APK, live-run, data-limitations — sab ek jagah).

## Fresh-chat resume steps (order me)

1. Repo clone karo (branch **master** — default branch `main` purana hai):
   ```
   gh repo clone arshitasanchit/-tradebot-call-put /workspace/tradebot-call-put
   cd /workspace/tradebot-call-put && git checkout master
   ```
2. `pip install -r requirements.txt` (pytest included)
3. Data restore:
   - `python harness/setup_data.py --from-repo` (ab POPULATED hai, exp112 se — guaranteed same baseline)
   - ya: `python harness/setup_data.py --fetch-yf` (yfinance — keys KI ZAROORAT NAHI)
   - ya keys ke saath: `--fetch` (Alpaca; NAYA data — baseline shift ho sakta hai, step 4 zaroori)
4. Baseline verify: `python harness/official_stack.py`
   - Expected (original data): `official_stack: 26 trades net +5598.75 win% 69.2 dd -17.19 boosted 6`
   - Agar alag aaya (naya data): **ye naya official baseline hai** — CHECKPOINT.md me update karo, purane numbers se compare band
5. `python -m pytest tests/ -q` — sab pass hone chahiye
6. `CHECKPOINT.md` padho — OFFICIAL BAKE BAR + poori journey wahin hai

## Files

- `verify84b.py` — MASTER engine-verify harness (byte-identical /tmp copy).
  `run(label, box_th, ign_th, mult, fl_th, fl_mult, mp_th, mp_mult, gh_mult, riskx=None, **fx)`.
  SAB baked mults `riskx` se aate hain, file me kuch hardcoded nahi.
- `official_stack.py` — RX + BASE + `run_official()`. Ek command baseline.
- `setup_data.py` — data re-setup (--from-repo / --fetch-yf / --fetch)
- `data/` — canonical SPY 60d 5m csv + breadth json repo-copies (exp112 se COMMITTED)
- `STATE.json` — machine-readable current state (har round update)
- `bootstrap.py` — fresh-chat ek-command auto-setup
- `scan112.py` — exp112 ka scan (Fib + RSI divergence) — example ke liye rakha

## OFFICIAL STACK (exp107/exp110 ke baad, exact invocation)

```python
from harness.official_stack import run_official, RX, BASE
run_official()   # -> 27 trades net +5458.55 win% 66.7 dd -89.88 boosted 6
                 #    (exp112 se NAYA canonical baseline; purana +5598.75/-17.19
                 #     historical; dd harness-units = pct x 100)
```

## Scan/verify house-gotchas (sab exps me seekhe gaye)

- `bullseye_th=0.3` BASE me dena bhool gaye → stack silently revert (2 baar phansa)
- Engine run ~35s each — batch max 3-4 per command
- Scan estimates par bake KABHI nahi — sirf engine (exp102: blocking-cascade ne
  +5132 estimate ko +1891 par giraya)
- Monster-check scan stage par: candidate ka set me +956/+1039/+1273/+1303
  "monsters" hain to boost = leverage, edge nahi (WR-boost-blows-dd, 15+ baar)
- Direction-split: dono direction jeet-ti hain = volatility-magnet, reject
- PaperBroker.balance buy ke BAAD ka hota hai — pre-buy balance capture karo (exp109 lesson)
- `direction.value` lowercase ("call"/"put"); `_atr14` ko 15+ bars chahiye;
  `_bars(20)` fixture me last bar 10:27 (3-min spacing, 9:30 se)
- Thresholds `strategy:` YAML section me, mults `risk:` section me
- Rejected wirings DISABLED-BY-DEFAULT commit hote hain (0.0 / false / 1.0) + tests

## OFFICIAL BAKE BAR (CHECKPOINT.md me bhi hai — 8 steps)

1. Full official stack par scan: n/WR/net/avg + full pnl lists + monster-check
2. Direction-split; dono-direction-win = reject
3. Engine verify MANDATORY (scan estimate kabhi bake nahi)
4. Stack-minus-one contribution (dead weight = un-bake candidate)
5. Interaction check (combined runs; individual deltas sum nahi hote)
6. dd bar: net badhe AND dd kharab na ho (dd-protectors allowed)
7. Rejects disabled-by-default + tests
8. Har bake ke baad re-baseline (contributions stack-dependent hain)
