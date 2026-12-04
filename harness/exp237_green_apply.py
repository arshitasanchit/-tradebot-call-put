"""exp237: GREEN-SEEKH COMPLETE APPLY — exp236 ke teen green-cause families
ke saare exit-levers ka fine-grid current base (+18,112.26) pe.

Families -> levers (sab pure fx OV, no surgery, defaults = EXACT):
- TP-full (817t +9,231): tp_pct 8.0 / 10.0 (9.0 baked)
- time-stop-zone-win (10,806t +18,698): gain 3.25/3.75/4.0 (3.5 baked #44),
  time_stop_bars 16/20 (18 baked)
- SL room (red-mirror lever): stop_loss_pct 24/30 (27 baked)

Pre-registered: ridge-peak already at defaults (exp232/233 sweeps) — ye
current-base fine-grid confirmation hai; koi bhi IMPROVE ho to full bake-bar.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp189_batch import run_10y  # noqa: E402

BASE = dict(trades=522, net=18112.26, pre=7878, post=10234, dd=-793.31)


def main():
    out = {}
    screens = [
        ("e237_tp08", dict(fx={"tp_pct": 8.0})),
        ("e237_tp10", dict(fx={"tp_pct": 10.0})),
        ("e237_g325", dict(fx={"time_stop_min_gain_pct": 3.25})),
        ("e237_g375", dict(fx={"time_stop_min_gain_pct": 3.75})),
        ("e237_g40", dict(fx={"time_stop_min_gain_pct": 4.0})),
        ("e237_ts16", dict(fx={"time_stop_bars": 16})),
        ("e237_ts20", dict(fx={"time_stop_bars": 20})),
        ("e237_sl24", dict(fx={"stop_loss_pct": 24.0})),
        ("e237_sl30", dict(fx={"stop_loss_pct": 30.0})),
    ]
    for tag, over in screens:
        r = run_10y(tag, over)
        print(f"[{tag}] delta {r['net'] - BASE['net']:+.2f}")
        out[tag] = dict(trades=r["trades"], net=r["net"], delta=round(r["net"] - BASE["net"], 2),
                        era_pre=r["era"]["pre2022"], era_post=r["era"]["post2022"],
                        both_eras_better=bool(r["era"]["pre2022"] > BASE["pre"] and r["era"]["post2022"] > BASE["post"]),
                        worst_chunk_dd=r["worst_chunk_dd"])
    here = os.path.dirname(os.path.abspath(__file__))
    dst = os.path.join(here, "data", "exp237_green_apply.json")
    json.dump(dict(round="exp237 green-seekh complete apply: exp236 families ke saare exit-levers fine-grid on current base",
                   base_ref=BASE, screens=out,
                   verdict="in screens"),
              open(dst, "w"), indent=1)
    print("staged", dst)


if __name__ == "__main__":
    main()
