"""OFFICIAL STACK runner — ek command me official baseline reproduce.

Usage (repo root se):
    python harness/official_stack.py

EXPECTED (SPY 60d 5m harness data par, exact):
    official_stack: 22 trades net +5731.07 win% 77.3 dd -17.19 boosted 5

FROZEN-LEGACY VERIFIER (exp297c reconcile): ye verify84b/60d-era stack hai -
authoritative verifier ab harness/exp189_batch.py run_local('EXACT', {}) hai
(101t +6203.68 baseline, STATE.json dekho). Legacy numbers bakes se drift
hue hain (boosted 5 = gamma_fri removal #36 + sizing bakes ka shared-default
effect); upar wala ACTUAL current output hai - use fresh note karo.

Agar ye print NAHI aaya to data ya stack galat hai — aage ke results par
bharosa mat karo. (Data /tmp/spy_60d_5m.csv + /tmp/breadth_5m.json chahiye;
naya data fetch kiya to baseline numbers shift ho sakte hain — pehle ye
runner chala ke naya official baseline note karo, phir usi se compare.)

Naye experiments ka pattern:
    from harness.official_stack import run_official, RX, BASE
    run_official()                                  # baseline check
    run_official("candidate_3x", {"no_csd_mult": 3.0}, {"csd_lookback": 6})
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify84b import run  # noqa: E402

# SAB baked sizing mults (risk: section, config.example.yaml se 1:1)
# exp355 honest strad1 overlay (10y LOO, harness/data/exp355_honest_overlay.json):
# secret/tight_cross/bullseye/doji/gap_dn removal se performance IMPROVE hui
# (deltas -694.67/-297.91/-230.15/-155.13/-81.53) — sim-leverage-8 IV-blind
# lens me bakes the, honest per-day IV lens me fraud. UN-BAKED.
# exp356 honest overlay: va_breakout bhi UN-BAKED (delta -97.33 — exp354 ka
# "best KEEP" +831.74 honest lens me fraud nikla). round_near/nocsd/delta_fade/
# operator/crook KEEP; gamma_expiry INERT (delta 0.00).
RX = dict(round_near_mult=2.5, secret_mult=1.0, bullseye_mult=1.0,
          consec_loss_mult=1.0, consec_loss_th=2, crook_up_mult=2.0,
          operator_mult=2.0, gamma_expiry_mult=2.0, delta_fade_mult=2.0,
          va_breakout_mult=1.0, tpo_single_mult=1.0, tight_cross_mult=1.0,
          crowd_rush_mult=1.0, gap_dn_mult=1.0,
          doji_mult=1.0, no_csd_mult=2.0)

# Official stack ke strategy-side overrides (strategy: section)
# exp358 honest 10y LOO (harness/data/exp358_basepos_loo.json): min_truth_score
# 3->4 (+248.11 honest, dd -3304->-2996, 325 fraud trades gate out) aur
# gap_dn_boost_th -4.567->0.0 (+297.17) — dono baked values corrected.
# Baaki 9 knobs KEEP (min_flags=1 sabse strong +3,099).
BASE = dict(min_flags=1, bullseye_th=0.3, min_truth_score=4,
            crowd_rush_th=1.386, gap_dn_boost_th=0.0,
            doji_body_frac=0.25, csd_lookback=4)

# positional args (verify84b.run): box_th, ign_th, mult, fl_th, fl_mult
POS = (3.434, 1.235, 2.0, 1.986, 2.0)


def run_official(label="official_stack", risk_over=None, fx_over=None, pos_over=None):
    """Official stack ek run. risk_over/fx_over/pos_over dict se kuch bhi override."""
    riskx = dict(RX)
    riskx.update(risk_over or {})
    fx = dict(BASE)
    fx.update(fx_over or {})
    pos = dict(zip(("box_th", "ign_th", "mult", "fl_th", "fl_mult"), POS))
    pos.update(pos_over or {})
    run(label, pos["box_th"], pos["ign_th"], pos["mult"], pos["fl_th"], pos["fl_mult"],
        riskx=riskx, bookscore_block=True, **fx)


if __name__ == "__main__":
    run_official()
