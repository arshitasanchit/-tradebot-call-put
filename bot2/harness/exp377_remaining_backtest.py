#!/usr/bin/env python3
"""exp377: backtest REMAINING downloaded datasets (kuch miss na ho - user order).

exp376 covered SPY EOD chains (directional). Remaining:
  A. QQQ EOD chains 2011-2025 + IWM EOD chains 2008-2025 -> same 7 GEX directional strategies
  B. SPY 1-min options INTRADAY: morning (09:30-11:00 ET) put/call volume -> afternoon SPY return
     (PM return from repo 5m csv harness/data/spy_10y_5m.csv, overlap ~2016-12..2025-12)
  C. whale-options PROXY: 1m options daily volume spike / put-share -> next-day SPY long/flat
     (honest: whale engine needs tick prints; 1m bars = volume-spike proxy only)

Memory rules from exp376: per-day features extracted then dropped, no cross-year strike retention.
Output: harness/data/exp377_remaining_backtest.json
"""
import gc
import glob
import json
import math
import os
import time
from collections import defaultdict
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
CHAINS = "/tmp/data_hunt/spy_eod_chains"
FLOWDIR = "/tmp/data_hunt/spy_opt_1m"
FIVEM = os.path.join(REPO, "harness/data/spy_10y_5m.csv")
OUT = os.path.join(REPO, "harness/data/exp377_remaining_backtest.json")
ET = ZoneInfo("America/New_York")
FEE = 0.0002

def mem_mb():
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS"):
                return int(line.split()[1]) / 1024
    return 0.0

def gex_net(strikes, cs, ps, spot):
    s2 = spot * spot * 0.01 * 100.0
    net = 0.0
    for k in strikes:
        co, cg, _ = cs.get(k, (0, 0.0, 0.0))
        po, pg, _ = ps.get(k, (0, 0.0, 0.0))
        net += pg * po - cg * co
    return net * s2

def process_chain_file(path, spotmap, rows):
    tb = pq.read_table(path)
    dates = tb.column("date").to_pylist()
    strikes = tb.column("strike").to_pylist()
    types = tb.column("type").to_pylist()
    vol = tb.column("volume").to_pylist()
    oi = tb.column("open_interest").to_pylist()
    gamma = tb.column("gamma").to_pylist()
    del tb
    gc.collect()
    cur = None
    cs = ps = None

    def flush(day, cs, ps):
        if cs is None:
            return
        spot = spotmap.get(str(day)) or spotmap.get(day)
        if not spot:
            return
        strikes_d = sorted(set(cs) | set(ps))
        call_oi_t = sum(v[0] for v in cs.values())
        put_oi_t = sum(v[0] for v in ps.values())
        net = gex_net(strikes_d, cs, ps, spot)
        call_wall = max(cs, key=lambda k: cs[k][0]) if cs else None
        put_wall = max(ps, key=lambda k: ps[k][0]) if ps else None
        pcr = (put_oi_t / call_oi_t) if call_oi_t else None
        rows.append({"date": str(day), "spot": float(spot), "net_gex": net,
                     "call_wall": call_wall, "put_wall": put_wall, "pcr_oi": pcr})

    for i in range(len(dates)):
        d = dates[i]
        if d != cur:
            flush(cur, cs, ps)
            cs, ps = defaultdict(lambda: (0, 0.0, 0.0)), defaultdict(lambda: (0, 0.0, 0.0))
            cur = d
        k = float(strikes[i])
        g = gamma[i] or 0.0
        o = oi[i] or 0
        v = vol[i] or 0
        if types[i] in ("C", "c", "call"):
            e = cs[k]
            cs[k] = (e[0] + o, max(e[1], g), e[2] + v)
        else:
            e = ps[k]
            ps[k] = (e[0] + o, max(e[1], g), e[2] + v)
    flush(cur, cs, ps)
    cs = ps = None
    del dates, strikes, types, vol, oi, gamma
    gc.collect()

def load_spotmap(sym):
    ut = pq.read_table(os.path.join(CHAINS, sym, "underlying_prices.parquet"))
    ud = [str(x) for x in ut.column("date").to_pylist()]
    uc = ut.column("close").to_pylist()
    del ut
    return dict(zip(ud, uc))

