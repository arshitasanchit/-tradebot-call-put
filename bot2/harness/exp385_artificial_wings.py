#!/usr/bin/env python3
"""exp385: ARTIFICIAL WINGS - user ka idea.
Naked 0DTE strangle becho (koi wings nahi kharide), aur CODE wing ban jaata hai:
jab short leg ka premium stop_mult x entry ho jaaye -> usi minute buy-back.
Variants: stop 2x/3x, exit both legs vs sirf loser leg, comm vs stress fill.
Compare: real-wings IC (exp384c) vs naked vs artificial-wings.
Output: harness/data/exp385_artificial_wings.json
"""
import glob, gc, json, os, time
from collections import defaultdict
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
FLOWDIR = "/tmp/data_hunt/spy_opt_1m"
OUT = os.path.join(REPO, "harness/data/exp385_artificial_wings.json")
ET = "America/New_York"
COMM_LEG = 0.65

ut = pd.read_parquet("/tmp/data_hunt/spy_eod_chains/spy/underlying_prices.parquet")
ut["date"] = ut["date"].astype(str)
spot_close = dict(zip(ut["date"], ut["close"]))
spot10 = {}
df10 = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
ts5 = pd.to_datetime(df10["timestamp"], utc=True).dt.tz_convert(ET)
df10.index = ts5
for d, g in df10.groupby(df10.index.date):
    g10 = g[(g.index.hour == 10) & (g.index.minute == 0)]
    if len(g10):
        spot10[str(d)] = float(g10["open"].iloc[0])

stats = defaultdict(lambda: {"n": 0, "pnl": 0.0, "wins": 0, "worst": 0.0})
yearly = defaultdict(lambda: defaultdict(float))


def record(tag, di, pnl):
    st = stats[tag]
    st["n"] += 1
    st["pnl"] += pnl
    st["wins"] += 1 if pnl > 0 else 0
    st["worst"] = min(st["worst"], pnl)
    yearly[tag][di[:4]] += pnl


def settle(pm, pk, cm, ck, s):
    return (pm - max(0.0, pk - s)) + (cm - max(0.0, s - ck))


def simulate(day, hh, e, tl):
    pm, cm, pk, ck, ts0 = e["pm"], e["cm"], e["pk"], e["ck"], e["ts"]
    s = spot_close.get(day)
    if s is None:
        return
    put_tl = tl.get(("P", pk), {})
    call_tl = tl.get(("C", ck), {})
    base = f"p{str(e['pct'])[2:]}_h{hh}"

    naked = settle(pm, pk, cm, ck, s)
    record(f"{base}_naked_comm", day, naked * 100 - 2 * COMM_LEG)

    for mult in (2.0, 3.0):
        mtag = f"{base}_stop{int(mult)}"
        ts_all = sorted(set(put_tl) | set(call_tl))
        m = mult
        # exit both legs at first trigger
        done = False
        for ts in ts_all:
            if ts <= ts0:
                continue
            pb = put_tl.get(ts)
            cb = call_tl.get(ts)
            if pb is None and cb is None:
                continue
            p_ok = pb is not None and pb[0] >= mult * pm
            c_ok = cb is not None and cb[0] >= mult * cm
            if p_ok or c_ok:
                pe = pb[0] if pb is not None else max(0.0, pk - s)
                ce = cb[0] if cb is not None else max(0.0, s - ck)
                pe_s = pb[1] if pb is not None else pe
                ce_s = cb[1] if cb is not None else ce
                pay = (pm - pe) + (cm - ce)
                pay_s = (pm - pe_s) + (cm - ce_s)
                record(f"{mtag}_both_comm", day, pay * 100 - 4 * COMM_LEG)
                record(f"{mtag}_both_stress", day, pay_s * 100 - 4 * COMM_LEG)
                done = True
                break
        if not done:
            record(f"{mtag}_both_comm", day, naked * 100 - 2 * COMM_LEG)
            record(f"{mtag}_both_stress", day, naked * 100 - 2 * COMM_LEG)

        # exit only the triggered leg (loser), winner rides to expiry
        put_back = None
        call_back = None
        for ts in ts_all:
            if ts <= ts0:
                continue
            if put_back is None:
                pb = put_tl.get(ts)
                if pb is not None and pb[0] >= mult * pm:
                    put_back = (ts, pb[0], pb[1])
            if call_back is None:
                cb = call_tl.get(ts)
                if cb is not None and cb[0] >= mult * cm:
                    call_back = (ts, cb[0], cb[1])
            if put_back and call_back:
                break
        comm_n = 2 * COMM_LEG
        pe = pe_s = max(0.0, pk - s)
        if put_back is not None:
            pe, pe_s = put_back[1], put_back[2]
            comm_n += COMM_LEG
        ce = ce_s = max(0.0, s - ck)
        if call_back is not None:
            ce, ce_s = call_back[1], call_back[2]
            comm_n += COMM_LEG
        pay = (pm - pe) + (cm - ce)
        pay_s = (pm - pe_s) + (cm - ce_s)
        record(f"{mtag}_loser_comm", day, pay * 100 - comm_n)
        record(f"{mtag}_loser_stress", day, pay_s * 100 - comm_n)


