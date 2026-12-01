"""AUDIT 4Y — saare BAKES ka 4y chunk-audit (stack-minus-one, exp103-style).

Har active mult/threshold-bake ko OFF karke 10-chunk parallel 4y audit
chalata hai; baseline + har variant ka chunk-sum nikalke CONTRIBUTION
ranking deta hai (delta = baseline_net - variant_net; bada delta = bake
zyada keemti). Kisi bake ka delta <= 0 ya negative chunks zyada = un-bake
candidate.

HONEST SCOPE: sirf mult/threshold-type bakes (riskx/fx se cleanly off hone
wale). Structural/confluence rules (exp1-100 ke kachche filters) ka
"off-value" ambiguous hai — ye audit unhe cover NAHI karta.

Usage:
    python harness/audit4y.py                 # baseline + saare variants
    python harness/audit4y.py --only doji     # subset
"""
import os
import re
import csv
import json
import argparse
import subprocess
import sys
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- VARIANTS: (name, risk_over, fx_over) — off values disabled-defaults
# se (config.example.yaml / verify84b defaults). mult off = 1.0.
VARIANTS = [
    ("no_round_near",  {"round_near_mult": 1.0}, {}),
    ("no_secret",      {"secret_mult": 1.0}, {}),
    ("no_bullseye",    {"bullseye_mult": 1.0}, {}),
    ("no_doji_boost",  {"doji_mult": 1.0}, {}),
    ("no_nocsd_boost", {"no_csd_mult": 1.0}, {}),
    ("no_crook_up",    {"crook_up_mult": 1.0}, {}),
    ("no_operator",    {"operator_mult": 1.0}, {}),
    ("no_gamma_expiry", {"gamma_expiry_mult": 1.0}, {}),
    ("no_delta_fade",  {"delta_fade_mult": 1.0}, {}),
    ("no_va_breakout", {"va_breakout_mult": 1.0}, {}),
    ("no_tight_cross", {"tight_cross_mult": 1.0}, {}),
    ("no_crowd_rush",  {"crowd_rush_mult": 1.0}, {}),
    ("no_gap_dn",      {"gap_dn_mult": 1.0}, {}),
    ("no_gas_ignite",  {"gas_ignite_mult": 1.0}, {}),
    ("no_flash_sale",  {"flash_sale_mult": 1.0}, {"flash_th": 0.0}),
    ("no_doji_FULL",   {"doji_mult": 1.0}, {"doji_body_frac": 0.0}),
    ("no_nocsd_FULL",  {"no_csd_mult": 1.0}, {"csd_lookback": 0}),
    ("no_gas_box",     {}, {"gas_box_th": 0.0}),
    ("no_ignite_vol",  {}, {"ignite_vol_th": 0.0}),
]

# PHASE 2 — risk-manager baked mults (exp1-90 era), off = 1.0
VARIANTS2 = [
    ("no_after_loss",   {"after_loss_mult": 1.0}, {}),
    ("no_event_day",    {"event_day_mult": 1.0}, {}),
    ("no_vol_rising",   {"vol_rising_mult": 1.0}, {}),
    ("no_vol_dry",      {"vol_dry_mult": 1.0}, {}),
    ("no_or_break",     {"or_break_mult": 1.0}, {}),
    ("no_range_middle", {"range_middle_mult": 1.0}, {}),
    ("no_chop",         {"chop_mult": 1.0}, {}),
    ("no_bos",          {"bos_mult": 1.0}, {}),
    ("no_breadth_str",  {"breadth_strong_mult": 1.0}, {}),
    ("no_dead_zone",    {"dead_zone_mult": 1.0}, {}),
    ("no_high_vol",     {"high_vol_mult": 1.0}, {}),
    ("no_min_truth",    {}, {"min_truth_score": 0}),
    ("no_bullseye_full", {"bullseye_mult": 1.0}, {"bullseye_th": 0.3}),
]


def load_days(path):
    days = {}
    with open(path) as f:
        rdr = csv.reader(f)
        header = next(rdr)
        for row in rdr:
            ts = datetime.fromisoformat(row[0])
            days.setdefault(ts.date().isoformat(), []).append(row)
    return header, days


RXRE = re.compile(r"([\w]+): (\d+) trades net ([+-][\d.]+) win% ([\d.]+) dd (-?[\d.]+) boosted (\d+)")