def run_chains(sym):
    spotmap = load_spotmap(sym)
    rows = []
    files = sorted(glob.glob(os.path.join(CHAINS, sym, "options_*.parquet")))
    print(f"[{sym.upper()}] {len(files)} files", flush=True)
    for f in files:
        t0 = time.time()
        b = len(rows)
        process_chain_file(f, spotmap, rows)
        print(f"[{sym.upper()}] {os.path.basename(f)} +{len(rows)-b}d {time.time()-t0:.0f}s rss={mem_mb():.0f}MB", flush=True)
    rows.sort(key=lambda r: r["date"])
    for i in range(len(rows) - 1):
        rows[i]["ret"] = rows[i + 1]["spot"] / rows[i]["spot"] - 1
    if rows:
        rows[-1]["ret"] = 0.0
    return rows

def chain_strategies(rows):
    out = {}
    if not rows:
        return out
    for r in rows:
        s = r["spot"]
        r["sig_gex_pos"] = 1 if r["net_gex"] > 0 else 0
        r["sig_gex_neg"] = 1 if r["net_gex"] < 0 else 0
        cw = r["call_wall"]
        pw = r["put_wall"]
        r["sig_cwall"] = 1 if (cw and abs(s - cw) / s <= 0.005) else 0
        r["sig_pwall"] = 1 if (pw and abs(s - pw) / s <= 0.005) else 0
        r["sig_pcr"] = 1 if (r["pcr_oi"] is not None and r["pcr_oi"] < 1.0) else 0
        r["sig_combo"] = 1 if (r["net_gex"] > 0 and r["sig_pcr"]) else 0
    out["S0_buy_hold"] = bt(rows, "sig_gex_pos", lambda _: True)
    out["S1_gex_pos_long"] = bt(rows, "sig_gex_pos")
    out["S2_gex_neg_long"] = bt(rows, "sig_gex_neg")
    out["S3_call_wall_long"] = bt(rows, "sig_cwall")
    out["S4_put_wall_long"] = bt(rows, "sig_pwall")
    out["S5_pcr_oi_lt1_long"] = bt(rows, "sig_pcr")
    out["S6_gex_pos_and_pcr"] = bt(rows, "sig_combo")
    return out

def bt(rows, key, fn=None, ret_key="ret"):
    cash = 10_000.0
    pos = False
    trades = 0
    for i in range(len(rows) - 1):
        sig = rows[i].get(key)
        want = fn(sig) if fn else bool(sig)
        if want != pos:
            cash *= (1 - FEE)
            trades += 1
            pos = want
        if pos:
            cash *= (1 + rows[i + 1][ret_key])
    return {"final": round(cash, 2), "trades": trades}

def pm_returns():
    """date -> afternoon (11:00 ET to close) return from repo 5m csv."""
    pm = {}
    with open(FIVEM) as fh:
        next(fh)
        cur_d = None
        pm_open = pm_close = None
        for line in fh:
            parts = line.strip().split(",")
            if len(parts) < 5:
                continue
            dt = datetime.fromisoformat(parts[0]).astimezone(ET)
            d = dt.date().isoformat()
            t = dt.hour * 60 + dt.minute
            if d != cur_d:
                if cur_d and pm_open and pm_close:
                    pm[cur_d] = pm_close / pm_open - 1
                cur_d, pm_open, pm_close = d, None, None
            if 11 * 60 <= t < 16 * 60:
                if pm_open is None:
                    pm_open = float(parts[1])
                pm_close = float(parts[4])
        if cur_d and pm_open and pm_close:
            pm[cur_d] = pm_close / pm_open - 1
    return pm

def run_1m_intraday():
    """daily: am_c, am_p (09:30-11:00 ET option volume); also daily totals for whale proxy."""
    daily = {}
    files = sorted(glob.glob(os.path.join(FLOWDIR, "*.parquet")))
    print(f"[1M] {len(files)} files", flush=True)
    for f in files:
        t0 = time.time()
        pf = pq.ParquetFile(f)
        for rg in range(pf.num_row_groups):
            tb = pf.read_row_group(rg, columns=["ts", "right", "volume"])
            ts = tb.column("ts")
            ts_ny = pc.cast(ts, pa.timestamp("us", tz="America/New_York"))
            day = pc.strftime(ts_ny, format="%Y-%m-%d")
            hour = pc.hour(ts_ny)
            minute = pc.minute(ts_ny)
            tmin = pc.add(pc.multiply(hour, 60), minute)
            is_am = pc.and_(pc.greater_equal(tmin, 570), pc.less(tmin, 660))
            tb2 = tb.append_column("day", day).append_column("am", is_am)
            agg = tb2.group_by(["day", "am", "right"]).aggregate([("volume", "sum")]).to_pydict()
            for d, am, r, v in zip(agg["day"], agg["am"], agg["right"], agg["volume_sum"]):
                e = daily.setdefault(d, [0.0, 0.0, 0.0, 0.0])  # am_c, am_p, day_c, day_p
                is_c = r in ("C", "c", "call")
                if am:
                    if is_c:
                        e[0] += v
                    else:
                        e[1] += v
                if is_c:
                    e[2] += v
                else:
                    e[3] += v
        print(f"[1M] {os.path.basename(f)} {time.time()-t0:.0f}s days={len(daily)} rss={mem_mb():.0f}MB", flush=True)
        gc.collect()
    return daily

