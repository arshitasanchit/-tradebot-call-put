"""exp222 WATCHLIST-BATCH 10y re-verify (batch-rule: sab items EK round me).

log_meta 8 watchlist entry-tags -> 10y chunked run with trade logs ->
per-tag n/net/win/era-split (pre2022/post2022). Verdict per batch rule:
engine-harvest (tag profitable = no bridge) vs separator candidate
(tag negative-dense = block/size candidate -> bake-bar).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp189_batch import run_10y

OUTJ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "harness/data/exp222_watchlist_batch.json")
TAGS = ["zsup", "div", "opbelow", "pma_dn_anti", "pma_up_anti", "orb", "doji", "nocsd"]

r = run_10y("e222_wl", {"log_meta": True, "log_trades": True})

# per-tag audit across chunk trade logs
import glob
agg = {t: {"pre": [], "post": []} for t in TAGS}
all_tr = {"pre": [], "post": []}
for f in glob.glob("/tmp/exp189/e222_wl_[0-9][0-9][0-9].json"):
    c = json.load(open(f))
    era = "pre" if c.get("start", "2022-01-01") < "2022-01-01" else "post"
    for tr in c.get("trade_log", []):
        era_key = "pre" if tr["ts"] < "2022-01-01" else "post"
        all_tr[era_key].append(tr["pnl"])
        for t in TAGS:
            if tr.get(t):
                agg[t][era_key].append(tr["pnl"])


def pack(a):
    if not a:
        return dict(n=0, net=0.0, win=None)
    return dict(n=len(a), net=round(sum(a), 2),
                win=round(100.0 * sum(1 for x in a if x > 0) / len(a), 1))


out = dict(step="exp222 watchlist-batch 10y re-verify (batch-rule, one round)",
           run=r, tags={t: dict(pre=pack(agg[t]["pre"]), post=pack(agg[t]["post"]),
                                total=pack(agg[t]["pre"] + agg[t]["post"])) for t in TAGS},
           all_trades=dict(pre=pack(all_tr["pre"]), post=pack(all_tr["post"]),
                           total=pack(all_tr["pre"] + all_tr["post"])))
json.dump(out, open(OUTJ, "w"), indent=1)
print("saved:", OUTJ, flush=True)
for t in TAGS:
    tt = out["tags"][t]
    print(f"{t}: total {tt['total']} | pre {tt['pre']} | post {tt['post']}", flush=True)
print("ALL:", out["all_trades"], flush=True)
