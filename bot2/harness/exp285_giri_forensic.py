#!/usr/bin/env python3
"""exp285 GIRI FORENSIC (user: 'jaha market giri hai 10 years every minute, humne put nahi
lagaya kyun — reasons pe attack karo, secret nikalo').

PRE-REGISTERED DESIGN (locked before any result seen):
  Data: /tmp/era163_*.csv (120 chunks, SPY 5m, 10y) + /tmp/exp274bsp1/bs0_*.json (BAKE #46 logs).
  GIRI events (day-scale):
    G05: close-to-close ret <= -0.5%      G10: <= -1.0%
    G20: <= -2.0%                         GID: intraday (open->low) drawdown <= -1.0%
    GAPD: gap-down open (open <= prev_close * 0.995)
  NAIVE PUT PLANS (premium level, 8x leverage, ATM-delta ~1, theta):
    P1 open-hold-close : pnl% = (-intraday_ret)% * 8 - 0.6 (half-day theta)
    P2 close-hold-close(1d): pnl% = (-ret)% * 8 - 1.2 (full-day theta, overnight included)
    P3 late-fade : if first 30min ret < 0 -> enter 10:00-bar, exit close (theta 0.6)
  SEPARATORS (secret hunt, pre-registered):
    streak_pos (1 / 2 / 3+ consecutive down close-to-close days), gap sign,
    prev-VIX regime (<16 / 16-24 / >24), dow, prev-day range.
  ENGINE COVERAGE: per giri-day engine put/call pnl from logs; coverage% = engine_put_pnl / P1_pnl_sum.
  SIGMA-GATE: |z| >= 2 single-cell, ~2.8 family, era split (pre/post mid-date) for any keeper.
"""
import glob, json, math, os, collections

CHUNKS = sorted(glob.glob("/tmp/era163_*.csv"))
LOGS = sorted(glob.glob("/tmp/exp274bsp1/bs0_*.json"))
LEV = 8.0
THETA_INTRA = 0.6
THETA_1D = 1.2

def load_days():
    days = {}
    for ch, path in enumerate(CHUNKS):
        cur = None
        with open(path) as f:
            header = f.readline()
            for line in f:
                p = line.rstrip("\n").split(",")
                if len(p) < 6:
                    continue
                ts = p[0]
                d = ts[:10]
                o, h, l, c = float(p[1]), float(p[2]), float(p[3]), float(p[4])
                if cur is None or cur != d:
                    cur = d
                    rec = days.setdefault(d, {"open": o, "high": h, "low": l, "close": c,
                                              "open_t": ts, "n": 1, "ch": ch,
                                              "first30_first": None, "first30_close": None,
                                              "t0": ts})
                    if cur != d and rec["n"] == 1 and rec["open_t"] != ts:
                        pass
                else:
                    rec["high"] = max(rec["high"], h)
                    rec["low"] = min(rec["low"], l)
                    rec["close"] = c
                    rec["n"] += 1
                # first 30 min = first 6 bars
                r = days[d]
                if r["first30_first"] is None:
                    r["first30_first"] = c
                if r["n"] <= 6:
                    r["first30_close"] = c
    return days

def load_engine():
    eng = collections.defaultdict(lambda: {"put": 0.0, "call": 0.0, "n_put": 0, "n_call": 0})
    for path in LOGS:
        for t in json.load(open(path)):
            e = eng[t["ts"]]
            if t["side"] == "put":
                e["put"] += t["pnl"]; e["n_put"] += 1
            else:
                e["call"] += t["pnl"]; e["n_call"] += 1
    return eng

def z_of(vals):
    n = len(vals)
    if n < 2:
        return 0.0, 0.0
    m = sum(vals) / n
    var = sum((v - m) ** 2 for v in vals) / (n - 1)
    sd = math.sqrt(var)
    return m, (m / sd * math.sqrt(n) if sd > 0 else 0.0)