def main():
    t0 = time.time()
    out = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "variant_count": 26,
           "note": "DSR applies (exp371); next-day long/flat unless noted; $10k, fee 0.02%"}

    for sym in ("qqq", "iwm"):
        rows = run_chains(sym)
        out[f"{sym}_days"] = len(rows)
        out[f"{sym}_range"] = [rows[0]["date"], rows[-1]["date"]] if rows else None
        out[f"{sym}_strategies"] = chain_strategies(rows)
        print(f"[{sym.upper()}] DONE {time.time()-t0:.0f}s", flush=True)
        del rows
        gc.collect()

    pm = pm_returns()
    daily = run_1m_intraday()

    dates = sorted(daily)
    rows = []
    for i, d in enumerate(dates):
        am_c, am_p, d_c, d_p = daily[d]
        if am_c + am_p <= 0:
            continue
        r = {"date": d, "am_pcr": am_p / am_c if am_c else None,
             "am_vol": am_c + am_p, "day_pcr": d_p / d_c if d_c else None,
             "day_vol": d_c + d_p}
        r["ret_pm"] = pm.get(d)
        r["ret_next"] = None
        rows.append(r)
    for i in range(len(rows) - 1):
        rows[i]["ret_next"] = pm.get(rows[i + 1]["date"])  # overnight+PM proxy: next day PM return
    vol_hist = []
    for r in rows:
        if len(vol_hist) >= 20:
            avg = sum(vol_hist[-20:]) / 20
            r["vol_spike"] = r["day_vol"] / avg if avg else None
        else:
            r["vol_spike"] = None
        vol_hist.append(r["day_vol"])

    b_rows = [r for r in rows if r["ret_pm"] is not None]
    out["b_days"] = len(b_rows)
    out["b_range"] = [b_rows[0]["date"], b_rows[-1]["date"]] if b_rows else None
    out["intraday_strategies"] = {
        "P0_long_pm_every_day": bt(b_rows, "am_pcr", lambda s: True, "ret_pm"),
        "P1_am_pcr_lt1_long_pm": bt(b_rows, "am_pcr", lambda s: s is not None and s < 1, "ret_pm"),
        "P2_am_pcr_gt1_long_pm": bt(b_rows, "am_pcr", lambda s: s is not None and s > 1, "ret_pm"),
        "P3_am_vol_spike_long_pm": bt(b_rows, "vol_spike", lambda s: s is not None and s > 1.5, "ret_pm"),
        "P4_am_pcr_lt1_long_nextday": bt([r for r in rows if r["ret_next"] is not None],
                                          "am_pcr", lambda s: s is not None and s < 1, "ret_next"),
    }

    c_rows = [r for r in rows if r["ret_next"] is not None]
    out["whale_proxy_strategies"] = {
        "W0_long_next_every_day": bt(c_rows, "vol_spike", lambda s: True, "ret_next"),
        "W1_day_vol_spike2x_long_next": bt(c_rows, "vol_spike", lambda s: s is not None and s > 2.0, "ret_next"),
        "W2_put_share_lt55_long_next": bt(c_rows, "day_pcr", lambda s: s is not None and s < 1.22, "ret_next"),
        "W3_spike_and_panic_flat_next": bt(c_rows, "vol_spike", lambda s: not (s is not None and s > 2.0), "ret_next"),
    }
    out["c_days"] = len(c_rows)

    out["done"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out["wall_s"] = round(time.time() - t0, 1)
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=2)
    print("WROTE", OUT, flush=True)


if __name__ == "__main__":
    main()
