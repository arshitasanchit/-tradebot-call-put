"""exp315 group driver: census + OCR + finalize for a list of stems, budget-shared.
Usage: python3 harness/exp315_group.py <gname> <stem1> <stem2> ...
"""
import subprocess, sys, os, time, json

T0 = time.time()
TOTAL = int(os.environ.get("EXP315_BUDGET", "500"))
stems = sys.argv[2:]
gname = sys.argv[1]

results = {}
for i, stem in enumerate(stems):
    share = (TOTAL - (time.time() - T0)) / max(1, len(stems) - i)
    env = dict(os.environ, EXP315_BUDGET=str(int(max(20, share * 0.45))))
    t1 = time.time()
    try:
        r1 = subprocess.run([sys.executable, "harness/exp315_element_census.py", stem],
                            capture_output=True, text=True, timeout=560, env=env)
        c_tail = (r1.stdout or r1.stderr).strip().splitlines()[-1:] or ["?"]
    except Exception as e:
        c_tail = [f"census ERR {e}"]
    c_time = time.time() - t1

    env2 = dict(os.environ, EXP315_BUDGET=str(int(max(20, (TOTAL - (time.time() - T0)) * 0.85 / max(1, len(stems) - i)))))
    t2 = time.time()
    try:
        r2 = subprocess.run([sys.executable, "harness/exp315_element_ocr.py", stem],
                            capture_output=True, text=True, timeout=560, env=env2)
        o_tail = (r2.stdout or r2.stderr).strip().splitlines()[-1:] or ["?"]
    except Exception as e:
        o_tail = [f"ocr ERR {e}"]

    try:
        r3 = subprocess.run([sys.executable, "harness/exp315_finalize.py", stem],
                            capture_output=True, text=True, timeout=120)
        f_tail = (r3.stdout or r3.stderr).strip().splitlines()[-1:] or ["?"]
    except Exception as e:
        f_tail = [f"fin ERR {e}"]

    results[stem] = {"census": c_tail[0][:90], "ocr": o_tail[0][:90], "fin": f_tail[0][:90]}
    print(f"[{gname}] {stem}\n  C: {c_tail[0][:100]}\n  O: {o_tail[0][:100]}\n  F: {f_tail[0][:100]}", flush=True)

json.dump(results, open(f"/tmp/viz315/group_{gname}.json", "w"), indent=1)
print(f"[{gname}] GROUP DONE {results}")