def era_split(pairs):
    """pairs: list of (date, value). Split at mid-date, z per half."""
    ds = sorted(p[0] for p in pairs)
    mid = ds[len(ds) // 2]
    pre = [v for d, v in pairs if d < mid]
    post = [v for d, v in pairs if d >= mid]
    mp, zp = z_of(pre)
    mq, zq = z_of(post)
    return {"mid": mid, "pre_n": len(pre), "pre_sum": round(sum(pre), 1), "pre_z": round(zp, 2),
            "post_n": len(post), "post_sum": round(sum(post), 1), "post_z": round(zq, 2)}

def main():
    days = load_days()
    eng = load_engine()
    dlist = sorted(days)
    # daily features
    feat = {}
    prev_c = None
    streak = 0
    for d in dlist:
        r = days[d]
        if prev_c is None:
            ret = gap = None
        else:
            ret = (r["close"] / prev_c - 1) * 100
            gap = (r["open"] / prev_c - 1) * 100
        intra = (r["close"] / r["open"] - 1) * 100
        dd_intra = (r["low"] / r["open"] - 1) * 100
        if ret is not None and ret < 0:
            streak += 1
        elif ret is not None:
            streak = 1
        feat[d] = {"ret": ret, "gap": gap, "intra": intra, "dd": dd_intra, "streak": streak}
        prev_c = r["close"]

    # VIX prev-day
    vix = {}
    vpath = "/workspace/github__arshitasanchit__-tradebot-call-put/harness/data/fred_vixcls.csv"
    if os.path.exists(vpath):
        rows = [l.split(",") for l in open(vpath).read().strip().splitlines()[1:]]
        vs = [(p[0], float(p[1])) for p in rows if len(p) >= 2 and p[1] not in (".", "")]
        for i in range(1, len(vs)):
            vix[vs[i][0]] = vs[i - 1][1]

    dow = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    import datetime
    def dname(d):
        return dow[datetime.date(int(d[:4]), int(d[5:7]), int(d[8:10])).weekday()]

    # P1 open-hold-close per day (all days = universe baseline)
    p1 = {d: (-feat[d]["intra"]) * LEV - THETA_INTRA for d in dlist if feat[d]["ret"] is not None}
    p2 = {d: (-feat[d]["ret"]) * LEV - THETA_1D for d in dlist if feat[d]["ret"] is not None}
    p3 = {}
    for d in dlist:
        r = days[d]
        if r["first30_first"]:
            f30 = (r["first30_close"] / r["first30_first"] - 1) * 100
            if f30 < 0:
                p3[d] = (-(r["close"] / r["first30_close"] - 1) * 100) * LEV - THETA_INTRA

    out = {"meta": {"chunks": len(CHUNKS), "days": len(dlist), "engine_days": len(eng),
                    "theta_intra": THETA_INTRA, "theta_1d": THETA_1D, "lev": LEV},
           "giris": {}, "separators": {}, "engine_coverage": {}, "secret": {}}

    base1 = [p1[d] for d in p1]
    bm, bz = z_of(base1)
    out["giris"]["ALL_days_P1"] = {"n": len(base1), "sum": round(sum(base1), 1),
                                   "avg": round(bm, 3), "z": round(bz, 2)}

    # Giri groups
    def group_stats(name, ds):
        v1 = [(d, p1[d]) for d in ds if d in p1]
        v2 = [(d, p2[d]) for d in ds if d in p2]
        v3 = [(d, p3[d]) for d in ds if d in p3]
        s1 = [v for _, v in v1]
        m1, z1 = z_of(s1)
        m2, z2 = z_of([v for _, v in v2])
        m3, z3 = z_of([v for _, v in v3])
        out["giris"][name] = {"n": len(s1), "P1_sum": round(sum(s1), 1), "P1_avg": round(m1, 3),
                              "P1_z": round(z1, 2), "P2_avg": round(m2, 3), "P2_z": round(z2, 2),
                              "P3_n": len(v3), "P3_avg": round(m3, 3), "P3_z": round(z3, 2),
                              "era_P1": era_split(v1)}
        return ds

    g05 = [d for d in dlist if feat[d]["ret"] is not None and feat[d]["ret"] <= -0.5]
    g10 = [d for d in g05 if feat[d]["ret"] <= -1.0]
    g20 = [d for d in g10 if feat[d]["ret"] <= -2.0]
    gid = [d for d in dlist if feat[d]["dd"] <= -1.0]
    gapd = [d for d in dlist if feat[d]["gap"] is not None and feat[d]["gap"] <= -0.5]
    group_stats("G05_le_-0.5pct", g05)
    group_stats("G10_le_-1pct", g10)
    group_stats("G20_le_-2pct", g20)
    group_stats("GID_intraday_dd_le_-1pct", gid)
    group_stats("GAPD_gapdown_open", gapd)

    # SEPARATORS on G05 (the giri family): streak / gap / vix / dow
    for sp, lab in ((1, "streak1"), (2, "streak2"), (3, "streak3plus")):
        ds = [d for d in g05 if feat[d]["streak"] == sp] if sp < 3 else \
             [d for d in g05 if feat[d]["streak"] >= 3]
        if ds:
            group_stats("SEP_" + lab, ds)
    up_open = [d for d in g05 if feat[d]["gap"] is not None and feat[d]["gap"] > 0]
    dn_open = [d for d in g05 if feat[d]["gap"] is not None and feat[d]["gap"] <= 0]
    if up_open:
        group_stats("SEP_G05_gapUP", up_open)
    if dn_open:
        group_stats("SEP_G05_gapDOWN", dn_open)
    for lab, lo, hi in (("vix_lt16", 0, 16), ("vix_16_24", 16, 24), ("vix_gt24", 24, 99)):
        ds = [d for d in g05 if d in vix and lo <= vix[d] < hi]
        if ds:
            group_stats("SEP_G05_" + lab, ds)
    for w in range(5):
        ds = [d for d in g05 if dname(d) == dow[w]]
        if ds:
            group_stats("SEP_G05_" + dow[w], ds)

    # ENGINE COVERAGE on giri days
    def coverage(name, ds):
        ep = sum(eng[d]["put"] for d in ds if d in eng)
        ec = sum(eng[d]["call"] for d in ds if d in eng)
        np_ = sum(eng[d]["n_put"] for d in ds if d in eng)
        nc = sum(eng[d]["n_call"] for d in ds if d in eng)
        cov = [d for d in ds if d in eng and eng[d]["n_put"] > 0]
        unc = [d for d in ds if d not in cov]
        theo = sum(p1[d] for d in ds if d in p1)
        out["engine_coverage"][name] = {
            "days": len(ds), "eng_put_pnl": round(ep, 1), "eng_call_pnl": round(ec, 1),
            "n_put": np_, "n_call": nc, "days_with_put": len(cov),
            "days_no_put": len(unc), "P1_theoretical": round(theo, 1),
            "capture_pct": round(ep / theo * 100, 1) if abs(theo) > 1e-9 else None}
        return cov, unc

    cov05, unc05 = coverage("G05", g05)
    coverage("G10", g10)
    coverage("G20", g20)
    coverage("GID", gid)

    # SECRET: on no-put giri days, what would P1 have paid? and which separator explains?
    if unc05:
        v = [(d, p1[d]) for d in unc05 if d in p1]
        m, z = z_of([x for _, x in v])
        out["secret"]["no_put_days_P1"] = {"n": len(v), "sum": round(sum(x for _, x in v), 1),
                                           "avg": round(m, 3), "z": round(z, 2),
                                           "era": era_split(v)}
        st = collections.Counter()
        for d in unc05:
            s = feat[d]["streak"]
            st["1" if s == 1 else ("2" if s == 2 else "3plus")] += 1
        out["secret"]["no_put_streak_mix"] = dict(st)
        gp = collections.Counter()
        for d in unc05:
            g = feat[d]["gap"]
            gp["gapUP" if (g is not None and g > 0) else "gapDOWN"] += 1
        out["secret"]["no_put_gap_mix"] = dict(gp)

    # continuation vs bounce law check: P1 avg by streak on ALL down days
    alldn = [d for d in dlist if feat[d]["ret"] is not None and feat[d]["ret"] < 0]
    for sp, lab in ((1, "ALLdn_streak1"), (2, "ALLdn_streak2"), (3, "ALLdn_streak3plus")):
        ds = [d for d in alldn if feat[d]["streak"] == sp] if sp < 3 else \
             [d for d in alldn if feat[d]["streak"] >= 3]
        v = [(d, p1[d]) for d in ds]
        if v:
            m, z = z_of([x for _, x in v])
            out["secret"][lab] = {"n": len(v), "sum": round(sum(x for _, x in v), 1),
                                  "avg": round(m, 3), "z": round(z, 2), "era": era_split(v)}

    # worst-10 and best-10 P1 days among G10 (deep giris)
    deep = sorted(((p1[d], d) for d in g10), key=lambda x: x[0])
    out["secret"]["G10_worst10_P1"] = [[d, round(v, 2)] for v, d in deep[:10]]
    out["secret"]["G10_best10_P1"] = [[d, round(v, 2)] for v, d in deep[-10:]]

    json.dump(out, open("/workspace/github__arshitasanchit__-tradebot-call-put/"
                        "harness/data/exp285_giri_forensic.json", "w"), indent=1)
    print(json.dumps(out, indent=1)[:7000])

if __name__ == "__main__":
    main()
