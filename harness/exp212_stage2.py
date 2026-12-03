"""exp212 stage 2: baseline 10y (gate off) + 4y chunk-audit (base vs bookscore_block).

Bar-6: net rises AND dd same/better. Bar-9: 4y audit 6/10+ chunks positive.
"""
import glob
import importlib.util
import json
import os
import statistics

spec = importlib.util.spec_from_file_location("e189", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "harness", "exp189_batch.py"))
e = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)

e.run_10y("bsbase", {})

rs = [json.load(open(p)) for p in sorted(glob.glob("/tmp/exp189/bsbase_*.json"))]
rs = [r for r in rs if r]
base = {"chunks": len(rs), "net_sum": round(sum(r["net"] for r in rs), 2),
        "trades": sum(r["trades"] for r in rs),
        "pos_chunks": sum(1 for r in rs if r["net"] > 0),
        "dd_worst": min(r["dd"] for r in rs), "dd_sum": round(sum(r["dd"] for r in rs), 2)}
print("BASELINE 10y:", json.dumps(base))

bs = [json.load(open(p)) for p in sorted(glob.glob("/tmp/exp189/bs_block_*.json"))]
bs = [r for r in rs if r] if False else [r for r in [json.load(open(p)) for p in sorted(glob.glob("/tmp/exp189/bs_block_*.json"))] if r]
gate = {"chunks": len(bs), "net_sum": round(sum(r["net"] for r in bs), 2),
        "trades": sum(r["trades"] for r in bs),
        "pos_chunks": sum(1 for r in bs if r["net"] > 0),
        "dd_worst": min(r["dd"] for r in bs), "dd_sum": round(sum(r["dd"] for r in bs), 2)}
print("GATE 10y:", json.dumps(gate))

per_chunk = [(b["net"], g["net"]) for b, g in zip(sorted(rs, key=lambda x: x["start"]), sorted(bs, key=lambda x: x["start"]))]
delta_pos = sum(1 for b, g in per_chunk if g > b)
delta_neg = sum(1 for b, g in per_chunk if g < b)
print(f"chunk-delta: gate better in {delta_pos}/120, worse in {delta_neg}/120")

e.JOBS = sorted(glob.glob("/tmp/e197c4y_*.csv"))
e.OUT = "/tmp/exp212c4y"
os.makedirs(e.OUT, exist_ok=True)
e.run_10y("c4y_base", {}, par=5)
e.run_10y("c4y_bsblock", {"bookscore_block": True}, par=5)

def c4y(tag):
    rr = [json.load(open(p)) for p in sorted(glob.glob(f"{e.OUT}/{tag}_*.json"))]
    rr = [r for r in rr if r]
    return {"chunks": len(rr), "net_sum": round(sum(r["net"] for r in rr), 2),
            "pos_chunks": sum(1 for r in rr if r["net"] > 0),
            "dd_worst": min(r["dd"] for r in rr) if rr else None,
            "trades": sum(r["trades"] for r in rr)}

print("C4Y BASE:", json.dumps(c4y("c4y_base")))
print("C4Y BS-BLOCK:", json.dumps(c4y("c4y_bsblock")))
