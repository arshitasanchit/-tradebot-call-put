"""exp222 OI-VALIDATION: kylegraupe SPY EOD chain 2020-2022 -> independent GEX series.

Dataset turned out OI-ABSENT (header has no open-interest column; both Kaggle
vendors are VOL-mode) -> pivot: use as INDEPENDENT SECOND SOURCE to validate
the staged dudesurfin VOL-GEX series (harness/data/exp222_daily_gex.csv).

Same SqueezeMetrics convention as exp222h (DTE<=90, vol>0 rows, dollar gamma
per 1% move x100 x S^2 x 0.01, call - put). Output:
  /tmp/kylegex/daily_gex.csv   (worker-compatible: date,net_gex,...)
  /tmp/kylegex/validation.json (correlation vs staged over 2020-2022 overlap)
"""
import os, sys, json, csv, math
import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = "/tmp/kylegex/spy_2020_2022.csv"
OUT = "/tmp/kylegex/daily_gex.csv"
STAGED_OUT = os.path.join(REPO, "harness/data/exp222_klg_daily_gex.csv")
DUDES = os.path.join(REPO, "harness/data/exp222_daily_gex.csv")
VALJ = "/tmp/kylegex/validation.json"
STAGED_VAL = os.path.join(REPO, "harness/data/exp222_oi_validation.json")

COLS = ["[QUOTE_DATE]", "[UNDERLYING_LAST]", "[DTE]", "[C_GAMMA]", "[P_GAMMA]", "[C_VOLUME]", "[P_VOLUME]"]


def build_series():
    acc = {}
    for i, t in enumerate(pd.read_csv(SRC, usecols=COLS, chunksize=500_000, skipinitialspace=True)):
        t.columns = [c.strip() for c in t.columns]
        t = t[t["[DTE]"] <= 90]
        for c in COLS[1:]:
            t[c] = pd.to_numeric(t[c], errors="coerce").fillna(0)
        t = t[(t["[C_VOLUME]"] > 0) | (t["[P_VOLUME]"] > 0)]
        if t.empty:
            continue
        t = t.copy()
        t["_cg"] = t["[C_GAMMA]"] * t["[C_VOLUME]"]
        t["_pg"] = t["[P_GAMMA]"] * t["[P_VOLUME]"]
        for day, g in t.groupby("[QUOTE_DATE]"):
            spot = float(g["[UNDERLYING_LAST]"].iloc[0])
            cg = float(g["_cg"].sum()) * 100 * spot * spot * 0.01
            pg = float(g["_pg"].sum()) * 100 * spot * spot * 0.01
            acc[str(day)] = dict(net_gex=round(cg - pg, 0),
                                 call_vol=float(g["[C_VOLUME]"].sum()),
                                 put_vol=float(g["[P_VOLUME]"].sum()), spot=spot)
        if i % 2 == 0:
            print(f"chunk {i} cumulative {len(acc)} days", flush=True)
    days = sorted(acc)
    with open(OUT, "w") as f:
        f.write("date,net_gex,regime,call_vol,put_vol,pc_ratio,spot\n")
        for d in days:
            r = acc[d]
            reg = "LONG" if r["net_gex"] > 0 else "SHORT"
            pcr = round(r["put_vol"] / max(r["call_vol"], 1), 3)
            f.write(f"{d},{r['net_gex']},{reg},{r['call_vol']:.0f},{r['put_vol']:.0f},{pcr},{r['spot']}\n")
    lng = sum(1 for d in days if acc[d]["net_gex"] > 0)
    print(f"KLG-SERIES: {len(days)} days {days[0]}..{days[-1]} | LONG {lng} / SHORT {len(days)-lng}", flush=True)
    return acc


def validate(klg):
    st = {}
    with open(DUDES) as f:
        rd = csv.DictReader(f)
        for row in rd:
            st[row["date"]] = float(row["net_gex"])
    ov = sorted(set(klg) & set(st))
    a = [klg[d]["net_gex"] for d in ov]
    b = [st[d] for d in ov]
    n = len(ov)
    ma, mb = sum(a) / n, sum(b) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    va = math.sqrt(sum((x - ma) ** 2 for x in a))
    vb = math.sqrt(sum((y - mb) ** 2 for y in b))
    pear = cov / (va * vb) if va > 0 and vb > 0 else float("nan")
    ra = {v: r for r, v in enumerate(sorted(a))}
    rb = {v: r for r, v in enumerate(sorted(b))}
    aa = [ra[x] for x in a]
    bb = [rb[y] for y in b]
    ma2, mb2 = sum(aa) / n, sum(bb) / n
    cov2 = sum((x - ma2) * (y - mb2) for x, y in zip(aa, bb))
    va2 = math.sqrt(sum((x - ma2) ** 2 for x in aa))
    vb2 = math.sqrt(sum((y - mb2) ** 2 for y in bb))
    spear = cov2 / (va2 * vb2) if va2 > 0 and vb2 > 0 else float("nan")
    agree = sum(1 for x, y in zip(a, b) if (x > 0) == (y > 0))
    res = dict(overlap_days=n, first=ov[0], last=ov[-1],
               pearson=round(pear, 4), spearman=round(spear, 4),
               sign_agree_pct=round(100 * agree / n, 1),
               klg_long=sum(1 for x in a if x > 0), staged_long=sum(1 for y in b if y > 0))
    print("VALIDATION vs staged dudesurfin:", json.dumps(res), flush=True)
    return res


def main():
    force = "--force" in sys.argv
    if os.path.exists(OUT) and not force:
        acc = {}
        with open(OUT) as f:
            rd = csv.DictReader(f)
            for row in rd:
                acc[row["date"]] = dict(net_gex=float(row["net_gex"]))
        print("cached series:", len(acc), "days", flush=True)
    else:
        acc = build_series()
    res = validate(acc)
    json.dump(res, open(VALJ, "w"), indent=1)
    import shutil
    shutil.copy(OUT, STAGED_OUT)
    shutil.copy(VALJ, STAGED_VAL)
    print("staged:", STAGED_OUT, STAGED_VAL, flush=True)


if __name__ == "__main__":
    main()
