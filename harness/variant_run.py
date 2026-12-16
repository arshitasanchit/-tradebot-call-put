"""VARIANT RUNNER — audit4y.py ke liye ek official-stack run with overrides.

Usage (env ke through):
    RISKX_JSON='{"doji_mult":1.0}' FX_JSON='{"csd_lookback":0}' \
    VLABEL=no_doji python harness/variant_run.py

Data env se (HARNESS_SPY_CSV / HARNESS_BREADTH_JSON) — audit4y chunk csv
deti hai. Output line: <VLABEL>: N trades net +X win% Y dd Z boosted B
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json  # noqa: E402
from official_stack import run_official  # noqa: E402

risk_over = json.loads(os.environ.get("RISKX_JSON", "{}"))
fx_over = json.loads(os.environ.get("FX_JSON", "{}"))
pos_over = json.loads(os.environ.get("POS_JSON", "{}"))
run_official(os.environ.get("VLABEL", "variant"), risk_over, fx_over, pos_over or None)
