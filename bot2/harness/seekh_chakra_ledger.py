"""SEEKH-CHAKRA LOOP — Phase 1: FULL SEEKH LEDGER (user order: exp1->277 har seekh
apply, fail -> cause-ka-cause -> learn -> apply, cross loop till dead-end).

CHECKPOINT.md ke saare exp-sections parse karke har seekh ka status ledger:
  BAKED           - seekh engine mechanism ban ke bake hui
  APPLIED-REJECT  - apply hui, engine test me fail/reject (documented)
  FILTER-RULE     - gate/screen rule bani (2-line filter, translation anchor, sigma-gate)
  PROCEDURAL      - process rule (backup/import/forensics) - engine me nahi lagti
  VALIDATION      - sirf confirm/validation (koi naya lever nahi)
  OPEN            - apply nahi hui (yehi Phase-3 candidates hain)
Output: /tmp/seekh_chakra_ledger.json + console summary.
"""
import json, re, os, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CP = os.path.join(REPO, "CHECKPOINT.md")
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/seekh_chakra_ledger.json"

text = open(CP, encoding="utf-8").read()
sections = re.split(r"\n## ", text)
ledger = []
for sec in sections[1:]:
    m = re.match(r"(exp\d+[a-z]?)[^\n]*", sec)
    if not m:
        continue
    exp = m.group(1)
    head = sec.split("\n")[0]
    body = sec
    verdict = "OTHER"
    if re.search(r"BAKE #\d+", head) or re.search(r"BAKE #\d+", body[:600]):
        verdict = "BAKED"
    elif re.search(r"NO BAKE|REJECTED|REJECT\b", head):
        verdict = "APPLIED-REJECT"
    elif re.search(r"CLOSED", head):
        verdict = "CLOSED"
    seekhs = []
    for line in body.split("\n"):
        if "SEEKH" in line or "seekh" in line.lower() and "🎯" in line or "Nayi seekh" in line:
            clean = line.strip().lstrip("- ").strip()
            if clean and len(clean) > 15:
                seekhs.append(clean[:300])
    ledger.append(dict(exp=exp, head=head[:200], verdict=verdict, n_seekhs=len(seekhs), seekhs=seekhs))

baked = [l for l in ledger if l["verdict"] == "BAKED"]
rej = [l for l in ledger if l["verdict"] == "APPLIED-REJECT"]
closed = [l for l in ledger if l["verdict"] == "CLOSED"]
print(f"sections: {len(ledger)} | BAKED {len(baked)} | APPLIED-REJECT {len(rej)} | CLOSED {len(closed)} | other {len(ledger)-len(baked)-len(rej)-len(closed)}")
print("\nBAKED rounds:")
for l in baked:
    print(f"   {l['exp']:8s} {l['head'][:110]}")
json.dump(ledger, open(OUT, "w"), indent=1, ensure_ascii=False)
print("\nstaged", OUT)
