"""exp188 Stage-C — DATA-UNLOCK buttons ka 10y verify (120 chunks, PAR=8, resume-safe).

Official window (58d) day-level external states ke liye andha hai (0-2 din) — 10y me
in states ke 92-350 din hain. Variants:
  VIX_chg_dn_block     (poison: 10y avg -62.22 win 19.4% n=350 -> pocket-block)
  DXY_gap_dn_boost1.5  (edge: +28.68 vs calm -9.50, n=484)
  VIX_chg_up_boost1.5  (edge: +81.16 vs calm +11.53, n=106)
  TNX_chg_up_boost1.5  (edge: +72.70 vs calm -3.50, n=92)
  GOLD_chg_up_boost1.5 (edge: +60.12 vs calm +1.78, n=72)
BASE = /tmp/micro172_* chunks (exp179 10y convention). Era-split 2022-01-01.
"""
import os, re, sys, json, glob, time, subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAR = 8
JOBS = [p for p in sorted(glob.glob("/tmp/era163_*.csv")) if "bj" not in p]
OUT = "/tmp/exp188"

A = json.load(open(f"{OUT}/stageA.json"))
SERIES = ["DXY", "OIL", "GOLD", "TNX", "VIX"]


def build_all_states():
    st = {}
    for s in SERIES:
        rows = json.load(open(f"{OUT}/{s}_10y.json"))
        prev_c, prev_day = None, None
        glo, ghi = A["factors"][s]["gap_lo"], A["factors"][s]["gap_hi"]
        flo, fhi = A["factors"][s]["chg_lo"], A["factors"][s]["chg_hi"]
        for t, o, h, l, c in rows:
            day = datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%d")
            if prev_c is not None and prev_c:
                st.setdefault(day, {})[s] = dict(
                    gap=("gap_dn" if o / prev_c - 1 <= -glo / 100 else "gap_up" if o / prev_c - 1 >= ghi / 100 else "calm"),
                    chg=("chg_dn" if c / prev_c - 1 <= -flo / 100 else "chg_up" if c / prev_c - 1 >= fhi / 100 else "calm"))
            prev_c, prev_day = c, day
    return st


ALL_STATES = build_all_states()
json.dump(ALL_STATES, open(f"{OUT}/all_states.json", "w"))


def make_worker(variant, states_file=None):
    factor, bucket, mode = variant.split("_", 1)[0], None, None
    parts = variant.split("_")
    factor = parts[0]
    bucket = "_".join(parts[1:-1])
    mode = parts[-1]
    sf = states_file or f"{OUT}/all_states.json"
    return '''
import sys, os, json
sys.path.insert(0, %r)
sys.path.insert(0, os.path.join(%r, 'harness'))
from verify84b import bars, naive, fracs_for, EV_DAYS
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker
from official_stack import BASE, RX

VARIANT = %r
FACTOR, BUCKET, MODE = %r, %r, %r
ALL_STATES = json.load(open(%r))

d = dict(trend_adx_min=20.0, trend_require_macd=True, skip_first_bar=True,
         tp_pct=9.0, time_stop_bars=18, rsi_block_hi=75.0, rsi_block_lo=25.0,
         block_sweep_fades=True, event_days=EV_DAYS,
         dead_zone_vap=0.15, high_vol_range_pct=0.011, round_dist_atr=0.5,
         stop_loss_pct=27.0, block_call_after=13.5, min_truth_score=3,
         gamma_expiry_weekdays=(4,), tight_cross_sep=0.092,
         gas_box_th=3.434, ignite_vol_th=1.235, gap_dn_boost_th=-4.567,
         crowd_rush_th=1.386, flash_th=1.986, monop_th=0.0,
         ghost_vol_th=0.8, ghost_rng_th=1.2,
         entry_vol_dead_zone=(0.8, 1.0), entry_gap_dip_zone=(-0.5, -0.2))
cfg = SmartExitConfig(**{**d, **BASE})
s = SmartExitStrategy(cfg)


def match(day):
    v = ALL_STATES.get(day, {}).get(FACTOR)
    return bool(v) and v.get("gap") == BUCKET if BUCKET.startswith("gap") else bool(v) and v.get("chg") == BUCKET


class VRisk(AdaptiveRiskManager):
    day_tag = None

    def position_size(self, premium, balance=None):
        base = super().position_size(premium, balance=balance)
        if MODE == "boost1.5" and self.day_tag and match(self.day_tag):
            return max(1, int(base * 1.5))
        return base

    def can_enter(self):
        if MODE == "block" and self.day_tag and match(self.day_tag):
            return False
        return super().can_enter()


risk = VRisk(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
        adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
        after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
        vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=1.0,
        chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
        dead_zone_mult=1.5, high_vol_mult=1.1,
        gas_ignite_mult=2.0, flash_sale_mult=2.0,
        monopoly_mult=1.0, ghost_mult=1.0, **RX)
broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
window, day = [], None
trades, boosted = [], 0
peak, equity, max_dd = 10000.0, 10000.0, 0.0
for bar in bars:
    ts = naive(bar.timestamp)
    if day != ts.date():
        day = ts.date()
        risk.day_tag = day.strftime("%%Y-%%m-%%d")
        risk.reset_day()
    window.append(bar)
    broker.feed_bars(window)
    pos = broker.open_position()
    if pos:
        q = broker.get_option_premium(pos.contract)
        reason = s.should_exit(pos, window, q.premium)
        if reason:
            res = broker.sell_option(pos.contract, pos.qty)
            if res.filled:
                pnl = (res.premium - pos.entry_premium) * 100 * res.qty
                risk.record_trade_close(pnl)
                equity += pnl
                peak = max(peak, equity)
                max_dd = min(max_dd, (equity - peak) / peak * 100)
                trades.append(pnl)
    else:
        pf, nf = fracs_for(bar.timestamp)
        s.breadth_pos_frac = pf
        s.breadth_neg_frac = nf
        dd = s.entry_signal(window)
        if dd and risk.can_enter():
            c2 = broker.pick_contract("BT", dd)
            qt = broker.get_option_premium(c2)
            qty = int(risk.position_size(qt.premium, balance=broker.balance))
            if qty > 0 and broker.buy_option(c2, qty, qt.premium).filled:
                if s.flash_sale or s.monopoly:
                    boosted += 1
print("exp188c: %%d trades net %%+.2f dd %%.2f boosted %%d" %% (len(trades), sum(trades), max_dd * 100, boosted))
''' % (REPO, REPO, variant, factor, bucket, mode, sf)


