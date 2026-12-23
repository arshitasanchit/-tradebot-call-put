#!/usr/bin/env python3
"""exp376: full-length backtest of imported datasets (GEX + flow proxies).

Memory rules (exp376b rewrite after OOM):
- NEVER keep per-day per-strike dicts across days/years.
- Per file: stream row-groups, extract per-day features, drop strike detail.
- Flow: per file arrow group_by, keep only daily call/put volume sums.

Datasets (DATA_SOURCES.md):
  A. SPY/QQQ/IWM EOD chains 2008-2025  -> /tmp/data_hunt/spy_eod_chains/spy/options_YYYY.parquet
     cols: date, strike, type(C/P), volume, open_interest, gamma, IV, delta
  B. SPY options 1-minute 2014-2025    -> /tmp/data_hunt/spy_opt_1m/*.parquet
     cols: ts, underlying, expiry, right, strike, open..close, volume

Strategies (all next-day long/flat, $10k start, fees 0.02% per switch):
  S0 buy&hold
  S1 long when net GEX > 0 (pin/dealer-long regime)
  S2 long when net GEX < 0 (convexity/unpin regime)
  S3 long when spot within 0.5% of call wall
  S4 long when spot within 0.5% of put wall
  S5 long when PCR_OI < 1
  S6 long when GEX>0 AND PCR_OI<1
  S7 long when 1m PCR_vol < 0.95 (flow proxy, 2014+)
Output: harness/data/exp376_gex_full_backtest.json
"""
import gc
import glob
import gzip
import json
import math
import os
import time
from collections import defaultdict

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
CHAINS = "/tmp/data_hunt/spy_eod_chains/spy"
FLOWDIR = "/tmp/data_hunt/spy_opt_1m"
OUT = os.path.join(REPO, "harness/data/exp376_gex_full_backtest.json")

GAMMA_MULT = 100.0  # contract multiplier


def gex_net(strikes, call_oi, put_oi, call_g, put_g, spot):
    """net GEX: (put_gamma*put_oi - call_gamma*call_oi)*100*S^2*0.01
    positive => dealers long gamma => pin regime."""
    s2 = spot * spot * 0.01 * GAMMA_MULT
    net = 0.0
    for i in range(len(strikes)):
        if call_oi[i]:
            net -= call_g[i] * call_oi[i]
        if put_oi[i]:
            net += put_g[i] * put_oi[i]
    return net * s2


def process_chain_file(path, rows):
    """One year file -> per-day feature rows appended to rows. No strike retention."""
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
    cs = ps = None  # per-day only
    def flush(day, cs, ps):
        if cs is None:
            return
        strikes_d = sorted(set(cs) | set(ps))
        call_oi = [cs.get(k, (0, 0.0, 0.0))[0] for k in strikes_d]
        call_g = [cs.get(k, (0, 0.0, 0.0))[1] for k in strikes_d]
        put_oi = [ps.get(k, (0, 0.0, 0.0))[0] for k in strikes_d]
        put_g = [ps.get(k, (0, 0.0, 0.0))[1] for k in strikes_d]
        call_oi_t = sum(v[0] for v in cs.values())
        put_oi_t = sum(v[0] for v in ps.values())
        call_v = sum(v[2] for v in cs.values())
        put_v = sum(v[2] for v in ps.values())
        # spot proxy: max-OI strike is decent; better use underlying file if present
        spot = None
        spot_file = os.path.join(CHAINS, "underlying_prices.parquet")
        try:
            if not hasattr(flush, "_spotmap"):
                ut = pq.read_table(spot_file)
                ud = ut.column("date").to_pylist()
                us = ut.column("close").to_pylist() if "close" in ut.column_names else ut.column(ut.column_names[-1]).to_pylist()
                flush._spotmap = dict(zip(ud, us))
                del ut
            spot = flush._spotmap.get(day)
        except Exception:
            spot = None
        if spot is None:
            # fallback: ATM strike with max total OI
            best, bo = None, -1
            for k in strikes_d:
                o = cs.get(k, (0, 0, 0))[0] + ps.get(k, (0, 0, 0))[0]
                if o > bo:
                    bo, best = o, k
            spot = float(best) if best else 0.0
        net = gex_net(strikes_d, call_oi, put_oi, call_g, put_g, spot)
        call_wall = max(cs, key=lambda k: cs[k][0]) if cs else None
        put_wall = max(ps, key=lambda k: ps[k][0]) if ps else None
        pcr_oi = (put_oi_t / call_oi_t) if call_oi_t else None
        rows.append({
            "date": day, "spot": spot, "net_gex": net,
            "call_wall": call_wall, "put_wall": put_wall,
            "pcr_oi": pcr_oi, "call_vol": call_v, "put_vol": put_v,
        })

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


def run_data_a():
    rows = []
    files = sorted(glob.glob(os.path.join(CHAINS, "options_*.parquet")))
    print(f"[A] {len(files)} chain files", flush=True)
    for f in files:
        t0 = time.time()
        before = len(rows)
        process_chain_file(f, rows)
        print(f"[A] {os.path.basename(f)}: +{len(rows)-before} days, {time.time()-t0:.0f}s, rss={mem_mb():.0f}MB", flush=True)
    return rows


def mem_mb():
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS"):
                return int(line.split()[1]) / 1024
    return 0.0