def run_one(label, chunk_csv, breadth_json):
    env = dict(os.environ, HARNESS_SPY_CSV=chunk_csv,
               HARNESS_BREADTH_JSON=breadth_json)
    p = subprocess.run([sys.executable, os.path.join(REPO, "harness", "variant_run.py")],
                       capture_output=True, text=True, env=env, cwd=REPO,
                       timeout=900)
    m = RXRE.search(p.stdout)
    if not m:
        return None
    tr, net, wr, dd, boost = m.groups()
    return dict(trades=int(tr), net=float(net), wr=float(wr), dd=float(dd))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="/tmp/spy_4y_5m.csv")
    ap.add_argument("--json", default="/tmp/breadth_4y.json")
    ap.add_argument("--chunks", type=int, default=10)
    ap.add_argument("--parallel", type=int, default=5)
    ap.add_argument("--only", default="")
    ap.add_argument("--phase2", action="store_true",
                    help="risk-manager mults (exp1-90 era) bhi audit karo")
    ap.add_argument("--batch", default="",
                    help="A = exp1-25 era core bakes, B = risk-manager mults, '' = sab")
    args = ap.parse_args()

    if not (os.path.exists(args.csv) and os.path.exists(args.json)):
        sys.exit("4y data missing — pehle: ALPACA_KEY_ID=... ALPACA_SECRET_KEY=... "
                 "python harness/setup_data.py --fetch --days 1460")

    header, days = load_days(args.csv)
    dl = sorted(days)
    n = args.chunks
    per = (len(dl) + n - 1) // n
    chunk_files = []
    for i in range(n):
        cd = dl[i * per:(i + 1) * per]
        path = f"/tmp/A4Y_{i+1:02d}.csv"
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            for d in cd:
                w.writerows(days[d])
        chunk_files.append(path)
    print(f"4y: {len(dl)} days -> {n} chunk files ready | {args.parallel} workers", flush=True)

    variants = [("BASELINE", {}, {})]
    ALLV = list(VARIANTS) + list(VARIANTS2)
    if args.batch == "A":
        pool = [v for v in ALLV if v[0] in (
            "no_flash_sale", "no_round_near", "no_secret", "no_bullseye",
            "no_gas_box", "no_ignite_vol", "no_gas_ignite",
            "no_crowd_rush", "no_gap_dn", "no_or_break")]
    elif args.batch == "B":
        pool = list(VARIANTS2)
    else:
        pool = list(VARIANTS) + (list(VARIANTS2) if args.phase2 else [])
    variants += [v for v in pool
                 if not args.only or args.only.lower() in v[0].lower()]

    jobs = []
    for name, r_over, f_over in variants:
        for i, cf in enumerate(chunk_files):
            jobs.append((name, i, r_over, f_over, cf))

    agg = {}
    with ThreadPoolExecutor(max_workers=args.parallel) as ex:
        futs = {}
        for name, i, r_over, f_over, cf in jobs:
            env_extra = dict(RISKX_JSON=json.dumps(r_over),
                             FX_JSON=json.dumps(f_over), VLABEL=name)
            futs[ex.submit(run_one_env, cf, args.json, env_extra)] = (name, i)
        done = 0
        for fut in list(futs):
            name, i = futs[fut]
            try:
                r = fut.result()
            except Exception as e:
                r = None
                print(f"  !! {name} chunk{i+1}: EXC {type(e).__name__}: {e}", flush=True)
            done += 1
            # har result pe visible proof (step-by-step rule)
            rtxt = "None" if r is None else "net %+.2f" % r["net"]
            with open("/tmp/A4Y_progress.txt", "a") as pf:
                pf.write("%d/%d %s chunk%d -> %s\n" % (done, len(jobs), name, i + 1, rtxt))
            if done % 20 == 0:
                print(f"  ...{done}/{len(jobs)} runs done", flush=True)
            if r is None:
                print(f"  !! {name} chunk{i+1}: PARSE/CRASH", flush=True)
                continue
            a = agg.setdefault(name, dict(trades=0, net=0.0, wins=0, worst_dd=0.0, chunks=0))
            a["trades"] += r["trades"]
            a["net"] += r["net"]
            a["wins"] += round(r["trades"] * r["wr"] / 100)
            a["worst_dd"] = min(a["worst_dd"], r["dd"])
            a["chunks"] += 1

    base = agg.get("BASELINE")
    if not base:
        sys.exit("BASELINE parse fail — kya hua dekho")
    print("\n=== 4Y STACK-MINUS-ONE RANKING (delta = baseline - variant; bada = bake keemti) ===")
    rows = []
    for name, a in agg.items():
        if name == "BASELINE":
            continue
        wr = 100 * a["wins"] / max(a["trades"], 1)
        rows.append((name, a, wr))
    rows.sort(key=lambda x: base["net"] - x[1]["net"], reverse=True)
    print(f"BASELINE: {base['trades']} trades net {base['net']:+.2f} "
          f"WR {100*base['wins']/max(base['trades'],1):.1f}% worst-chunk-dd {base['worst_dd']}")
    for name, a, wr in rows:
        delta = base["net"] - a["net"]
        verdict = "KEEP (contributes)" if delta > 0 else "UN-BAKE CANDIDATE (delta<=0)"
        print(f"{name:16s}: {a['trades']:4d} trades net {a['net']:+9.2f} WR {wr:4.1f}% "
              f"delta {delta:+9.2f} dd {a['worst_dd']:8.2f} chunks {a['chunks']}/10 -> {verdict}")
    out = "/tmp/A4Y_audit.json"
    with open(out, "w") as f:
        json.dump({"baseline": base, "variants": {k: v for k, v in agg.items() if k != "BASELINE"}}, f, indent=2)
    print(f"detail -> {out}")


def run_one_env(chunk_csv, breadth_json, env_extra):
    env = dict(os.environ, HARNESS_SPY_CSV=chunk_csv,
               HARNESS_BREADTH_JSON=breadth_json, **env_extra)
    p = subprocess.run([sys.executable, os.path.join(REPO, "harness", "variant_run.py")],
                       capture_output=True, text=True, env=env, cwd=REPO,
                       timeout=900)
    m = RXRE.search(p.stdout)
    if not m:
        return None
    _lbl, tr, net, wr, dd, boost = m.groups()  # 6 groups (label + 5)
    return dict(trades=int(tr), net=float(net), wr=float(wr), dd=float(dd))


if __name__ == "__main__":
    main()
