import json, sys
sys.path.insert(0, 'harness')
from exp189_batch import run_10y
BASE = dict(net=18112.26, pre=7878, post=10234)
out = {}
screens = [
    ("e238_trA", dict(fx={"tp_pct": 10.0, "trail_arm_pct": 9.0, "trail_give_pct": 0.5})),
    ("e238_trB", dict(fx={"tp_pct": 10.0, "trail_arm_pct": 9.0, "trail_give_pct": 1.0})),
    ("e238_trC", dict(fx={"tp_pct": 10.0, "trail_arm_pct": 9.5, "trail_give_pct": 0.5})),
    ("e238_trD", dict(fx={"tp_pct": 10.0, "time_stop_min_gain_pct": 3.75, "trail_arm_pct": 9.0, "trail_give_pct": 0.5})),
]
for tag, over in screens:
    r = run_10y(tag, over)
    out[tag] = dict(trades=r["trades"], net=r["net"], delta=round(r["net"] - BASE["net"], 2),
                    era_pre=r["era"]["pre2022"], era_post=r["era"]["post2022"],
                    both_eras_better=bool(r["era"]["pre2022"] > BASE["pre"] and r["era"]["post2022"] > BASE["post"]),
                    worst_chunk_dd=r["worst_chunk_dd"])
json.dump(out, open("harness/data/exp238_trail_bridges.json", "w"), indent=1)
print("staged")
