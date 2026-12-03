"""exp193 — COMBINED-BRIDGE (user ka bridge-sawal ka direct test).

exp192 ne 10 removal-candidates ko individually RETAIN kiya (official harm
chhota tha). Bridge-sawal: kya sab ek saath hatane se (combined un-bake)
10y bada + aata hai aur official no-harm/better rehta hai?

Subsets (individually official delta ke hisaab se):
  ALL10  = secret, bos, vol_dry, after_loss, or_break, flash_sale,
           delta_fade, doji, tight_cross, bullseye -> sab 1.0
  MILD4  = vol_dry (-5.44), or_break (-7.92), delta_fade (-11.17),
           after_loss (-39.26)
  MILD6  = MILD4 + secret (-57.69) + tight_cross (-81.62)

Baseline (post-#37): 10y +6071.49 / 784t / dd -1132.76; official +5902.50.
Bake bar: official no-harm/better + 10y better + dd same/better.
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp189_batch as B

M10 = ["secret_mult", "bos_mult", "vol_dry_mult", "after_loss_mult",
       "or_break_mult", "flash_sale_mult", "delta_fade_mult", "doji_mult",
       "tight_cross_mult", "bullseye_mult"]
MILD4 = ["vol_dry_mult", "or_break_mult", "delta_fade_mult", "after_loss_mult"]
MILD6 = MILD4 + ["secret_mult", "tight_cross_mult"]

COMBOS = [
    ("all10", M10),
    ("mild4", MILD4),
    ("mild6", MILD6),
]

if __name__ == "__main__":
    t0 = time.time()
    print("=== EXP193 COMBINED-BRIDGE ===", flush=True)
    for tag, mults in COMBOS:
        over = {"risk": {m: 1.0 for m in mults}}
        B.run_10y(f"e193_{tag}", over)
        B.run_local(f"e193_{tag}_official", over)
    print(f"EXP193 BRIDGE DONE in {time.time()-t0:.0f}s", flush=True)
