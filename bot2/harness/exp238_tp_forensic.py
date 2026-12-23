import json, sys
sys.path.insert(0, 'harness')
from exp189_batch import run_10y
run_10y("e238_base_log", {"log_trades": True})
run_10y("e238_combo_log", {"log_trades": True, "fx": {"tp_pct": 10.0, "time_stop_min_gain_pct": 3.75}})
print("done")
