"""exp222 GEX SERIES: Kaggle EOD chain (dudesurfin 2016-2023) -> daily GEX time-series.

Schema: per-day EOD quotes, [C_GAMMA]/[P_GAMMA] PROVIDED, [C_VOLUME]/[P_VOLUME],
[UNDERLYING_LAST] spot, no OI -> VOL-GEX (SqueezeMetrics convention:
GEX = sum(call_gamma x vol) - sum(put_gamma x vol), dollar-gamma per 1% move,
x100 x S^2 x 0.01). Causal: prev-day GEX state -> next-day gate.
kylegraupe 2020-22 (OI-based) overlap se validation pending.
"""
import os, sys, json, math
import pyarrow.parquet as pq

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "/tmp/gex/daily_gex.csv"
STAGED = os.path.join(REPO, "harness/data/exp222_daily_gex.csv")


def year_rows(path):
    f = pq.ParquetFile(path)
    cols = ["[QUOTE_DATE]", "[UNDERLYING_LAST]", "[C_GAMMA]", "[P_GAMMA]", "[C_VOLUME]", "[P_VOLUME]", "[DTE]"]
    for rg in range(f.num_row_groups):
        t = f.read_row_group(rg, columns=cols).to_pandas()
        yield t


def process_year(path, acc):
    for t in year_rows(path):
        t = t[(t["[DTE]"] <= 90)]
        for col in ("[C_GAMMA]", "[P_GAMMA]", "[C_VOLUME]", "[P_VOLUME]", "[UNDERLYING_LAST]"):
            t[col] = t[col].fillna(0)
        t = t[(t["[C_VOLUME]"] > 0) | (t["[P_VOLUME]"] > 0)]
        if t.empty:
            continue
        t = t.copy()
        t["_cgex"] = t["[C_GAMMA]"] * t["[C_VOLUME]"]
        t["_pgex"] = t["[P_GAMMA]"] * t["[P_VOLUME]"]
        for day, g in t.groupby("[QUOTE_DATE]"):
            spot = float(g["[UNDERLYING_LAST]"].iloc[0])
            cgex = g["_cgex"].sum() * 100 * spot * spot * 0.01
            pgex = g["_pgex"].sum() * 100 * spot * spot * 0.01
            acc[str(day)] = dict(net_gex=round(float(cgex - pgex), 0),
                                 call_vol=float(g["[C_VOLUME]"].sum()),
                                 put_vol=float(g["[P_VOLUME]"].sum()), spot=spot)


def main():
    acc = {}
    for y in range(2016, 2024):
        p = f"/tmp/gex/spy_eod_{y}.parquet"
        if not os.path.exists(p):
            print(f"MISSING {y} — skip", flush=True)
            continue
        process_year(p, acc)
        print(f"{y} done ({len(acc)} days cumulative)", flush=True)
    days = sorted(acc)
    with open(OUT, "w") as f:
        f.write("date,net_gex,regime,call_vol,put_vol,pc_ratio,spot\n")
        for d in days:
            r = acc[d]
            reg = "LONG" if r["net_gex"] > 0 else "SHORT"
            pcr = round(r["put_vol"] / max(r["call_vol"], 1), 3)
            f.write(f"{d},{r['net_gex']},{reg},{r['call_vol']:.0f},{r['put_vol']:.0f},{pcr},{r['spot']}\n")
    lng = sum(1 for d in days if acc[d]["net_gex"] > 0)
    print(f"SERIES: {len(days)} days {days[0]}..{days[-1]} | LONG {lng} / SHORT {len(days)-lng}", flush=True)
    json.dump(dict(days=len(days), first=days[0], last=days[-1],
                   long_pct=round(100 * lng / len(days), 1)),
              open("/tmp/gex/series_meta.json", "w"))
    import shutil
    shutil.copy(OUT, STAGED)
    print("staged:", STAGED, flush=True)


if __name__ == "__main__":
    main()
