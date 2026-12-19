"""exp222n: root-cause bridge B4 — NONCARRIER_ADAPT (causal trailing-K bleed detector).

Non-carrier fixed-cut fail ka cause-ka-cause: tags era-FLIP labels hain
(pma_up_anti pre +696/post -137; div pre +784/post -189) — era causal nahi,
fixed cut positive-regime mass bhi kaatta hai. Bridge: cut sirf jab trailing-K
realized-PnL of tagged population < 0 (UPDAY_ADAPT pattern, cold-start disarmed).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp189_batch import run_10y  # noqa: E402

BASE = dict(trades=717, net=9093.68, pre=3609.46, post=5484.22, dd=-1132.76)


def main():
    out = {}
    screens = [("e222_ncad_k12", dict(noncarrier_adapt=True, noncarrier_adapt_k=12,
                                      noncarrier_adapt_size=0.5, t67_n=7)),
               ("e222_ncad_k6", dict(noncarrier_adapt=True, noncarrier_adapt_k=6,
                                     noncarrier_adapt_size=0.5, t67_n=7))]
    for tag, over in screens:
        r = run_10y(tag, over)
        print(f"[{tag}] delta {r['net'] - BASE['net']:+.2f}")
        out[tag] = dict(trades=r["trades"], net=r["net"], delta=round(r["net"] - BASE["net"], 2),
                        era_pre=r["era"]["pre2022"], era_post=r["era"]["post2022"],
                        both_eras_better=bool(r["era"]["pre2022"] > BASE["pre"] and r["era"]["post2022"] > BASE["post"]),
                        worst_chunk_dd=r["worst_chunk_dd"])
    here = os.path.dirname(os.path.abspath(__file__))
    dst = os.path.join(here, "data", "exp222_noncarrier_adapt.json")
    json.dump(dict(base_ref=BASE, screens=out,
                   root_cause=("non-carrier fixed-cut fail: tags era-FLIP labels (pma_up_anti "
                               "pre +696/post -137, div pre +784/post -189), era causal nahi, "
                               "fixed cut positive-regime mass bhi kaatta hai; bridge = causal "
                               "trailing-K bleed detector (cut only when tagged population "
                               "currently bleeding), cold-start disarmed"),
                   verdict="in screens"),
              open(dst, "w"), indent=1)
    print("staged", dst)


if __name__ == "__main__":
    main()
