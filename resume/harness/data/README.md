# harness/data — STAGED EVIDENCE

Ye folder staged raw/results JSON evidence ke liye hai. Current expiry-put snapshot:

- `expiry_put_aggregate.json` — 2020–2024 aggregate metrics.
- `expiry_put_results/` — per-year, per-variant per-trade result JSON copies.

Canonical backtest inputs/outputs aur rerun instructions: `backtest/README.md`. Aggregate verify:

```bash
python3 backtest/aggregate_results.py
```

Naya staged result aaye to turant yahan copy + `memory/` entry + repo commit karo (MID-ROUND BACKUP trigger #2).
