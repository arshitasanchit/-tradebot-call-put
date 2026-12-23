# Bot 2 Backtest README

Ye file Bot 2 ke backtests ko same system se chalane ka standard guide hai. Pehle small sample, phir full run. Scan estimate par bake kabhi nahi.

## 1. Pehle kya padho

- `bot2/BOT2_MASTER.md` — baked rules, ban list, king/non-king rules.
- `bot2/harness/STATE.json` — current state aur resume point.
- Existing scripts as template:
  - `bot2/harness/exp437_kingday_10y_backtest.py`
  - `bot2/harness/exp438_kingday_premium_backtest.py`
  - `bot2/harness/exp476_kingday_baked_rules.py`

## 2. Data kahan se aata hai

Existing king-day backtest data:

- Options: `bot2/harness/data/india_options_2023/`
- Spot: `harness/data/india_1min/BANKNIFTY_1min_2023.csv`
- 10-year verification docs mein Kaggle 2020-24, Dhan 2021-26, Zenodo 2017-20 ka mention hai.

Naya data aa sake to:

- Same folder structure use karo ya script mein explicit path do.
- Canonical existing data files overwrite NAHI karo.
- Naya data = naya baseline. Verify karne ke baad `STATE.json` / `CHECKPOINT.md` update karo aur data source record karo.
- Credentials, tokens ya private keys kabhi README, config ya results mein NAHI daalo.

## 3. Backtest kaise chalaye

1. Naya experiment script `bot2/harness/exp<N>_....py` banao.
2. Sirf required dates/instruments load karo. King/non-king split ke liye existing `exp442_variants.king_day` logic use karo.
3. Rules apply karo: BUY-only, full costs, no overnight, sequential bar-close exits, no look-ahead.
4. Pehle small sample run karo (`--limit` support ho to), phir full window.
5. Progress/results `bot2/harness/data/` mein experiment prefix ke saath save karo.
6. Bake se pehle engine verify, tests aur official bake bar complete karo.

Small sample example:

```bash
python bot2/harness/exp476_kingday_baked_rules.py --limit 2 --output-dir /tmp/exp476_small
```

Small sample pass hone ke baad hi full run karo. Full run heavy ho sakta hai, isliye serial/limited-parallel use karo.

## 4. Chunk aur parallel window backtests

Do existing systems hain:

### A. Quick chunk audit — `bot2/harness/chunk_run.py`

- Trading days ko N chunks mein todta hai (default 10 chunks, roughly 2 months each).
- Har chunk official stack ko separately chalata hai.
- `--parallel N` chunks ko concurrently run karta hai using `ThreadPoolExecutor`.
- Combined net = chunk nets ka sum. Har chunk fresh balance se shuru hota hai, isliye ye continuous run ka EXACT match nahi; ye audit approximation hai. DD = max chunk DD, aur chunk boundary par warm-up reset ho sakta hai.
- Ye script SPY official-stack inputs (`--csv`, `--json`) ke liye hai; Bot 2 exact rules ke liye state-carry method use karo.

Example shape:

```bash
python bot2/harness/chunk_run.py --chunks 10 --parallel 3 --csv <input.csv> --json <breadth.json> --label BOT2_CHUNK
```

### B. Exact state-carry chunks — `bot2/harness/chunkkit.py`

Exp370 rule: parallel chunks state-carry format mein hone chahiye. Warmup-only naive chunks BANNED hain.

System:

1. Phase 1: sequential pass, har chunk boundary par poora state snapshot save karta hai.
2. Phase 2: parallel workers boundary state restore karke apne bar-window process karte hain.
3. Trades chunk order mein stitch hote hain.
4. `verify=True` par long single run se bit-exact compare hota hai. Mismatch = results invalid.

Simulator ke liye required protocol: `process`, `fill_pending`, `mark`, `snapshot`, `restore`, `.trades`, `.maxdd`, `.pos`.

Usage:

```python
run_state_carry(sim_factory, bars, nchunks=30, npar=3, verify=True)
```

Sandbox load control ke liye pehle serial, phir limited parallel (`npar` roughly 2-5). Heavy parallelism avoid karo.

## 5. Bake rule

Rule bake tab hi karo jab:

- Pre-registered backtest pass ho.
- Full official stack par engine verify ho.
- Direction-split, stack-minus-one, interaction check complete ho.
- DD bar pass ho: net badhe aur drawdown kharab na ho.
- Rejects disabled-by-default + tests hon.
- Re-baseline ho aur chunk audit pass ho (10 chunks x ~2 months; pass = 6/10+ chunks positive).

`SCAN_ONLY_NOT_BAKE_ELIGIBLE` result live deployment/bake proof nahi hai.

## 6. Sandbox overload se bachne ka rule

- Ek time par ek chhota step/batch.
- Previous command/process complete/clear hone ke baad hi next step.
- Pehle serial small run, phir limited parallel.
- Poora 13GB repo clone/read karne ki zarurat nahi; targeted files/API use karo.
