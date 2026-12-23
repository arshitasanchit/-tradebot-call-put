"""exp215 — VIX-BLOCK WORKER SCREEN (exp214 bridge ka seekh-apply).

nature214: prev-day VIXCLS spike (+3pt jump) din pe entries dono-era -17.7bps
(old -17.8 / new -17.6, n=1662, pos 34%) — exp211-family se 12x bada bridge.

Bar sequence (CHECKPOINT):
  bar-1 EXACT verify  : baseline official line EXACT match (22t +5731.07/77.3/-17.19)
  bar-2 official      : vix_block=True official vs baseline
  bar-3 10y           : 120 chunks resume-safe (tag vixblock) vs bsbase ref +9093.68
  bar-4 era-split     : pre2022/post2022 dono better (ya same)
  bar-5 chunk-delta   : better/worse/same census
  bar-6 dd bar        : net rises AND dd same/better
Stage arg: exact | official | 10y | combine | 4y
"""
import glob
import importlib.util
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("e189", os.path.join(REPO, "harness", "exp189_batch.py"))
e = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)

BASELINE = "official_stack: 22 trades net +5731.07 win% 77.3 dd -17.19 boosted 5"
stage = sys.argv[1] if len(sys.argv) > 1 else "exact"

if stage == "exact":
    sys.path.insert(0, REPO)
    from harness.official_stack import run_official
    print("--- EXACT baseline (expect: " + BASELINE + ") ---", flush=True)
    run_official()
    print("--- vix_block=True official ---", flush=True)
    run_official("vixblock_official", fx_over={"vix_block": True})
elif stage == "10y":
    e.run_10y("vixblock", {"vix_block": True})
elif stage == "combine":
    rs = [json.load(open(p)) for p in sorted(glob.glob("/tmp/exp189/bsbase_*.json"))]
    rs = [r for r in rs if r]
    vx = [json.load(open(p)) for p in sorted(glob.glob("/tmp/exp189/vixblock_*.json"))]
    vx = [r for r in vx if r]

    def summ(rows, name):
        d = {"name": name, "chunks": len(rows), "net": round(sum(r["net"] for r in rows), 2),
             "trades": sum(r["trades"] for r in rows),
             "pos_chunks": sum(1 for r in rows if r["net"] > 0),
             "dd_worst": min(r["dd"] for r in rows),
             "pre2022": round(sum(r["net"] for r in rows if r["start"] < "2022-01-01"), 2),
             "post2022": round(sum(r["net"] for r in rows if r["start"] >= "2022-01-01"), 2)}
        print(f"{name}:", json.dumps(d))
        return d

    b = summ(rs, "BASE(bsbase)")
    g = summ(vx, "VIXBLOCK")
    per = [(x["net"], y["net"]) for x, y in zip(sorted(rs, key=lambda r: r["start"]),
                                                sorted(vx, key=lambda r: r["start"]))]
    bet = sum(1 for x, y in per if y > x)
    wor = sum(1 for x, y in per if y < x)
    print(f"chunk-delta: vixblock better {bet}, worse {wor}, same {len(per)-bet-wor}")
    blocked = sum(r.get("entries_on_vix", 0) for r in vx)
    print("entries_blocked_on_vix_spikes:", blocked)
elif stage == "4y":
    e.JOBS = sorted(glob.glob("/tmp/e197c4y_*.csv"))
    e.OUT = "/tmp/exp215c4y"
    os.makedirs(e.OUT, exist_ok=True)
    e.run_10y("c4y_base", {}, par=5)
    e.run_10y("c4y_vixblock", {"vix_block": True}, par=5)

    def c4y(tag):
        rr = [json.load(open(p)) for p in sorted(glob.glob(f"{e.OUT}/{tag}_*.json"))]
        rr = [r for r in rr if r]
        return {"chunks": len(rr), "net": round(sum(r["net"] for r in rr), 2),
                "pos_chunks": sum(1 for r in rr if r["net"] > 0),
                "dd_worst": min(r["dd"] for r in rr) if rr else None,
                "trades": sum(r["trades"] for r in rr)}
    print("C4Y BASE:", json.dumps(c4y("c4y_base")))
    print("C4Y VIXBLOCK:", json.dumps(c4y("c4y_vixblock")))
