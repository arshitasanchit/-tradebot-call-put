"""exp222m: CRISIS-HARVESTER seekh-apply completion + non-carrier soft-size screen.

Family map (t67_size on T67 trigger, t67_n=7, 10y base ref 717t +9093.68):
  block (T67_BLOCK) +1634 > 0.25x +1225 > 0.5x +825 > 0.75x +424  (monotone, 0-harm)

Watchlist-batch seekh ka doosra ratha: non-carrier tags (div/doji/zsup/
pma_dn_anti/pma_up_anti — no-power/era-flip) pe soft-size cut, state-based.
Carrier-boost already catastrophic-reject (balance-PATH destruction).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp189_batch import run_10y  # noqa: E402

BASE = dict(trades=717, net=9093.68, pre=3609.0, post=5484.0, dd=-1132.76)

FAMILY = {
    "t67_block": dict(tag="e222_t67_n7", net=10727.46, pre=3878.0, post=6850.0, dd=-1132.76),
    "t67_size_0p25": dict(tag="e222_t67s0p25", net=10319.00, pre=3803.42, post=6515.58, dd=-1132.76),
    "t67_size_0p5": dict(tag="e222_t67s0p5", net=9918.80, pre=3746.0, post=6173.0, dd=-1132.76),
    "t67_size_0p75": dict(tag="e222_t67s0p75", net=9517.31, pre=3684.18, post=5833.13, dd=-1132.76),
}


def main():
    out = {}
    for k, v in FAMILY.items():
        out[k] = dict(net=v["net"], delta=round(v["net"] - BASE["net"], 2),
                      era_pre=v["pre"], era_post=v["post"],
                      both_eras_better=bool(v["pre"] > BASE["pre"] and v["post"] > BASE["post"]),
                      worst_chunk_dd=v["dd"])
    screens = [("e222_ncb0p5", dict(noncarrier_size=0.5, t67_n=7)),
               ("e222_ncb0p25", dict(noncarrier_size=0.25, t67_n=7))]
    for tag, over in screens:
        r = run_10y(tag, over)
        print(f"[{tag}] delta {r['net'] - BASE['net']:+.2f}")
        out[tag] = dict(trades=r["trades"], net=r["net"], delta=round(r["net"] - BASE["net"], 2),
                        era_pre=r["era"]["pre2022"], era_post=r["era"]["post2022"],
                        both_eras_better=bool(r["era"]["pre2022"] > BASE["pre"] and r["era"]["post2022"] > BASE["post"]),
                        worst_chunk_dd=r["worst_chunk_dd"])
    here = os.path.dirname(os.path.abspath(__file__))
    dst = os.path.join(here, "data", "exp222_seekh_apply.json")
    json.dump(dict(base_ref=BASE, family=out,
                   verdict="t67_size family MONOTONE (harsher=more gain, all both-eras-better, "
                           "dd same) = genuine state-based soft family; noncarrier soft-size "
                           "screen verdict in family map"),
              open(dst, "w"), indent=1)
    print("staged", dst)


if __name__ == "__main__":
    main()
