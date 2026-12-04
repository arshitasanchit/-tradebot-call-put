"""exp222 KLG-GATE: independent-source (kylegraupe 2020-22) GEX series pe
sign-gate robustness run. dudesurfin screens (e222_gex_block_*) pe NO BRIDGE
nikaala tha; agar ye bhi same direction dikhaye -> conclusion vendor-robust.
Coverage 2020-2022 only, baaki days SKIP (None-pattern)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["HARNESS_GEX_CSV"] = "/tmp/kylegex/daily_gex.csv"
from exp189_batch import run_10y

OUTJ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "harness/data/exp222_klg_gate.json")

res = {}
for name, blk in (("klg_block_short", "short"), ("klg_block_long", "long")):
    res[name] = run_10y(f"e222_{name}", {"gex_block": blk})
json.dump(dict(step="exp222 kylegraupe independent-series GEX sign-gate robustness",
               ref="base 717t +9093.68 pre+3609 post+5484; dudesurfin short 6170.01 / long 8025.28 NO BRIDGE",
               validation=json.load(open("/tmp/kylegex/validation.json")),
               runs=res), open(OUTJ, "w"), indent=1)
print("saved:", OUTJ, flush=True)
