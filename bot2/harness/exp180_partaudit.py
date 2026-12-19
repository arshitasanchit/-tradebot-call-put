"""exp180 — FULL-PARTITION AUDIT (user rule: ek saath, no pause).

Saare experiments 4 parts me: P1 exp1-45, P2 exp46-90, P3 exp91-135, P4 exp136-179.
Har part ka:
  Part A (LEARNING, rule #11): seekh/learning lines -> status (baked/block/closed/OPEN)
  Part B (FAIL-ROOT-CAUSE, rule #10): fail lines -> 7 core families -> OPEN flag
Open items hi actionable candidates hain. Ek run, staged output.
"""
import re, json
from collections import defaultdict

CHAT = "/mnt/vibefs/uploads/8ee97015-3073-4c57-b73b-61d593e4c00c/tTWiB2zj-1.txt"
CKPT = "/workspace/github__arshitasanchit__-tradebot-call-put/CHECKPOINT.md"

PARTS = {"P1_exp1-45": (1, 45), "P2_exp46-90": (46, 90),
         "P3_exp91-135": (91, 135), "P4_exp136-179": (136, 179)}

def part_of(expn):
    for name, (lo, hi) in PARTS.items():
        if lo <= expn <= hi:
            return name
    return None

SEEK_KW = re.compile(r"seekh|learning|lesson|inverted|ulta socho|insight|takeaway|nature of|pattern mila|naya mila", re.I)
FAIL_KW = re.compile(r"\u274c|REJECT|FAIL|reject hua|nothing baked|no bake|NOTHING BAKED", re.I)
# status markers
BAKED_KW = re.compile(r"bake #\d+|BAKED|baked as|bake hua|mult: |mult=\d", re.I)
BLOCK_KW = re.compile(r"block|reject|REJECT|gate|disabled", re.I)
CLOSED_KW = re.compile(r"closed|CLOSED|band|dead-end|kabhi kaam nahi|no-op|N/A|untestable|data nahi|DATA NAHI|observe-list|n=\d too small|small-n", re.I)

FAMS = [
    ("dd-explosion-thin-edge", r"dd blow|dd explode|explode|net badha par dd|wr par net collapse|spectacular wr|leverage|monster"),
    ("inverted-lesson", r"invert|ulta|contrarian"),
    ("knife-edge-overfit", r"curve-fit|overfit|knife|fragile|noise|small-n|chhota n|n=\d+ (too )?small"),
    ("data-NA", r"data na|data nahi|untestable|n/a|no-op|n=0|fake|math\.random"),
    ("wrong-direction", r"wrong direction|direction-galat|galat direction|cooldown|streak"),
    ("already-optimal", r"already|proven-optimal|captured|composite-optimal|pehle se|identical"),
    ("no-edge", r"kuch nahi badha|kuch nahi badhaya|no edge|weak|negligible|no separation|no free data"),
]
FAM_RX = [(n, re.compile(p, re.I)) for n, p in FAMS]

def bucket(text):
    for n, rx in FAM_RX:
        if rx.search(text):
            return n
    return None

def exp_nums(text):
    return [int(x) for x in re.findall(r"exp(\d+)", text)]

report = {}
open_learning = defaultdict(list)
open_fails = defaultdict(list)
fam_counts = defaultdict(lambda: defaultdict(int))
seek_status = defaultdict(lambda: defaultdict(int))

# --- source 1: old chat (exp1-127 era rich record) ---
chat_lines = open(CHAT, errors="ignore").read().splitlines()
# exp frontier walking: chat is chronological; keep last-seen max exp for unlabeled lines
last_exp = 1
for i, ln in enumerate(chat_lines):
    s = ln.strip()
    if len(s) < 15 or len(s) > 400:
        continue
    nums = exp_nums(s)
    if nums:
        last_exp = max(last_exp, min(max(nums), 179))
    p = part_of(last_exp) or "P1_exp1-45"
    if SEEK_KW.search(s):
        if BAKED_KW.search(s):
            st = "baked"
        elif CLOSED_KW.search(s):
            st = "closed/NA"
        elif BLOCK_KW.search(s):
            st = "applied-block"
        else:
            st = "OPEN?"
            if len(open_learning[p]) < 25:
                open_learning[p].append(f"chatL{i+1}: {s[:200]}")
        seek_status[p][st] += 1
    if FAIL_KW.search(s) and len(s) < 350:
        b = bucket(s)
        fam_counts[p][b or "UNMAPPED?"] += 1
        if b is None and len(open_fails[p]) < 20:
            open_fails[p].append(f"chatL{i+1}: {s[:200]}")

# --- source 2: CHECKPOINT (chronological, book-era exp128+) ---
ck_lines = open(CKPT, errors="ignore").read().splitlines()
last_exp = 127
for i, ln in enumerate(ck_lines):
    s = ln.strip()
    if len(s) < 15 or len(s) > 400:
        continue
    nums = exp_nums(s)
    if nums:
        last_exp = max(last_exp, min(max(nums), 179))
    p = part_of(last_exp)
    if not p:
        continue
    if SEEK_KW.search(s) and not FAIL_KW.search(s):
        if BAKED_KW.search(s):
            st = "baked"
        elif CLOSED_KW.search(s):
            st = "closed/NA"
        elif BLOCK_KW.search(s):
            st = "applied-block"
        else:
            st = "OPEN?"
            if len(open_learning[p]) < 25:
                open_learning[p].append(f"ckptL{i+1}: {s[:200]}")
        seek_status[p][st] += 1
    if FAIL_KW.search(s) and len(s) < 350:
        b = bucket(s)
        fam_counts[p][b or "UNMAPPED?"] += 1
        if b is None and len(open_fails[p]) < 20:
            open_fails[p].append(f"ckptL{i+1}: {s[:200]}")

for p in PARTS:
    print("=" * 84)
    print(f"### {p} — PART A (learnings, rule #11)")
    for st, n in sorted(seek_status[p].items(), key=lambda x: -x[1]):
        print(f"  {n:4d}  {st}")
    for s in open_learning[p][:12]:
        print("   OPEN?", s)
    print(f"### {p} — PART B (fail root-causes, rule #10)")
    for b, n in sorted(fam_counts[p].items(), key=lambda x: -x[1]):
        print(f"  {n:4d}  {b}")
    for s in open_fails[p][:8]:
        print("   OPEN?", s)

json.dump({p: {"seek_status": dict(seek_status[p]), "fam_counts": dict(fam_counts[p]),
               "open_learning": open_learning[p], "open_fails": open_fails[p]} for p in PARTS},
          open("/tmp/exp180_partaudit.json", "w"), indent=1)
print("=" * 84)
print("STAGED /tmp/exp180_partaudit.json")
print("EXP180 PARTITION AUDIT SCAN DONE", flush=True)
