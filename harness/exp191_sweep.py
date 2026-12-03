"""exp191 — COMPLETE BHUKAR-SWEEP: har active bake ka leave-one-out (10y, PAR=8).

exp190 seekh: removal bhi improvement hai. Ab HAR experiment ke baked artifact
pe wahi test — ek bhi skip nahi. 25 variants:
  - 14 RX sizing mults -> 1.0
  - 10 risk mults -> 1.0
  - pocket_block (bake #35) -> OFF
Baseline (naya, post-#36): 10y +4087.57 / official +5902.50.
Bake-removal bar: 10y net bada + dd same/better -> phir official check (exp192).
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "harness"))
import exp189_batch as B

VARIANTS = []
for m in ["round_near_mult", "secret_mult", "bullseye_mult", "crook_up_mult",
          "operator_mult", "delta_fade_mult", "va_breakout_mult", "tight_cross_mult",
          "crowd_rush_mult", "gap_dn_mult", "doji_mult", "no_csd_mult",
          "gas_ignite_mult", "flash_sale_mult"]:
    VARIANTS.append((f"loo_{m}", {"risk": {m: 1.0}}))
for m in ["after_loss_mult", "event_day_mult", "vol_rising_mult", "vol_dry_mult",
          "or_break_mult", "chop_mult", "bos_mult", "breadth_strong_mult",
          "dead_zone_mult", "high_vol_mult"]:
    VARIANTS.append((f"loo_{m}", {"risk": {m: 1.0}}))
VARIANTS.append(("loo_pocket_block", {"fx": {"pocket_block": False}}))

if __name__ == "__main__":
    t0 = time.time()
    print(f"=== EXP191 COMPLETE LOO SWEEP: {len(VARIANTS)} variants ===", flush=True)
    json.dump(dict(baseline_official=5902.50, baseline_10y=4087.57,
                   variants=[v[0] for v in VARIANTS]),
              open(f"{B.OUT}/exp191_plan.json", "w"), indent=1)
    B.run_10y("e191_baseline", {})
    for tag, over in VARIANTS:
        B.run_10y(f"e191_{tag}", over)
    print(f"EXP191 SWEEP DONE in {time.time()-t0:.0f}s", flush=True)
