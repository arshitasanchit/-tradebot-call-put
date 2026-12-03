"""exp221: SEEKH-APPLY BAKE-AUDIT — designed-edge zones vs final stack.
Seekh (exp219/220 round): nature-edge jo probe-pass hota hai wo engine ke
designed-edge me already hota hai. Audit: kya 2 proven designed-edge zones
(VIX-spike-day PUT +6218, w6b brkdn-bounce PUT) final-stack trades me
survive karte hain — ya koi active bake unhe block kar raha hai?
Zone empty + nature-edge positive -> candidate (kaunsa gate block karta hai).
Zone populated + profitable -> audit PASS, no candidate.
"""
import json, os, statistics

CSV = "/tmp/spy_10y_full_5m.csv"
VIX = os.path.join(os.path.dirname(__file__), "data", "fred_vixcls.csv")
OUT = os.path.join(os.path.dirname(__file__), "data", "exp221_audit.json")

# 1) w6b brkdn day-map: any 5m bar high <= prior-20d-close-low * 1.0025
day_close = {}
bars_by_day = {}
with open(CSV) as f:
    f.readline()
    for line in f:
        p = line.strip().split(",")
        if len(p) >= 5:
            d = p[0][:10]
            bars_by_day.setdefault(d, []).append((float(p[2]), float(p[4])))
            day_close[d] = float(p[4])

days = sorted(bars_by_day)
low20 = {}
for k, d in enumerate(days):
    if k >= 20:
        low20[d] = min(day_close[days[m]] for m in range(k - 20, k))

brkdn_days = set()
for k, d in enumerate(days):
    lo = low20.get(d)
    if lo is None:
        continue
    thr = lo * 1.0025
    for h, c in bars_by_day[d]:
        if h <= thr:
            brkdn_days.add(d)
            break
print("brkdn days:", len(brkdn_days), "of", len(days))

# 2) VIX spike days: prev-day VIXCLS jump >= +3pt
vix = {}
for line in open(VIX):
    p = line.strip().split(",")
    if len(p) >= 2 and p[1] not in (".", ""):
        try:
            vix[p[0]] = float(p[1])
        except ValueError:
            pass
vdays = sorted(vix)
spike_days = set()
for i in range(1, len(vdays)):
    if vix[vdays[i]] - vix[vdays[i - 1]] >= 3.0:
        spike_days.add(vdays[i])
print("vix spike days:", len(spike_days))

# 3) final-stack trades from 120 bslog chunks
trades = []
for i in range(120):
    d = json.load(open(f"/tmp/exp189/bslog_{i:03d}.json"))
    trades.extend(d.get("trade_log", []))
print("final-stack trades:", len(trades), "net:", round(sum(t["pnl"] for t in trades), 2))

def split(ts_set, name):
    sel = [t for t in trades if t["ts"] in ts_set]
    rest = [t for t in trades if t["ts"] not in ts_set]
    def st(a):
        if not a:
            return None
        return dict(n=len(a), net=round(sum(t["pnl"] for t in a), 2),
                    win=round(100 * sum(1 for t in a if t["pnl"] > 0) / len(a), 1),
                    put=sum(1 for t in a if t.get("side") == "put"))
    out = {name: st(sel), "rest": st(rest)}
    print(name, json.dumps(out[name]), "| rest:", json.dumps(out["rest"]))
    return out

res = {}
res["brkdn"] = split(brkdn_days, "on_brkdn")
res["vix_spike"] = split(spike_days, "on_spike")

# zone-day coverage: kitne zone-days pe koi trade bhi hua
for name, ts_set in (("brkdn", brkdn_days), ("vix_spike", spike_days)):
    traded = {t["ts"] for t in trades}
    print(f"{name} days with >=1 trade: {len(ts_set & traded)} / {len(ts_set)}")
    res[f"{name}_coverage"] = [len(ts_set & traded), len(ts_set)]

json.dump(res, open(OUT, "w"), indent=1)
print("saved", OUT)
