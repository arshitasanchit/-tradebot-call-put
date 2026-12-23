# Bot 2 — CHECKPOINT & RESUME DOCUMENT
## Last Updated: 2026-12-19 | Session: Bridge Rules Baseline

---

## CURRENT STATUS: BASELINE ESTABLISHED ✅

### Baseline Metrics (Bridge Rules — TE Exit Only, CE only)
```
Total Trades:     382
Total Net PnL:    +Rs 1,31,512
Win Rate:         47.9%
Avg Trade:        +Rs 344
Profit Factor:    > 1.0 ✅
```

### Baseline Rules
```
ENTRY:
  - Morning move >= 0.1% (09:16 to 09:20 spot move)
  - Direction: UP only (CE)
  - Entry at 09:20
  - No big gap (> 1.5% prohibited)

EXIT:
  - TE at 11:30 (PRIMARY — profitable!)
  - NO tight SL (-20% REMOVED — ye sabse important fix tha)
  - PT uncapped (no profit target cap)
  - EOD at 15:25 (last resort)

PROHIBITED:
  - Filterless trading
  - Tight SL (-20%) — 153 trades, 0% WR, -Rs 3,53,637 loss
  - Against-direction trades
  - Chhote moves (< 0.1% morning move)
  - Bada gap (> 1.5%)
  - EOD hold bina exit logic
```

---

## KEY FINDING (Sabse Important)

```
TE (11:30 exit) trades:  382 trades | +Rs 1,31,513 | 47-49% WR  ✅ PROFITABLE
SL (-20%) trades:        153 trades | -Rs 3,53,637 | 0% WR      ❌ ALL LOSSES
EOD trades:              129 trades | -Rs 16,567   | 39% WR      ⚠️ near break-even
```

**Matlab:** Tight SL hatana aur TE exit use karna = strategy profitable!

---

## IMPROVEMENT AREAS (Baseline se aage)

### 1. Threshold Optimization
| Parameter | Current | Tested Better | WR Improvement |
|-----------|---------|---------------|----------------|
| CE Dir move_pct | 0.10 | 0.25 | 48.7% → 58.1% |
| CE PC gap | 0.5% | 1.0% | 46.6% → 60.0% |

### 2. Weak Years (2024, 2025)
- 2024: -Rs 11,648 | 18.2% WR | avg move 0.157
- 2025: -Rs 8,091 | 31.6% WR | avg move 0.172
- Issue: Chhote morning moves = chhote profits = costs eat

### 3. Winners vs Losers
- Winners avg move_pct: 0.178
- Losers avg move_pct:  0.174
- Difference: 0.005 (tiny — move size alone enough nahi)

---

## FILES IN REPO

### bot2/analysis/
- `TRADING_RULES_BRIDGE.md` — Complete rules document
- `BASELINE_BRIDGE_RULES.md` — Baseline metrics
- `analyze_all_losses.py` — Loss analysis script
- `analyze_all_profits.py` — Profit analysis script
- `improvement_analysis.py` — Threshold optimization
- `bridge_backtest_v2.py` — Bridge backtest script

### bot2/backtest_results/
- `EVERY_LOSING_TRADE_REASON.csv` — 1,787 losing trades with reasons
- `EVERY_PROFITABLE_TRADE_REASON.csv` — 1,171 profitable trades with reasons
- `ce_dir_*.csv` — CE Directional results (2017-2026)
- `ce_profitcond_*.csv` — CE Profit Condition results
- `ce_raw_*.csv` — CE Raw (filterless) results
- `kingday_cap_*.csv` — PE King Day (SL cap) results
- `all_loss_causes.csv` — Old loss causes list

### bot2/
- `GENUINE_BACKTEST_DATA.md` — Data sources README
- `genuine_data_sources.json` — JSON catalog
- `BOT2_MASTER.md` — Old master (KING DAY rules — TO BE REMOVED)

---

## DATA SOURCES (Verified)

### 2017-2020 (Zenodo):
- `options_YYYY.parquet` — Nifty options 1-min
- `spot_YYYY.parquet` — Nifty spot 1-min

### 2021-2025 (artist-23 HuggingFace):
- `ATM_CE.parquet`, `ATM_PE.parquet` — ATM options with spot

### 2026 (rissin + technovusin):
- `NIFTY_2026.parquet` — Options
- `spot_2026.parquet` — Spot

---

## NEXT STEPS (For New Session)

1. **Threshold optimization apply karo:**
   - CE Dir: move_pct >= 0.25 (58.1% WR)
   - CE PC: gap >= 1.0% (60.0% WR)

2. **Weak years fix:** 2024/2025 mein higher threshold ya market regime filter

3. **Exit time test:** 11:00, 12:00, 13:00 vs 11:30

4. **Position sizing:** Risk-based (2% capital per trade)

5. **Remove old KING DAY rules** from BOT2_MASTER.md

---

## HOW TO RESUME

```bash
# Clone repo (partial)
gh repo clone arshitasanchit/-tradebot-call-put /workspace/github__arshitasanchit__-tradebot-call-put -- --depth 1 --filter=blob:none --no-checkout

# Checkout branch
cd /workspace/github__arshitasanchit__-tradebot-call-put
git checkout vibe/genuine-data-readme-7b730d

# Read baseline
cat bot2/analysis/BASELINE_BRIDGE_RULES.md
cat bot2/analysis/TRADING_RULES_BRIDGE.md

# Check results
cat bot2/backtest_results/EVERY_LOSING_TRADE_REASON.csv | head -20
```

---

## PR #13
https://github.com/arshitasanchit/-tradebot-call-put/pull/13
