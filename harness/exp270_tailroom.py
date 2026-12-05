"""exp270 DEEP-TAIL ROOM COMBO — TP x time-stop joint sweep (seekh-apply round).

Seekh sources:
- exp264 DEEP-TAIL TARGETS: MSS tail-harvest, tight TP kaats tail (2.7x deep edge) -> "runner ko room do".
- exp268 LAKH-SHOOTOUT: engine +165.7% from tail-winners (58/120 chunks negative) -> tail physics primary.
- exp-fx screens (old): tp18 fail "bada target time-stop me mar jaata" + tstop36 fail (TP9 ke saath, target hi nahi tha)
  -> COMBO (TP bada + time bada SAATH) kabhi test nahi hua = exp270 gap.
- Premium-scale pre-check (exp267 seekh): exit-side param change, koi naya module nahi; premium sim native
  (extended hold = zyada theta/exposure, PaperBroker premium path me captured).
- Up-drift/put-gate/boost/cut families: sab measured-closed (exp219/221/222/233/238 + 22x sizing-physics) -> skip.

Grid (fx OV keys, default UNCHANGED — EXACT-safe):
  tp9_ts18 = base control | tp15_ts18 | tp12_ts36 | tp15_ts36 (official survivor +6,043) | tp18_ts36 (official fail)
  tp12_ts54/tp15_ts54 == ts36 (trades 36 bars se aage nahi) -> skip.

Bar: bake needs net-rises AND dd-not-worse, dono eras better, official not-worse (rule-4 veto).
"""
import sys, json, time
sys.path.insert(0, "harness")
import exp189_batch as e

OUT = "/tmp/exp189"

CELLS = [
    ("tp15ts18", {"fx": {"tp_pct": 15.0}}),
    ("tp12ts36", {"fx": {"tp_pct": 12.0, "time_stop_bars": 36}}),
    ("tp15ts36", {"fx": {"tp_pct": 15.0, "time_stop_bars": 36}}),
]

if __name__ == "__main__":
    t0 = time.time()
    print("=== exp270 DEEP-TAIL ROOM COMBO 10y grid ===", flush=True)
    res = {}
    for tag, ov in CELLS:
        r = e.run_10y(tag, ov)
        res[tag] = r
        json.dump(res, open(f"{OUT}/exp270_10y_progress.json", "w"), indent=1)
    print(f"EXP270 GRID DONE in {time.time()-t0:.0f}s", flush=True)