def run_year(path):
    pf = pq.ParquetFile(path)
    entries = {}
    for rg in range(pf.num_row_groups):
        tb = pf.read_row_group(rg, columns=["ts", "right", "strike", "close", "expiry"])
        ts_ny = pc.cast(tb.column("ts"), pa.timestamp("us", tz=ET))
        hour = pc.hour(ts_ny)
        minute = pc.minute(ts_ny)
        day = pc.strftime(ts_ny, format="%Y-%m-%d")
        exp = pc.strftime(tb.column("expiry"), format="%Y-%m-%d")
        tsv = pc.cast(ts_ny, pa.int64()).to_pylist()
        for hh, pct in ((10, 0.99), (10, 0.995), (15, 0.99), (15, 0.995)):
            m = pc.and_(pc.and_(pc.equal(hour, hh), pc.equal(minute, 0)), pc.equal(exp, day))
            idx = np.nonzero(m.to_pylist())[0]
            if len(idx) == 0:
                continue
            t = tb.take(idx)
            d = day.take(idx).to_pylist()
            r = t.column("right").to_pylist()
            k = t.column("strike").to_pylist()
            c = t.column("close").to_pylist()
            ti = [tsv[i] for i in idx]
            prem_ts = {}
            for di, ri, ki, ci, tii in zip(d, r, k, c, ti):
                key = (di, ri, ki)
                if key not in prem_ts or tii > prem_ts[key][1]:
                    prem_ts[key] = (ci, tii)
            for (di, ri, ki), (ci, tii) in prem_ts.items():
                s_in = spot10.get(di)
                if s_in is None:
                    continue
                e = entries.setdefault((di, pct, hh), {"ts": tii, "pct": pct, "hh": hh})
                if ri == "P":
                    tgt = round(s_in * pct, 0)
                    if e.get("pk") is None or abs(ki - tgt) < abs(e["pk"] - tgt):
                        e["pk"], e["pm"], e["ts"] = ki, ci, tii
                else:
                    tgt = round(s_in * pct, 0)
                    if e.get("ck") is None or abs(ki - tgt) < abs(e["ck"] - tgt):
                        e["ck"], e["cm"], e["ts"] = ki, ci, tii
        del tb, ts_ny, hour, minute, day, exp, tsv
    if not entries:
        return

    union = set()
    for (di, pct, hh), e in entries.items():
        if "pk" in e:
            union.add(e["pk"])
        if "ck" in e:
            union.add(e["ck"])
    union_arr = pa.array(sorted(union), type=pa.float64())

    tl = defaultdict(dict)
    for rg in range(pf.num_row_groups):
        tb = pf.read_row_group(rg, columns=["ts", "right", "strike", "close", "high", "expiry"])
        ts_ny = pc.cast(tb.column("ts"), pa.timestamp("us", tz=ET))
        day = pc.strftime(ts_ny, format="%Y-%m-%d")
        exp = pc.strftime(tb.column("expiry"), format="%Y-%m-%d")
        m = pc.and_(pc.equal(exp, day), pc.is_in(tb.column("strike"), value_set=union_arr))
        idx = np.nonzero(m.to_pylist())[0]
        del day, exp
        if len(idx) == 0:
            del tb, ts_ny
            continue
        t = tb.take(idx)
        d = day.take(idx).to_pylist() if False else pc.strftime(ts_ny.take(idx), format="%Y-%m-%d").to_pylist()
        r = t.column("right").to_pylist()
        k = t.column("strike").to_pylist()
        c = t.column("close").to_pylist()
        h = t.column("high").to_pylist()
        tsv = pc.cast(ts_ny.take(idx), pa.int64()).to_pylist()
        del tb, ts_ny, t
        for di, ri, ki, ci, hi, tii in zip(d, r, k, c, h, tsv):
            tl[(di, ri, ki)][tii] = (ci, hi)
        del d, r, k, c, h, tsv
    day_tl = defaultdict(dict)
    for (di, ri, ki), bars in tl.items():
        day_tl[di][(ri, ki)] = bars
    del tl
    gc.collect()

    for (di, pct, hh), e in entries.items():
        if "pk" not in e or "ck" not in e:
            continue
        simulate(di, e["hh"], e, day_tl.get(di, {}))
    del entries, day_tl
    gc.collect()


t0 = time.time()
files = sorted(glob.glob(os.path.join(FLOWDIR, "*.parquet")))
for f in files:
    y = os.path.basename(f).replace(".parquet", "")
    run_year(f)
    print(f"{y} {time.time()-t0:.0f}s", flush=True)

variants = {}
for k, v in stats.items():
    if v["n"] == 0:
        continue
    variants[k] = {"n": v["n"], "pnl": round(v["pnl"], 2),
                   "win_rate": round(100 * v["wins"] / v["n"], 1),
                   "avg": round(v["pnl"] / v["n"], 2), "worst": round(v["worst"], 2)}
out = {"started": pd.Timestamp.utcnow().isoformat(),
       "note": "exp385 artificial wings: naked strangle + premium-stop buyback (2x/3x, both/loser, comm/stress)",
       "variants": variants,
       "yearly_best": {k: {y: round(x, 2) for y, x in sorted(v.items())}
                        for k, v in yearly.items() if k.endswith("stop2_loser_stress")},
       "wall_s": round(time.time() - t0, 1)}
with open(OUT, "w") as fh:
    json.dump(out, fh)
print("DONE", f"{time.time()-t0:.0f}s", flush=True)
