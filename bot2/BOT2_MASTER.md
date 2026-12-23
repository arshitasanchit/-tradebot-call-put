# BOT 2 MASTER — DEPRECATED
### Old "KING DAY" strategy removed. See new baseline below.

---

## CURRENT BASELINE: BRIDGE RULES (TE Exit Only)

Old KING DAY / non-KING DAY rules ko remove kar diya gaya hai.
Naya baseline: **Bridge Rules** — TE exit (11:30), no tight SL.

### Metrics
```
Trades: 382 | Net: +Rs 1,31,512 | WR: 47.9%
```

### Rules Summary
- Entry: Morning move >= 0.1% (CE only, UP direction)
- Exit: TE at 11:30 (NO tight SL)
- Prohibited: Filterless, tight SL, against-direction, small moves, big gap

### Full Documentation
- `bot2/CHECKPOINT_RESUME.md` — Complete resume guide
- `bot2/analysis/BASELINE_BRIDGE_RULES.md` — Baseline metrics
- `bot2/analysis/TRADING_RULES_BRIDGE.md` — Full rules

---

## DEPRECATED: OLD KING DAY STRATEGY

Ye rules ab active nahi hain. Inhe delete kar diya gaya:
- ARM-1: "GAP-DOWN GADDAR" (PE king day)
- ARM-2: "DIP KA DANA"
- King days / non-king days classification
- Tuesday/Thursday only rule

Naya approach: CE only, TE exit, no tight SL. See baseline above.
