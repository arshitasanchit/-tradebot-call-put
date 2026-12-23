import json, os, sys
sys.path.insert(0, 'harness')
from exp189_batch import run_10y
BASE = dict(net=18112.26, pre=7878, post=10234)
out = {}
screens = [
    ("e237b_tp11", dict(fx={"tp_pct": 11.0})),
    ("e237b_tp12", dict(fx={"tp_pct": 12.0})),
    ("e237b_tp10g375", dict(fx={"tp_pct": 10.0, "time_stop_min_gain_pct": 3.75})),
]
for tag, over in screens:
    r = run_10y(tag, over)
    print(f"[{tag}] delta {r['net'] - BASE['net']:+.2f}")
    out[tag] = dict(trades=r["trades"], net=r["net"], delta=round(r["net"] - BASE["net"], 2),
                    era_pre=r["era"]["pre2022"], era_post=r["era"]["post2022"],
                    both_eras_better=bool(r["era"]["pre2022"] > BASE["pre"] and r["era"]["post2022"] > BASE["post"]),
                    worst_chunk_dd=r["worst_chunk_dd"])
json.dump(out, open("harness/data/exp237b_tp_extension.json", "w"), indent=1)
print("staged")
