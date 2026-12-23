#!/usr/bin/env python3
"""exp286 HIDDEN AXES (user: 'aisa koi secret jo chupa hai jo humara system strategy me use nahi kar rha?').

PRE-REGISTERED (locked before results): sab arms EX-ANTE (open pe ya prev-close pe known), premium form 8x, theta 0.6/day intraday, 1.2 overnight. SIGMA-GATE |z|>=2.8 family, era-split dono-positive for keeper.
  A1 streak_ge2_down_at_open -> PUT open->close   A1c -> CALL open->close
  A2 streak_eq1_down_at_open -> PUT / CALL
  A3 rel_vol high (first-bar vol > 20d median first-bar) -> PUT / CALL
  A4 prev-day wide range (>2x 20d median range) -> PUT / CALL
  A5 prev-day closed bottom-25% of range -> PUT / CALL
  A6 turn-of-month (last2+first3 trading days) -> CALL overnight (close->close, theta 1.2) + intraday
  A7 sector-breadth extreme: >=7/9 sectors down yesterday -> PUT / CALL
  A8 Friday overnight (close->next close) CALL, theta 2.4 (weekend)
Control: ALL-days CALL open->close and overnight drift anatomy (spot, per year).
"""
import glob, json, math, datetime, collections

CH = sorted(glob.glob("/tmp/era163_*.csv"))
LEV, TH_I, TH_O = 8.0, 0.6, 1.2

days = {}
fbvol = collections.defaultdict(list)
for path in CH:
    cur = None; cnt = 0
    for line in open(path).read().splitlines()[1:]:
        p = line.split(",")
        if len(p) < 6: continue
        try: o, h, l, c, v = float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])
        except ValueError: continue
        d = p[0][:10]
        r = days.setdefault(d, {"o": o, "h": h, "l": l, "c": c})
        r["h"] = max(r["h"], h); r["l"] = min(r["l"], l); r["c"] = c
        if d != cur: cur = d; cnt = 0
        cnt += 1
        if cnt == 1: fbvol_day = v
        if cnt == 1: days[d]["fbv"] = v

# breadth: daily sector returns
bj = sorted(glob.glob("/tmp/era163_bj_*.json"))
sect = collections.defaultdict(dict)
for path in bj:
    j = json.load(open(path))
    for tick, series in j.items():
        for ts, px in series.items():
            d = ts[:10]
            if px: sect[tick][d] = px
def sret(tick, d):
    s = sect.get(tick, {})
    if d not in s: return None
    prev = [x for x in sorted(s) if x < d]
    if not prev: return None
    p = s[prev[-1]]
    return (s[d] / p - 1) * 100 if p else None

dl = sorted(days)
feat = {}
pc = None; streak = 0
rngs = collections.defaultdict(list)
for d in dl:
    r = days[d]
    rng = (r["h"] - r["l"]) / r["c"] * 100
    if pc is not None:
        rngs[d] = [rngs.get(dl[i], [None]) and None for i in range(0)] # placeholder
    feat[d] = {"rng": rng}
for i, d in enumerate(dl):
    feat[d]["rng20"] = (sorted(feat[x]["rng"] for x in dl[max(0, i - 20):i]) [len(dl[max(0, i - 20):i]) // 2]
                        if i >= 10 else None)
pc = None
for d in dl:
    r = days[d]
    if pc is None:
        ret = gap = None
    else:
        ret = (r["c"] / pc - 1) * 100
        gap = (r["o"] / pc - 1) * 100
    intra = (r["c"] / r["o"] - 1) * 100
    pos_in_rng = (r["c"] - r["l"]) / (r["h"] - r["l"]) if r["h"] > r["l"] else 0.5
    if ret is not None and ret < 0: streak += 1
    elif ret is not None: streak = 1
    feat[d].update({"ret": ret, "gap": gap, "intra": intra, "pos": pos_in_rng, "streak": streak})
    pc = r["c"]

# rel volume
vols = {}
for i, d in enumerate(dl):
    if i < 20: continue
    med = sorted(days[x].get("fbv", 0) for x in dl[i - 20:i])[10]
    vols[d] = days[d].get("fbv", 0) / med if med else None
    feat[d]["rvol"] = vols[d]

# breadth per day: count of 9 sectors down
TICKS = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLB", "XLU"]
for d in dl:
    negs = sum(1 for t in TICKS if (sret(t, d) is not None and sret(t, d) < 0))
    have = sum(1 for t in TICKS if sret(t, d) is not None)
    feat[d]["bd_neg"] = negs if have >= 7 else None

# turn-of-month flags
for i, d in enumerate(dl):
    m = d[:7]
    same = [x for x in dl if x[:7] == m]
    idx = same.index(d)
    feat[d]["tom"] = (idx <= 2) or (idx >= len(same) - 2)

def z(v):
    n = len(v)
    if n < 2: return 0.0, 0.0
    m = sum(v) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1))
    return m, (m / sd * math.sqrt(n) if sd > 0 else 0.0)

