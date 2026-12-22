"""BOOTSTRAP — fresh chat / reset ke baad ek command me apne-aap ready.

Usage (repo root se):
    python harness/bootstrap.py

Ye script khud:
  1. Dependencies check/install karta hai (pytest, pyyaml, requests)
  2. Data check karta hai: /tmp me hai -> OK; harness/data/ copies hain ->
     restore karta hai; dono nahi -> RESTORE.md ke exact steps batata hai
  3. Data available ho to OFFICIAL baseline chala ke STATE.json se compare
     karta hai (same baseline ya naya baseline — dono ka clear message)
  4. pytest chala ke test-count report karta hai
  5. STATE.json se resume point print karta hai: last exp, next action,
     pending user items, read-order

ROUND-CLOSE RULE (CHECKPOINT.md me codified): har round ke end me
STATE.json + relevant docs update + push — taaki koi bhi fresh chat
bina puche sab kuch resume kar le.
"""
import argparse
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HARNESS = os.path.join(REPO, "harness")
STATE_PATH = os.path.join(HARNESS, "STATE.json")
SETTINGS_STATE_PATH = os.path.join(REPO, "STATE.json")
if not os.path.exists(SETTINGS_STATE_PATH):
    SETTINGS_STATE_PATH = STATE_PATH
TMP_CSV = "/tmp/spy_60d_5m.csv"
TMP_JSON = "/tmp/breadth_5m.json"


def sh(cmd, timeout=None):
    return subprocess.run(cmd, shell=True, cwd=REPO, capture_output=True,
                          text=True, timeout=timeout)


def step(title):
    print(f"\n=== {title} ===")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--settings-only", action="store_true")
    args = parser.parse_args()

    settings_state = {}
    if os.path.exists(SETTINGS_STATE_PATH):
        with open(SETTINGS_STATE_PATH) as f:
            settings_state = json.load(f)
    if args.settings_only:
        print("=" * 64)
        print("SETTINGS-ONLY RESUME")
        print("=" * 64)
        if not settings_state:
            print("STATE.json missing! CHECKPOINT.md padho.")
            return
        print(f"last round : {settings_state.get('last_exp', '?')} — "
              f"{settings_state.get('last_round_name', '?')} "
              f"(commit {settings_state.get('last_round_commit', '?')})")
        print(f"next       : {settings_state.get('next_exp', '?')} — "
              f"{settings_state.get('next_action', '?')}")
        pending = settings_state.get("pending_user", [])
        if pending:
            print("pending (user):")
            for item in pending:
                print(f"  - {item}")
        read_order = settings_state.get("read_order", [])
        if not read_order:
            read_order = settings_state.get("resume_settings", {}).get("read_order", [])
        print("\nREAD ORDER (A-to-Z, isi order me):")
        for i, path in enumerate(read_order, 1):
            print(f"  {i}. {path}")
        return

    print("=" * 64)
    print("TRADEBOT BOOTSTRAP — fresh chat self-setup")
    print("=" * 64)

    # 1) deps
    step("1/5 Dependencies")
    missing = []
    for mod, pipname in (("yaml", "PyYAML"), ("pytest", "pytest"),
                         ("requests", "requests")):
        try:
            __import__(mod)
        except ImportError:
            missing.append(pipname)
    if missing:
        print("install:", ", ".join(missing))
        sh(f"{sys.executable} -m pip install -q " + " ".join(missing), timeout=300)
    r = sh(f"{sys.executable} -c \"import yaml, pytest, requests; print('ok')\"")
    print("deps:", "OK" if r.returncode == 0 else "FAIL — manually: pip install -r requirements.txt")

    # 2) data
    step("2/5 Harness data")
    have_data = os.path.exists(TMP_CSV) and os.path.exists(TMP_JSON)
    repo_data = os.path.exists(os.path.join(HARNESS, "data", "spy_60d_5m.csv"))
    if have_data:
        print("data: OK (/tmp me hai)")
    elif repo_data:
        print("data: repo copies mili — restore kar raha hoon...")
        r = sh(f"{sys.executable} harness/setup_data.py --from-repo")
        print(r.stdout.strip() or r.stderr.strip())
        have_data = os.path.exists(TMP_CSV) and os.path.exists(TMP_JSON)
    else:
        print("data: MISSING — RESTORE.md section-A ke steps:")
        print("  1) Alpaca free keys lo (alpaca.markets, paper account)")
        print("  2) ALPACA_KEY_ID=... ALPACA_SECRET_KEY=... "
              "python harness/setup_data.py --fetch")
        print("  3) harness/data/ ki files COMMIT+PUSH karo (DATA DUTY)")
        print("  (fallback: fresh fetch = NAYA baseline — note karna)")

    # 3) baseline
    state = {}
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH) as f:
            state = json.load(f)
    if have_data:
        step("3/5 Official baseline (engine, ~35s)")
        r = sh(f"{sys.executable} harness/official_stack.py", timeout=180)
        out = (r.stdout or r.stderr).strip()
        print(out)
        exp = state.get("official_baseline", {}).get("expected_output_line", "")
        if r.returncode == 0 and exp and exp.split(": ", 1)[-1] in out:
            print("baseline: STATE.json se MATCH — poora stack verified")
        else:
            print("baseline: STATE.json se ALAG — NAYA DATA hai. Ye naya")
            print("official baseline hai: STATE.json + CHECKPOINT.md UPDATE "
                  "KARO, purane numbers se compare band.")
    else:
        step("3/5 Official baseline")
        print("SKIP — data missing (upar dekho)")

    # 4) tests
    step("4/5 Tests")
    r = sh(f"{sys.executable} -m pytest tests/ -q", timeout=300)
    tail = (r.stdout.strip().splitlines() or ["?"])[-1]
    print("pytest:", tail)
    want = state.get("official_baseline", {}).get("tests_pass")
    if want and f"{want} passed" not in tail:
        print(f"WARNING: STATE.json me {want} tests the — agar naye tests "
              "add hue hain to STATE.json update karo, warna FAIL investigate")

    # 5) resume point
    step("5/5 Resume point (harness/STATE.json se)")
    if state:
        print(f"last round : exp{state.get('last_exp')} — "
              f"{state.get('last_round_name', '?')} (commit {state.get('last_round_commit', '?')})")
        print(f"next       : exp{state.get('next_exp')} — {state.get('next_action', '?')}")
        bl = state.get("official_baseline", {})
        print(f"baseline   : +{bl.get('net')} net / {bl.get('win_pct')}% WR / "
              f"{bl.get('max_dd')} dd / {bl.get('trades')} trades / "
              f"{bl.get('bakes_total')} bakes ({bl.get('bakes_active')} active) / "
              f"{bl.get('tests_pass')} tests")
        pu = state.get("pending_user", [])
        if pu:
            print("pending (user):")
            for p in pu:
                print(f"  - {p}")
        print("\nREAD ORDER (A-to-Z, isi order me):")
        for i, p in enumerate(state.get("read_order", []), 1):
            print(f"  {i}. {p}")
    else:
        print("STATE.json missing! CHECKPOINT.md padho, phir STATE.json "
              "recreate karo (git history me example hai).")

    print("\n" + "=" * 64)
    print("BOOTSTRAP DONE — resume karne ko ready.")
    print("=" * 64)


if __name__ == "__main__":
    main()
