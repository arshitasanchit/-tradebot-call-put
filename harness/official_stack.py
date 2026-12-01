"""OFFICIAL STACK runner — ek command me official baseline reproduce.

Usage (repo root se):
    python harness/official_stack.py

EXPECTED (canonical data, exp112 se — SPY 5m 2026-09-04..11-30):
    official_stack: 27 trades net +5458.55 win% 66.7 dd -89.88 boosted 6
    (purana +5598.75/-17.19 historical hai; dd harness-units = pct x 100)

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
RX = dict(round_near_mult=2.5, secret_mult=2.5, bullseye_mult=5.0,
          consec_loss_mult=1.0, consec_loss_th=2, crook_up_mult=2.0,
          operator_mult=2.0, gamma_expiry_mult=2.0, delta_fade_mult=2.0,
          va_breakout_mult=2.0, tpo_single_mult=1.0, tight_cross_mult=1.5,
          crowd_rush_mult=2.0, gap_dn_mult=2.0,
          doji_mult=2.0, no_csd_mult=2.0)

# Official stack ke strategy-side overrides (strategy: section)
BASE = dict(min_flags=1, bullseye_th=0.3, min_truth_score=3,
            crowd_rush_th=1.386, gap_dn_boost_th=-4.567,
            doji_body_frac=0.25, csd_lookback=4)

# positional args (verify84b.run): box_th, ign_th, mult, fl_th, fl_mult
POS = (3.434, 1.235, 2.0, 1.986, 2.0)


def run_official(label="official_stack", risk_over=None, fx_over=None):
    """Official stack ek run. risk_over/fx_over dict se kuch bhi override."""
    riskx = dict(RX)
    riskx.update(risk_over or {})
    fx = dict(BASE)
    fx.update(fx_over or {})
    run(label, *POS, riskx=riskx, **fx)


if __name__ == "__main__":
    run_official()
