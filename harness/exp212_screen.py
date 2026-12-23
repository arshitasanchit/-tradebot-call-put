"""exp212 — OFFICIAL WORKER SCREEN of exp211 bookscore bridge (bake-bar steps 1-4).

Order: EXACT verify (gate off, must equal 25t +5902.50/72.0/-17.19) -> official block screen
-> official boost screen -> 10y block -> 10y boost. Resume-safe via run_10y.
"""
import glob
import importlib.util
import json
import os
import statistics

spec = importlib.util.spec_from_file_location("e189", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "harness", "exp189_batch.py"))
e = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)

results = {}

ex = e.run_local("EXACT-VERIFY", {})
results["exact"] = ex
assert ex and ex["trades"] == 25 and abs(ex["net"] - 5902.50) < 0.01, f"EXACT DRIFT: {ex}"

results["bs_block_official"] = e.run_local("BS-BLOCK", {"bookscore_block": True})
results["bs_ge2_mult15_official"] = e.run_local("BS-GE2-MULT1.5", {"bookscore_mult": 1.5})

e.run_10y("bs_block", {"bookscore_block": True})
e.run_10y("bs_ge2_mult15", {"bookscore_mult": 1.5})

def agg(tag):
    rs = [json.load(open(p)) for p in sorted(glob.glob(f"/tmp/exp189/{tag}_*.json"))]
    rs = [r for r in rs if r]
    if not rs:
        return None
    nets = [r["net"] for r in rs]
    return {"chunks": len(rs), "net_sum": round(sum(nets), 2),
            "trades": sum(r["trades"] for r in rs),
            "pos_chunks": sum(1 for x in nets if x > 0),
            "mean_chunk": round(statistics.mean(nets), 2)}

for tag in ("bs_block", "bs_ge2_mult15"):
    results[f"10y_{tag}"] = agg(tag)

print(json.dumps(results, indent=1))
json.dump(results, open("/tmp/exp212_screen.json", "w"), indent=1)
