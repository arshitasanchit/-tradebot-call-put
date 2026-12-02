"""exp178 Stage-B — INV-B (Bollinger %B>1 boost 1.25) 10y verify.

Official passer: 23t +5678.58 dd -17.19 SAME (net +71.77 bada, dd same).
120 era163 chunks PAR=8, resume-safe. Era-split 2022-01-01.
Bake bar: 10y net bada + dd same/better.
"""
import os, re, sys, json, glob, time, subprocess
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAR = 8
JOBS = [p for p in sorted(glob.glob("/tmp/era163_*.csv")) if "bj" not in p]

WORKER = '''
import sys, os
sys.path.insert(0, %r)
sys.path.insert(0, os.path.join(%r, 'harness'))
from verify84b import bars, naive, fracs_for, EV_DAYS
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker
from official_stack import BASE, RX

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


class InvBRisk(AdaptiveRiskManager):
    def position_size(self, premium, balance=None):
        base = super().position_size(premium, balance=balance)
        if getattr(s, 'exp_inv_b', False):
            base = max(1, int(base * 1.25))
        return base


risk = InvBRisk(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
        adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
        after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
        vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
        chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
        dead_zone_mult=1.5, high_vol_mult=1.1,
        gas_ignite_mult=2.0, flash_sale_mult=2.0,
        monopoly_mult=1.0, ghost_mult=1.0, **RX)
broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
window, day, prev_day_close = [], None, None
trades, boosted = [], 0
for bar in bars:
    ts = naive(bar.timestamp)
    if day != ts.date():
        if window:
            prev_day_close = window[-1].close
        day = ts.date()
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
                trades.append(pnl)
    else:
        pf, nf = fracs_for(bar.timestamp)
        s.breadth_pos_frac = pf
        s.breadth_neg_frac = nf
        cl = [b.close for b in window[-20:]]
        if len(cl) >= 20:
            sma = sum(cl) / 20.0
            var = sum((c - sma) ** 2 for c in cl) / 20.0
            sd = var ** 0.5
            up, lo_ = sma + 2 * sd, sma - 2 * sd
            s.exp_inv_b = up > lo_ and cl[-1] > up
        else:
            s.exp_inv_b = False
        dd = s.entry_signal(window)
        if dd and risk.can_enter():
            if getattr(s, 'exp_inv_b', False):
                boosted += 1
            c2 = broker.pick_contract("BT", dd)
            qt = broker.get_option_premium(c2)
            qty = int(risk.position_size(qt.premium, balance=broker.balance))
            if qty > 0:
                broker.buy_option(c2, qty, qt.premium)
print("exp178invb: %%d trades net %%+.2f boosted %%d" %% (len(trades), sum(trades), boosted))
''' % (REPO, REPO)


def chunk_start(csv_path):
    with open(csv_path) as f:
        f.readline()
        return f.readline().split(",")[0][:10]


def run_invb(i, csv_path):
    bj = glob.glob("/tmp/era163_bj_%03d.json" % i)
    out = "/tmp/exp178_invb_%03d.json" % i
    if os.path.exists(out):
        return json.load(open(out))
    env = dict(os.environ, HARNESS_SPY_CSV=csv_path, HARNESS_BREADTH_JSON=bj[0] if bj else "")
    p = subprocess.run([sys.executable, "-c", WORKER], capture_output=True, text=True, env=env, cwd=REPO)
    m = re.search(r"exp178invb: (\d+) trades net ([+-][\d.]+) boosted (\d+)", p.stdout)
    if not m:
        if i == 0:
            print("WORKER-FAIL-SAMPLE:", p.stdout[-200:], p.stderr[-200:], flush=True)
        return None
    tr, net, bo = m.groups()
    r = dict(trades=int(tr), net=float(net), boosted=int(bo), start=chunk_start(csv_path))
    json.dump(r, open(out, "w"))
    return r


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
    bo = sum(r.get("boosted", 0) for r in rows)
    print(f"[{tag}] {len(rows)}/120 {tot_t}t net {tot_n:+.2f} pos {pos}/120 boosted {bo} "
          f"| era pre2022 {era['pre2022'][0]}t {era['pre2022'][1]:+.0f} / post2022 {era['post2022'][0]}t {era['post2022'][1]:+.0f}", flush=True)
    return dict(trades=tot_t, net=tot_n, pos=pos, era=era, boosted=bo)


t0 = time.time()
res, errs = [], []
with ThreadPoolExecutor(max_workers=PAR) as ex:
    futs = {ex.submit(run_invb, i, c): i for i, c in enumerate(JOBS)}
    for f in futs:
        i = futs[f]
        r = f.result()
        if r:
            res.append(r)
        else:
            errs.append(i)
print(f"INVB chunks done in {time.time()-t0:.0f}s, errors {len(errs)} {errs[:5]}", flush=True)

invb = summarize(res, "INV-B-125")
base = summarize([base_chunk(i) for i in range(len(JOBS))], "BASE")
json.dump(dict(invb=invb, base=base, errors=errs), open("/tmp/exp178_10y_results.json", "w"), indent=1)
print("STAGED /tmp/exp178_10y_results.json", flush=True)
print("EXP178 10Y VERIFY DONE", flush=True)
