"""exp222p: MISSED-PROFIT forensics — 10y me kahan profit book nahi kiya.

Do lenses, har gate ka counterfactual relaxation (base 717t +9093.68):
  A) ENTRY-gates: signal tha par gate ne roka -> relax karke 10y delta
     (rsi-extreme block, block_call_after, sweep-fades block, vol-dead-zone,
      min_truth_score)
  B) EXIT-gates: book jaldi / stop kaat gaya -> tp 9->18, time_stop 18->36,
     stop 27->40
Positive delta = quantified missed opportunity (bake-bar candidate).
Negative delta = gate protective (U1 family confirm).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp189_batch import run_10y, run_local  # noqa: E402

Y10 = dict(trades=717, net=9093.68, pre=3609.46, post=5484.22, dd=-1132.76)
OFF = dict(trades=22, net=5731.07, dd=-17.19)

SCREENS = [
    ("mp_rsi_off", dict(rsi_block_hi=100.0, rsi_block_lo=0.0)),
    ("mp_callafter_off", dict(block_call_after=24.0)),
    ("mp_sweep_off", dict(block_sweep_fades=False)),
    ("mp_voldead_off", dict(entry_vol_dead_zone=())),
    ("mp_truth_off", dict(min_truth_score=0)),
    ("mp_tp18", dict(tp_pct=18.0)),
    ("mp_tstop36", dict(time_stop_bars=36)),
    ("mp_sl40", dict(stop_loss_pct=40.0)),
]


def main():
    out = {}
    for tag, over in SCREENS:
        o = run_local(tag + "_off", {"fx": over})
        off_ok = o["net"] >= OFF["net"] - 0.01
        r = run_10y(tag, {"fx": over})
        print(f"[{tag}] official {o['trades']}t {o['net']:+.2f} (non-worse {off_ok}) | "
              f"10y {r['trades']}t {r['net']:+.2f} delta {r['net'] - Y10['net']:+.2f} "
              f"pre {r['era']['pre2022']:+.0f} post {r['era']['post2022']:+.0f} dd {r['worst_chunk_dd']}")
        out[tag] = dict(fx=over,
                        official=dict(trades=o["trades"], net=o["net"], dd=o["dd"], non_worse=off_ok),
                        y10=dict(trades=r["trades"], net=r["net"], delta=round(r["net"] - Y10["net"], 2),
                                 era_pre=r["era"]["pre2022"], era_post=r["era"]["post2022"],
                                 worst_chunk_dd=r["worst_chunk_dd"],
                                 both_eras_better=bool(r["era"]["pre2022"] > Y10["pre"] and r["era"]["post2022"] > Y10["post"])))
        json.dump(dict(base_off=OFF, base_y10=Y10, screens=out),
                  open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp222_missed_profit.json"), "w"), indent=1)
    print("DONE")


if __name__ == "__main__":
    main()
