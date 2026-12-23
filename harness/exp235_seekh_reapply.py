"""exp235: selection-seekh RE-APPLY on post-BAKE#44 base.

Seekh: "sab trades me se sirf wahi 2.2% chunna jahan operator ka aftermath
kaam kar raha hai — baaki ko chhodna." Direct applications purane base
(717t +9,093.68) pe measured: boost catastrophic, fixed-cut negative,
adaptive dead. exp234 seekh: bakes #39-44 ke baad populations FLIP hoti
hain (T7 winners->carriers proof) — to non-carrier soft-cut current base
(522t +18,112.26) pe fresh screen (keys default-off, no surgery).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp189_batch import run_10y  # noqa: E402

BASE = dict(trades=522, net=18112.26, pre=7878, post=10234, dd=-793.31)


def main():
    out = {}
    screens = [("e235_nc05", dict(noncarrier_size=0.5)),
               ("e235_nc025", dict(noncarrier_size=0.25)),
               ("e235_nc075", dict(noncarrier_size=0.75))]
    for tag, over in screens:
        r = run_10y(tag, over)
        print(f"[{tag}] delta {r['net'] - BASE['net']:+.2f}")
        out[tag] = dict(trades=r["trades"], net=r["net"], delta=round(r["net"] - BASE["net"], 2),
                        era_pre=r["era"]["pre2022"], era_post=r["era"]["post2022"],
                        both_eras_better=bool(r["era"]["pre2022"] > BASE["pre"] and r["era"]["post2022"] > BASE["post"]),
                        worst_chunk_dd=r["worst_chunk_dd"])
    here = os.path.dirname(os.path.abspath(__file__))
    dst = os.path.join(here, "data", "exp235_seekh_reapply.json")
    json.dump(dict(round="exp235 selection-seekh re-apply on post-#44 base (user: seekh ko apply karo, result dekho)",
                   base_ref=BASE, screens=out,
                   prior_art=("purane base pe: boost catastrophic (balance-path), noncarrier fixed-cut 0.5x -93/0.25x -150, "
                              "adaptive trailing dead (0-1 triggers); current-base re-test exp234 population-flip seekh se"),
                   verdict="in screens"),
              open(dst, "w"), indent=1)
    print("staged", dst)


if __name__ == "__main__":
    main()
