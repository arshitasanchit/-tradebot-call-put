"""exp272 BS-TP BRIDGE 10y — bookscore-conditional TP (seekh-apply: cause-ka-cause round).

Chain: exp270 tp15ts18 fail -> exp271 no-separator forensics -> exp272 L3: bs (bookscore) split
(bs>=+1 -> -1,661.8 / bs<=0 -> +1,061.7, dono pre-era monsters bs>=1 me) -> conditional-TP bridge.

Cells:
  bs0  = th 0.0  (primary: bs<=0 -> TP15)
  bsm1 = th -1.0 (conservative: sirf bs<=-1)
  bsp1 = th +1.0 (aggressive: bs<=+1 -> TP15, bs>=2 -> TP9)

EXACT-safe: surgery default-off (bs_tp_bridge False = TP9 sab pe, EXACT PASS 13e122d).
"""
import sys, json, time
sys.path.insert(0, "harness")
import exp189_batch as e

OUT = "/tmp/exp189"

CELLS = [
    ("bs0",  {"bs_tp_bridge": True, "bs_tp_bridge_th": 0.0}),
    ("bsm1", {"bs_tp_bridge": True, "bs_tp_bridge_th": -1.0}),
    ("bsp1", {"bs_tp_bridge": True, "bs_tp_bridge_th": 1.0}),
]

if __name__ == "__main__":
    t0 = time.time()
    print("=== exp272 BS-TP BRIDGE 10y grid ===", flush=True)
    res = {}
    for tag, ov in CELLS:
        r = e.run_10y(tag, ov)
        res[tag] = r
        json.dump(res, open(f"{OUT}/exp272_10y_progress.json", "w"), indent=1)
    print(f"EXP272 GRID DONE in {time.time()-t0:.0f}s", flush=True)