def run_data_b():
    """1m flow -> daily put/call volume ratio map."""
    daily = {}
    files = sorted(glob.glob(os.path.join(FLOWDIR, "*.parquet")))
    print(f"[B] {len(files)} 1m files", flush=True)
    for f in files:
        t0 = time.time()
        pf = pq.ParquetFile(f)
        parts = []
        for rg in range(pf.num_row_groups):
            tb = pf.read_row_group(rg, columns=["ts", "right", "volume"])
            ts = tb.column("ts")
            if ts.type.equals(pa.int64()):
                day = pc.strftime(pc.cast(ts, pa.timestamp("s")), format="%Y-%m-%d")
            else:
                day = pc.strftime(pc.cast(pc.cast(ts, pa.timestamp("ms")), pa.timestamp("s")), format="%Y-%m-%d")
            t2 = tb.append_column("day", day)
            agg = t2.group_by(["day", "right"]).aggregate([("volume", "sum")]).to_pydict()
            for d, r, v in zip(agg["day"], agg["right"], agg["volume_sum"]):
                e = daily.setdefault(d, [0, 0])
                if r in ("C", "call"):
                    e[0] += v
                else:
                    e[1] += v
        print(f"[B] {os.path.basename(f)}: {time.time()-t0:.0f}s, days={len(daily)}, rss={mem_mb():.0f}MB", flush=True)
        gc.collect()
    return daily


def bt(rows, sig_key, thr=None, cmp_fn=None):
    """rows sorted by date; signal known at close of day t -> position on day t+1."""
    cash = 10_000.0
    pos = False
    trades = 0
    eq = []
    n = len(rows)
    for i in range(n - 1):
        sig = rows[i].get(sig_key)
        want = False
        if sig is not None and not (isinstance(sig, float) and math.isnan(sig)):
            want = cmp_fn(sig) if cmp_fn else bool(sig)
        ret = rows[i + 1]["ret"]
        if want != pos:
            cash *= (1 - 0.0002)
            trades += 1
            pos = want
        if pos:
            cash *= (1 + ret)
        eq.append(cash)
    return {"final": round(cash, 2), "trades": trades, "n_days": n - 1}


def main():
    t0 = time.time()
    out = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "variant_count": 8,
           "note": "DSR applies (exp371); all next-day long/flat $10k"}

    rows = run_data_a()
    rows.sort(key=lambda r: r["date"])
    for i in range(len(rows) - 1):
        if rows[i]["spot"] and rows[i + 1]["spot"]:
            rows[i]["ret"] = rows[i + 1]["spot"] / rows[i]["spot"] - 1
        else:
            rows[i]["ret"] = 0.0
    rows[-1]["ret"] = 0.0
    print(f"[A] total days={len(rows)} ({rows[0]['date']}..{rows[-1]['date']}) {time.time()-t0:.0f}s", flush=True)

    def near_wall(row, key):
        w, s = row.get(key), row.get("spot")
        if not w or not s:
            return False
        return abs(s - w) / s <= 0.005

    def wall_sig(row, key):
        return 1 if near_wall(row, key) else 0

    for r in rows:
        r["sig_gex_pos"] = 1 if r["net_gex"] > 0 else 0
        r["sig_gex_neg"] = 1 if r["net_gex"] < 0 else 0
        r["sig_cwall"] = wall_sig(r, "call_wall")
        r["sig_pwall"] = wall_sig(r, "put_wall")
        r["sig_pcr"] = 1 if (r["pcr_oi"] is not None and r["pcr_oi"] < 1.0) else 0
        r["sig_combo"] = 1 if (r["net_gex"] > 0 and r["sig_pcr"]) else 0

    out["data_a_days"] = len(rows)
    out["data_a_range"] = [rows[0]["date"], rows[-1]["date"]]
    out["strategies"] = {
        "S0_buy_hold": bt(rows, "sig_gex_pos", cmp_fn=lambda _: True),
        "S1_gex_pos_long": bt(rows, "sig_gex_pos"),
        "S2_gex_neg_long": bt(rows, "sig_gex_neg"),
        "S3_call_wall_long": bt(rows, "sig_cwall"),
        "S4_put_wall_long": bt(rows, "sig_pwall"),
        "S5_pcr_oi_lt1_long": bt(rows, "sig_pcr"),
        "S6_gex_pos_and_pcr": bt(rows, "sig_combo"),
    }
    print(f"[A] strategies done, rss={mem_mb():.0f}MB", flush=True)
    del rows
    gc.collect()

    try:
        daily = run_data_b()
        frows = []
        for d in sorted(daily):
            c, p = daily[d]
            if c > 0:
                frows.append({"date": d, "sig_pcr_vol": 1 if (p / c) < 0.95 else 0})
        del daily
        gc.collect()
        # align with spot series: reuse EOD chain spot map
        spotmap = {}
        ut = pq.read_table(os.path.join(CHAINS, "underlying_prices.parquet"))
        ud = ut.column("date").to_pylist()
        uc = ut.column("close").to_pylist() if "close" in ut.column_names else ut.column(ut.column_names[-1]).to_pylist()
        spotmap = dict(zip(ud, uc))
        del ut
        for i in range(len(frows) - 1):
            s0, s1 = spotmap.get(frows[i]["date"]), spotmap.get(frows[i + 1]["date"])
            frows[i]["ret"] = (s1 / s0 - 1) if (s0 and s1) else 0.0
        if frows:
            frows[-1]["ret"] = 0.0
        out["data_b_days"] = len(frows)
        out["data_b_range"] = [frows[0]["date"], frows[-1]["date"]] if frows else None
        out["strategies"]["S7_1m_pcr_vol_lt095"] = bt(frows, "sig_pcr_vol") if frows else None
    except Exception as e:
        out["flow_error"] = repr(e)
        print(f"[B] ERROR {e!r}", flush=True)

    out["done"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out["wall_s"] = round(time.time() - t0, 1)
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=2)
    print("WROTE", OUT, flush=True)
    print(json.dumps(out["strategies"], indent=2), flush=True)


if __name__ == "__main__":
    main()