def era(pr):
    ds = sorted(p[0] for p in pr); mid = ds[len(ds) // 2]
    a = [v for dd, v in pr if dd < mid]; b = [v for dd, v in pr if dd >= mid]
    _, za = z(a); _, zb = z(b)
    return round(za, 2), round(zb, 2), round(sum(a), 1), round(sum(b), 1)

P_I = {d: (-feat[d]["intra"]) * LEV - TH_I for d in dl if feat[d].get("ret") is not None}
C_I = {d: feat[d]["intra"] * LEV - TH_I for d in dl if feat[d].get("ret") is not None}
C_O = {d: feat[d]["ret"] * LEV - TH_O for d in dl if feat[d].get("ret") is not None and d != dl[0]}

out = {"meta": {"days": len(dl)}, "arms": {}, "control": {}}

def arm(name, ds, book):
    v = [(d, book[d]) for d in ds if d in book]
    if len(v) < 15:
        out["arms"][name] = {"n": len(v), "verdict": "TOO-FEW"}
        return
    m, zz = z([x for _, x in v]); ez = era(v)
    yrs = collections.Counter()
    for dd, x in v: yrs[dd[:4]] += x
    pos_y = sum(1 for y in yrs if yrs[y] > 0)
    out["arms"][name] = {"n": len(v), "sum": round(sum(x for _, x in v), 1), "avg": round(m, 3),
                         "z": round(zz, 2), "era_pre_z": ez[0], "era_post_z": ez[1],
                         "pre_sum": ez[2], "post_sum": ez[3], "pos_years": f"{pos_y}/{len(yrs)}"}

dn1 = [d for d in dl if feat[d].get("streak") == 1]
dn2p = [d for d in dl if feat[d].get("streak", 0) >= 2]
dn3p = [d for d in dl if feat[d].get("streak", 0) >= 3]
upst = [d for d in dl if feat[d].get("streak") == 0 and feat[d].get("ret") is not None]  # prev up (streak reset w/o down)
arm("A1_streak2plus_PUT", dn2p, P_I)
arm("A1c_streak2plus_CALL", dn2p, C_I)
arm("A2_streak1_PUT", dn1, P_I)
arm("A2c_streak1_CALL", dn1, C_I)
arm("A3_rvolHIGH_PUT", [d for d in dl if (feat[d].get("rvol") or 0) > 1.5], P_I)
arm("A3c_rvolHIGH_CALL", [d for d in dl if (feat[d].get("rvol") or 0) > 1.5], C_I)
arm("A4_widePREV_PUT", [d for d in dl if feat[d].get("rng20") and feat[d]["rng"] and dl.index(d) > 0 and feat[dl[dl.index(d) - 1]]["rng"] > 2 * feat[d]["rng20"]], P_I)
arm("A5_closeLOW25_PUT", [d for d in dl if dl.index(d) > 0 and feat[dl[dl.index(d) - 1]]["pos"] <= 0.25], P_I)
arm("A5c_closeLOW25_CALL", [d for d in dl if dl.index(d) > 0 and feat[dl[dl.index(d) - 1]]["pos"] <= 0.25], C_I)
arm("A6_tom_CALL_overnight", [d for d in dl if feat[d].get("tom") and d in C_O], C_O)
arm("A6c_tom_CALL_intraday", [d for d in dl if feat[d].get("tom")], C_I)
arm("A7_breadth7down_PUT", [d for d in dl if feat[d].get("bd_neg") is not None and dl.index(d) > 0 and feat[dl[dl.index(d) - 1]].get("bd_neg") is not None and feat[dl[dl.index(d) - 1]]["bd_neg"] >= 7], P_I)
arm("A7c_breadth7down_CALL", [d for d in dl if feat[d].get("bd_neg") is not None and dl.index(d) > 0 and feat[dl[dl.index(d) - 1]].get("bd_neg") is not None and feat[dl[dl.index(d) - 1]]["bd_neg"] >= 7], C_I)
arm("A8_fri_overnight_CALL", [d for d in dl if datetime.date(int(d[:4]), int(d[5:7]), int(d[8:10])).weekday() == 4 and d in C_O], C_O)

arm("CTRL_all_CALL_intraday", dl, C_I)
arm("CTRL_all_CALL_overnight", dl, C_O)
arm("CTRL_all_PUT_intraday", dl, P_I)

# up-drift anatomy per year (spot)
anat = {}
for d in dl:
    if feat[d].get("ret") is None: continue
    y = d[:4]
    a = anat.setdefault(y, {"on": [], "in": []})
    if feat[d]["gap"] is not None: a["on"].append(feat[d]["gap"])
    a["in"].append(feat[d]["intra"])
out["control"]["drift_anatomy_per_year"] = {
    y: {"overnight_avg%": round(sum(v["on"]) / len(v["on"]), 4),
        "intraday_avg%": round(sum(v["in"]) / len(v["in"]), 4)} for y, v in sorted(anat.items())}

json.dump(out, open("/workspace/github__arshitasanchit__-tradebot-call-put/harness/data/exp286_hidden_axes.json", "w"), indent=1)
for k, v in out["arms"].items():
    print(f"{k:30s} {v}")
print()
for y, v in out["control"]["drift_anatomy_per_year"].items():
    print(y, v)