def chunk_start(csv_path):
    with open(csv_path) as f:
        f.readline()
        return f.readline().split(",")[0][:10]


def base_chunk(i):
    try:
        t = json.load(open("/tmp/micro172_%03d.json" % i))
        return dict(trades=len(t), net=sum(x["pnl"] for x in t), start=t[0]["entry_ts"][:10])
    except Exception:
        return None


def summarize(rows, tag):
    rows = [r for r in rows if r]
    tot_t = sum(r["trades"] for r in rows)
    tot_n = sum(r["net"] for r in rows)
    pos = sum(1 for r in rows if r["net"] > 0)
    era = {"pre2022": [0, 0.0], "post2022": [0, 0.0]}
    for r in rows:
        k = "pre2022" if r["start"] < "2022-01-01" else "post2022"
        era[k][0] += r["trades"]
        era[k][1] += r["net"]
    print(f"[{tag}] {len(rows)}/120 {tot_t}t net {tot_n:+.2f} pos {pos}/120 "
          f"| era pre2022 {era['pre2022'][0]}t {era['pre2022'][1]:+.0f} / post2022 {era['post2022'][0]}t {era['post2022'][1]:+.0f}", flush=True)
    return dict(trades=tot_t, net=tot_n, pos=pos, era=era)


def run_variant(variant, states_file=None):
    WORKER = make_worker(variant, states_file)

    def run_chunk(i, csv_path):
        out = f"/tmp/exp188_c_{variant}_%03d.json" % i
        if os.path.exists(out):
            return json.load(open(out))
        bj = glob.glob("/tmp/era163_bj_%03d.json" % i)
        env = dict(os.environ, HARNESS_SPY_CSV=csv_path, HARNESS_BREADTH_JSON=bj[0] if bj else "")
        p = subprocess.run([sys.executable, "-c", WORKER], capture_output=True, text=True, env=env, cwd=REPO)
        m = re.search(r"exp188c: (\d+) trades net ([+-][\d.]+) dd (-?[\d.]+) boosted (\d+)", p.stdout)
        if not m:
            if i == 0:
                print("WORKER-FAIL-SAMPLE:", p.stdout[-200:], p.stderr[-200:], flush=True)
            return None
        tr, net, dd, bo = m.groups()
        r = dict(trades=int(tr), net=float(net), dd=float(dd), boosted=int(bo), start=chunk_start(csv_path))
        json.dump(r, open(out, "w"))
        return r

    t0 = time.time()
    res, errs = [], []
    with ThreadPoolExecutor(max_workers=PAR) as ex:
        futs = {ex.submit(run_chunk, i, c): i for i, c in enumerate(JOBS)}
        for f in futs:
            i = futs[f]
            r = f.result()
            if r:
                res.append(r)
            else:
                errs.append(i)
    print(f"[{variant}] chunks done in {time.time()-t0:.0f}s errors {len(errs)} {errs[:5]}", flush=True)
    rm = summarize(res, variant)
    worst_dd = min((r["dd"] for r in res), default=0.0)
    out = dict(variant=variant, rm=rm, worst_chunk_dd=worst_dd, errors=errs)
    json.dump(out, open(f"{OUT}/stageC_{variant}.json", "w"), indent=1)
    return out


if __name__ == "__main__":
    VARIANTS = ["VIX_chg_dn_block", "DXY_gap_dn_boost1.5", "VIX_chg_up_boost1.5",
                "TNX_chg_up_boost1.5", "GOLD_chg_up_boost1.5"]
    base = summarize([base_chunk(i) for i in range(len(JOBS))], "BASE")
    for v in VARIANTS:
        run_variant(v)
    print("EXP188 10Y DONE", flush=True)
