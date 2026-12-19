"""exp189 BATCH ROUND — teeno streams (seekh A-to-Z, cause-ka-cause, watchlist) ek saath.

Part-B (divergence root-cause): official + 10y me prev-crash blocked days pe
  baseline trades ka PnL profile — divergence ka asli reason quantify.
Part-C (watchlist batch): W1 loss-cooldown 6/12, W2 POSTLOSS-BOOST (consec 1.25/1.5),
  W3 P12 pockets official, W4 IBD Distribution-Day gate (block), W5 FTD boost.
Part-A (10y re-verify): gate-bakes ka leave-one-out (10 variants) + era-carrier table.

Sab 120-chunk PAR=8 resume-safe (/tmp/exp189/*_%03d.json). Baseline EXACT gate.
"""
import os, sys, json, glob, time, re, subprocess
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAR = 8
OUT = "/tmp/exp189"
os.makedirs(OUT, exist_ok=True)
JOBS = [p for p in sorted(glob.glob("/tmp/era163_*.csv")) if "bj" not in p]

WORKER = r'''
import sys, os, json, math, gzip, csv
sys.path.insert(0, %(repo)r)
sys.path.insert(0, os.path.join(%(repo)r, 'harness'))
from verify84b import bars, naive, fracs_for, EV_DAYS, load_vix_spikes
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.strategy import Direction
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker
from official_stack import BASE, RX

OV = json.loads(os.environ.get("EXP189_OVERRIDES", "{}"))

# exp320 BAKE #53: FRED VIX prev-day close map (causal — sirf kal ka close aaj use hota)
import csv as _csv
_season_vix = {}
with open(os.path.join(%(repo)r, 'harness', 'data', 'fred_vixcls.csv')) as _f:
    _f.readline()
    for _line in _f:
        _p = _line.strip().split(',')
        if len(_p) >= 2 and _p[0][:4].isdigit() and _p[1].strip():
            try: _season_vix[_p[0]] = float(_p[1])
            except ValueError: pass

d = dict(trend_adx_min=20.0, trend_require_macd=True, skip_first_bar=True,
         tp_pct=9.0, time_stop_bars=18, time_stop_min_gain_pct=3.5, rsi_block_hi=75.0, rsi_block_lo=25.0,
         block_sweep_fades=True, event_days=EV_DAYS,
         dead_zone_vap=0.15, high_vol_range_pct=0.009, round_dist_atr=0.5,
         season_veto_th=20.0, season_veto_months=(7, 10), season_veto_post_only=True,
         stop_loss_pct=27.0, block_call_after=13.5, min_truth_score=3,
         gamma_expiry_weekdays=(), tight_cross_sep=0.092,
         gas_box_th=3.434, ignite_vol_th=1.235, gap_dn_boost_th=-4.567,
         crowd_rush_th=1.386, flash_th=1.986, monop_th=0.0,
         ghost_vol_th=0.8, ghost_rng_th=1.2,
         entry_vol_dead_zone=(0.8, 1.0), entry_gap_dip_zone=(-0.5, -0.2))
for k, v in OV.get("fx", {}).items():
    d[k] = v
import gzip as _gzip
import bisect as _bisect
_vix_chg = {}
with _gzip.open(os.path.join(%(repo)r, 'harness', 'data', 'vix_10y_chg.json.gz')) as _f:
    _vix_chg = json.loads(_f.read().decode())
_vc_dates = sorted(_vix_chg)

d['season_vix_close'] = _season_vix

# exp331: SPY options-chain day features (prev-day EOD use, causal). Source: sks-options-dataset-hist (MIT), 30-DTE ATM IV, P/C OI, GEX, 0DTE volume share
_optf = {}
with _gzip.open(os.path.join(%(repo)r, 'harness', 'data', 'spy_opt_feats.json.gz')) as _f:
    _optf = json.loads(_f.read().decode())
_of_dates = sorted(_optf)

# exp350: index vol-family daily closes 10y (keyless Yahoo chart API: VIX, VIX3M, VVIX, SKEW, SPY).
# Prevl-day causal use. ts_ratio = VIX/VIX3M (term structure, invert means stress); vvol_ratio = VVIX/VIX (vol of vol); skew = CBOE SKEW.
_yff = {}
with _gzip.open(os.path.join(%(repo)r, 'harness', 'data', 'yf_vol_family_10y.json.gz')) as _f:
    _yff = json.loads(_f.read().decode())
_yf_dates = sorted(_yff)

# exp339: real-premium model (default-off). prem_model='real' -> entry premium + position
# marks from REAL ATM 0DTE premium curve (haochen111/LiveOption-Sample 346 days):
# ATM prem = g(m_left) * strad30_prev * S ; marks = full BS(S, K=entry-spot, T, sigma_eff)
PREM_MODEL = str(OV.get("prem_model", ""))
PREM_SLIP = float(OV.get("prem_slip", 0.0))  # exp344: spread/slippage $ per side (entry pays +s/2 ask, exit gets -s/2 bid)
PREM_SIG_SCALE = float(OV.get("prem_sig_scale", 1.0))  # exp344: sigma_eff sensitivity attack (model fragility check)
PREM_STRAD1 = float(OV.get("prem_strad1", 0.0))  # exp345b: honest lens - real 1-DTE ATM straddle (optionsDX EOD) replaces strad30 scale; 1.0 = median-anchored
EXIT_IMPL_K = float(OV.get("exit_implied", 0.0))  # exp348: 0=off; k = force-exit winner jab |day move| >= k * strad1_prev (real implied move, optionsDX)
ATR_SIZE_ON = float(OV.get("atr_size", 0.0))  # exp348: 0=off; 1 = Varsity ATR-inverse sizing (qty mult = clamp(atr252/atr14, 0.6, 1.5))
PREM_CURVE = {}
if PREM_MODEL == "real":
    with open(os.path.join(%(repo)r, 'harness', 'data', 'spy_prem_curve.json')) as _pcf:
        PREM_CURVE = json.loads(_pcf.read())["g"]

_ODX = {}
_ODX_DATES = []
_ODX_MED_RATIO = 0.281  # median(strad1/strad30) over 1995 common days 2016-2023
if (PREM_STRAD1 > 0 and PREM_MODEL == "real") or EXIT_IMPL_K > 0:
    with _gzip.open(os.path.join(%(repo)r, 'harness', 'data', 'spy_odx_eod_feats.json.gz')) as _oxf:
        _ODX = json.loads(_oxf.read().decode())
    _ODX_DATES = sorted(_ODX)

def _prem_g(m):
    _mi = max(1, min(390, int(m)))
    return PREM_CURVE.get(str(_mi), 0.0604)

def _optf_strad_prev(day):
    _oi = _bisect.bisect_left(_of_dates, day) - 1
    _of = _optf[_of_dates[_oi]] if _oi >= 0 else None
    if _of is None or not _of.get("strad"):
        return None
    return _of["strad"] / 100.0

def _odx_strad1_prev(day):
    _xi = _bisect.bisect_left(_ODX_DATES, day) - 1
    if _xi < 0:
        return None
    return _ODX[_ODX_DATES[_xi]].get("strad1")

def _prem_atm(S, m, day):
    if not PREM_CURVE or S <= 0:
        return 1.0
    if PREM_STRAD1 > 0:
        _s1 = _odx_strad1_prev(day)
        if _s1 is None or _s1 <= 0:
            _s30fb = _optf_strad_prev(day)
            if _s30fb is None:
                return 1.0
            _s1 = _s30fb * _ODX_MED_RATIO
        return max(0.05, _prem_g(m) * (_s1 / _ODX_MED_RATIO) * S * PREM_STRAD1)
    _st = _optf_strad_prev(day)
    if _st is None:
        return 1.0
    return max(0.05, _prem_g(m) * _st * S)

def _bs_prem(S, K, T, sig, is_call):
    if T <= 0 or sig <= 0:
        return max(0.0, (S - K) if is_call else (K - S))
    _sq = sig * T ** 0.5
    _d1 = (math.log(S / K) + 0.5 * sig * sig * T) / _sq
    _d2 = _d1 - _sq
    if is_call:
        return max(0.0, S * 0.5 * (1.0 + math.erf(_d1 / 1.4142135623730951)) - K * 0.5 * (1.0 + math.erf(_d2 / 1.4142135623730951)))
    return max(0.0, K * 0.5 * (1.0 + math.erf(-_d2 / 1.4142135623730951)) - S * 0.5 * (1.0 + math.erf(-_d1 / 1.4142135623730951)))

cfg = SmartExitConfig(**{**d, **BASE})
s = SmartExitStrategy(cfg)


class P12(SmartExitStrategy):
    def entry_signal(self, bars):
        dd = super().entry_signal(bars)
        if dd is None:
            return dd
        closed = bars[:-1]
        if len(closed) < 4:
            return dd
        l3 = (closed[-1].close / closed[-4].close - 1.0) * 10000
        vols = [b.volume for b in closed[-13:-1]]
        vr = closed[-1].volume / (sum(vols) / len(vols)) if vols and sum(vols) else 0.0
        bp = getattr(self, "breadth_pos_frac", 0.5) or 0.5
        vd = 0.8 <= vr < 1.0
        if vd and l3 < -15 and OV.get("pocket_mode") in ("p1", "p12"):
            return None
        if vd and 0.5 <= bp < 0.65 and OV.get("pocket_mode") in ("p2", "p12"):
            return None
        return dd


if OV.get("pocket_mode"):
    s = P12(cfg)
# exp222 B5: RSI-lo oversold block = anti-selection mirror #8 (rsi_lo=0 10y
# +3,710 — 178 blocked PUT falling-knife winners kaate gaye). S2 = same
# strategy rsi_block_lo=0 ke saath — oversold-blocked entries RECOVER karne
# ke liye (soft-size ya trailing-K causal detector se gated). Default off.
RSILO_ADAPT = bool(OV.get("rsilo_adapt", False))
RSILO_ADAPT_K = int(OV.get("rsilo_adapt_k", 3))
RSILO_SOFT = float(OV.get("rsilo_soft", 1.0))
RSILO_SOFT_ON = "rsilo_soft" in OV
RSILO_GATE = str(OV.get("rsilo_gate", ""))
_rsilo_sl_raw = OV.get("rsilo_sl")
RSILO_SL = float(_rsilo_sl_raw) if _rsilo_sl_raw else None
_rsilo_tp_raw = OV.get("rsilo_tp")
RSILO_TP = float(_rsilo_tp_raw) if _rsilo_tp_raw else None
RSILO_ON = RSILO_ADAPT or RSILO_SOFT_ON or bool(RSILO_GATE)
LATEUP_SIZE = float(OV.get("lateup_size", 1.0))
LATEUP_BLOCK = bool(OV.get("lateup_block", False))  # was BAKE default-ON; exp352 UN-BAKED: honest strad1-lens LOO -204,699.65 (syn LOO +204,699.65 hurt, 4127t; base honest +1,082,496.86). Re-enable: {"lateup_block": true}
LOG_REJECT = bool(OV.get("log_reject", False))
OPEN20_BLOCK = bool(OV.get("open20_block", False))  # BAKE #40 was True default-ON; exp345c UN-BAKED: honest-lens LOO -9,999 (syn -618, official 0 triggers). Re-enable: {"open20_block": true}
OPEN20_SIZE = float(OV.get("open20_size", 1.0))
DOW_BLOCK = str(OV.get("dow_block", ""))  # exp345b (YouTube seekh): ''|'mon'|'fri'|'mon_fri' — block NEW entries un weekdays pe
LUNCH_BLOCK = bool(OV.get("lunch_block", False))  # exp345b: no NEW entries 12:00-13:30 ET (_hm 960-1050) — lunch-chop seekh
WM_BLOCK = bool(OV.get("wmorning_block", True))
WM_SIZE = float(OV.get("wmorning_size", 1.0))
CRASHFADE_BLOCK = bool(OV.get("crashfade_block", True))
CRASHFADE_SIZE = float(OV.get("crashfade_size", 1.0))
UPGAP_BLOCK = bool(OV.get("upgap_block", True))
UPGAP_SIZE = float(OV.get("upgap_size", 1.0))
ANDHA_BLOCK = bool(OV.get("andha_block", False))
ANDHA_SIZE = float(OV.get("andha_size", 1.0))
VIXBAND_SIZE = OV.get("vix_band_size") or None  # exp325
DAILY_STOP_PNL = float(OV.get("daily_stop_pnl", 0.0))  # exp326 BAKE #56 was -175 default-ON; exp342 UN-BAKED: honest lenses MAHA-flip (real -466,980.79, real+intrinsic -77,268.05 — daily-stop rebound-gamma dinon ko block karta tha, DD bhi worse). Re-enable: {"daily_stop_pnl": -175.0}
STREAK_SIZE_TH = int(OV.get("streak_size_th", 0))  # exp326: lagatar N losses
STREAK_SIZE_MULT = float(OV.get("streak_size_mult", 0.5))
NR7_BOOST = float(OV.get("nr7_boost", 1.0))  # exp346 BAKE #58 was 1.5 default-ON; exp353 UN-BAKED: honest strad1-lens LOO +34,194.10 FLIP (syn +152 was sim-inflation; exp346 RI/slip/sig lenses ne miss kiya, strad1 pakda). Re-enable: {"nr7_boost": 1.5}
NR7_VIX = float(OV.get("nr7_vix", 0.0))  # exp346: 0=off; nr7 boost sirf jab prior-day FRED VIX close > X (REFUTED: gain calm-VIX me hai, gate ulta karta hai -420)
NR7_SIDE = str(OV.get("nr7_side", ""))  # exp346: ''|'call'|'put' — boost ek side tak seemit
INSIDE_BOOST = float(OV.get("inside_boost", 1.0))  # exp346: prev closed day inside-bar (high<prev high, low>prev low)
WINSTREAK_TH = int(OV.get("winstreak_th", 0))  # exp346: lagatar N wins -> size-UP (anti-martingale seekh); 0=off
WINSTREAK_MULT = float(OV.get("winstreak_mult", 1.0))
REGIME_VETO_MODE = str(OV.get("regime_veto_mode", ""))  # exp327: ''|'contract'|'inside' (trend/chop filter)
REGIME_CT = float(OV.get("regime_ct", 0.75))  # yesterday range < CT*avg5 -> chop flag
REGIME_ET = float(OV.get("regime_et", 1.25))  # yesterday range > ET*avg5 -> trend flag
REGIME_BOOST_MULT = float(OV.get("regime_boost_mult", 0.0))  # 0=off; qty mult on regime-flag days
REGIME_BOOST_ON = str(OV.get("regime_boost_on", "trend"))  # 'trend'|'chop'|'inside': kis flag din pe boost
VIX_SPIKE_MIN = float(OV.get("vix_spike_min", 0.0))  # exp328: enter only when prior-day VIX pct-change >= X (buy fear)
GAP_MODE = str(OV.get("gap_mode", ""))  # exp328: 'down' | 'down30' — gap-down opens only
ORB_GATE = str(OV.get("orb_gate", ""))  # exp329: ''|'dir'|'break' — IG seekh: opening range din ka tone set karti hai
ORB_GATE_BARS = int(OV.get("orb_gate_bars", 3))  # 3 x 5m = 15-min opening range
GF_ON = bool(OV.get("gf_on", False))  # exp330: gap-fill fade entry — gap-down day pe price prev-day close ke upar cross kare = CALL
GF_MIN_GAP = float(OV.get("gf_min_gap", 0.3))  # minimum gap-down (pct) qualifying
GF_MAX = int(OV.get("gf_max", 1))  # max gap-fill entries per day
IVP_MIN = float(OV.get("ivp_min", 0.0))  # exp331: enter only when prev-day 30-DTE ATM IV percentile >= X
IVP_MAX = float(OV.get("ivp_max", 0.0))  # exp331: enter only when prev-day IV percentile <= X
GEX_SIGN = str(OV.get("gex_sign", ""))  # exp331: 'pos'|'neg' — prev-day GEX regime gate (dealer long/short gamma)
D0S_MIN = float(OV.get("d0s_min", 0.0))  # exp331: min prev-day 0DTE volume share
WALL_CALLROOM = float(OV.get("wall_callroom", 0.0))  # exp332: block CALL when prev-day call-OI wall closer than X pct
WALL_PUTROOM = float(OV.get("wall_putroom", 0.0))  # exp332 BAKE #57 was 0.75 default-ON; exp341 UN-BAKED: honest lenses me flip — real+intrinsic -287.17, real-marks 0.00, sirf synthetic +176.55 (fiction lens). Re-enable: {"wall_putroom": 0.75}
WALL_PIN = float(OV.get("wall_pin", 0.0))  # exp332: block all entries when either wall within X pct of prev close (pin risk)
EM0_MIN = float(OV.get("em0_min", 0.0))  # exp332: enter only when prev-day 0DTE ATM straddle (implied move pct) >= X
WALLBREAK = str(OV.get("wallbreak", ""))  # exp333: 'withbreak' (open>call-wall -> calls only; open<put-wall -> puts only) | 'againstbreak' (ulta)
WB_SIDE = str(OV.get("wb_side", ""))  # exp333: ''|'call'|'put' — againstbreak ko ek side tak seemit karo
TSR_MIN = float(OV.get("tsr_min", 0.0))  # exp333: prev-day IV term-structure ratio (0DTE/30DTE) >= X (front-end stress)
TSR_MAX = float(OV.get("tsr_max", 0.0))  # exp333: tsr <= X (calm front)
TH_MIN = float(OV.get("th_min", 0.0))  # exp333: prev-day 30-DTE ATM theta (pct of spot) >= X
TH_MAX = float(OV.get("th_max", 0.0))  # exp333: theta regime <= X
YFTS_MIN = float(OV.get("yfts_min", 0.0))  # exp350: prev-day VIX/VIX3M ts_ratio >= X (front-end stress)
YFTS_MAX = float(OV.get("yfts_max", 0.0))  # exp350: prev-day ts_ratio <= X (deep contango calm)
YFVR_MIN = float(OV.get("yfvr_min", 0.0))  # exp350: prev-day VVIX/VIX vol-of-vol ratio >= X
YFVR_MAX = float(OV.get("yfvr_max", 0.0))  # exp350: prev-day VVIX/VIX <= X
YFSKEW_MIN = float(OV.get("yfskew_min", 0.0))  # exp350: prev-day CBOE SKEW >= X (tail fear rich)
YFSKEW_MAX = float(OV.get("yfskew_max", 0.0))  # exp350: prev-day SKEW <= X (tail fear cheap)
CUT1530_BARS = int(OV.get("cut1530_bars", 0))  # exp334: 0=off; exit ALL open positions jab din ke remaining bars <= X (6 = 15:30 ET eq; real ATM 0DTE theta-bleed sach: 15:30->close median -8..-49 pct)
CUT1530_VIX = float(OV.get("cut1530_vix", 0.0))  # exp334: 0=off; cut1530 sirf jab prior-day FRED VIX close > X (BAKE #54 pattern)
LATE_BLOCK_BARS = int(OV.get("late_block_bars", 0))  # exp334: 0=off; no NEW entries jab remaining bars <= X (late premium has least recovery time)
EOD_SETTLE = str(OV.get("eod_settle", ""))  # exp337: ''=off; 'synth' = din ke LAST bar pe open 0DTE position force-settle (real 0DTE expiry pe marta hai; sim me overnight carry +9.8k phantom tha = 35pct of profit); exp338: 'intrinsic' = force-settle at EXACT intrinsic (strike = entry-spot rounded to $1 grid, fill = max(0, |spot_close - strike|))
REAL_R2_MARK = bool(OV.get("real_r2_mark", False))  # exp335: final-bar exits ko REAL ATM 0DTE r2 se mark karo (covered dino pe; synthetic close-run inflation naapne ke liye)
_r2map = {}
with _gzip.open(os.path.join(%(repo)r, 'harness', 'data', 'spy_optmin_r2.json.gz')) as _f2:
    _r2map = json.loads(_f2.read().decode())
THETA_AWARE = bool(OV.get("theta_aware", False))  # exp336: exit fills ko real close-run theta curve se multiply (theta_exit/theta_entry; 40-min window se bahar theta=1). Curve keyed by MINUTES-BEFORE-SESSION-END (DST-proof)
_thcurve = {}
with open(os.path.join(%(repo)r, 'harness', 'data', 'spy_theta_close_curve.json')) as _f3:
    _thcurve = json.loads(_f3.read())
def _theta_at(side, mb):
    _cv = _thcurve.get(side) or {}
    if not _cv:
        return 1.0
    _ks = sorted(int(k) for k in _cv)
    if mb > _ks[-1]:
        return 1.0
    if str(mb) in _cv:
        return _cv[str(mb)]
    _cand = [k for k in _ks if k >= mb]
    return _cv[str(_cand[0])] if _cand else _cv[str(_ks[-1])]
_sv10_dates = sorted(_season_vix)
def _prior_vix(dy):
    _i10 = _bisect.bisect_left(_sv10_dates, dy) - 1
    return _season_vix[_sv10_dates[_i10]] if _i10 >= 0 else None
DAILY_STOP_SPIKE = float(OV.get("daily_stop_spike", 0.0))  # exp328: 0=off; else daily-stop threshold on VIX-spike days (dd halved there)  # exp326: streak me size mult: [[lo,hi,mult],...] prior-day VIX band sizing
ANDHA_BLOCK2 = bool(OV.get("andha_block2", False))
ANDHA_BOOST = float(OV.get("andha_boost", 1.0))
BSNEG_SIZE = float(OV.get("bsneg_size", 1.0))
S2 = None
if RSILO_ON:
    _d2 = dict(d)
    _d2["rsi_block_lo"] = 0.0
    S2 = type(s)(SmartExitConfig(**{**_d2, **BASE}))

# exp273 VOL-TARGET SIZING (tail-risk sizing seekh exp272): qty mult = (vts_ref/prev-day-VIX)^vts_k,
# capped vts_cap. Monster-din (VIX-spike) size chhota, calm bread-and-butter din bada = anti-monster
# by construction (delta distributed, monster-lumpy NAHI). Causal: FRED prev-day close.
VTS_REF = float(OV.get("vts_ref", 0.0))  # 0 = off (EXACT-safe)
VTS_K = float(OV.get("vts_k", 0.5))
VTS_CAP = float(OV.get("vts_cap", 2.0))

AL_HOT_MULT = float(OV.get("al_hot_mult", 1.75))  # BAKE #50: after-loss size mult override on high-VIX near-peak days (0.0 = disable switch)
AL_HOT_VIX = float(OV.get("al_hot_vix", 30.0))
AL_HOT_DDMAX = float(OV.get("al_hot_ddmax", 0.5))  # boost only when balance within this pct of equity-peak (rebound-regime gate)

# exp316 BAKE #51 wave-2 hooks (Kaufman exp314 candidates, default-off = EXACT-safe):
# K2 p1474 dd-size ladder (reduce in dd, add-back on recovery); K9 p1378 multi-target
# scaling-out (sell half at first target); K10 p1361-63 VaR pre-close entry gate.
K2_LADDER = bool(OV.get("k2_ladder", False))
K9_TP1 = float(OV.get("k9_tp1", 0.0))
K10_TH = float(OV.get("k10_var_th", 0.0))
K10_TIME = float(OV.get("k10_var_time", 15.5))

# BOOK3 B3-C1 candidate (Gatheral VRP seekh B3-B1: variance premium peaks at VIX 16-20): size mult when
# prev-day VIX sits in the mid band. Causal: FRED prev-day close via _prev_vix. 1.0 = EXACT-safe off.
AL_MID_MULT = float(OV.get("al_mid_mult", 1.0))
AL_MID_LO = float(OV.get("al_mid_lo", 16.0))
AL_MID_HI = float(OV.get("al_mid_hi", 20.0))

# K5-H8 ENGINE-APPLY-CANDIDATE #1 (Kaufman b8x seekh, chat-4 surgery resume):
# per-bar same-interval volume-spike down-bar bounce boost — boost ONLY on the
# spike bar itself (chat-4 proof: post-spike entries = 0.0 bps DEAD). Causal
# IV baseline: expanding prior-days-only same-hm volume mean, min-history
# guard. Default off = EXACT-safe.
H8_VOLSPIKE = bool(OV.get("h8_volspike", False))
H8_SPIKE = float(OV.get("h8_spike", 3.0))
H8_MINHIST = int(OV.get("h8_minhist", 120))
H8_MULT = float(OV.get("h8_mult", 1.0))  # 1.0 = EXACT-safe off
# precomputed causal expanding baseline (exp298) — per-chunk expanding state
# can never reach minhist inside 21d subprocess chunks (root-cause fix)
H8_JSON = os.environ.get("HARNESS_H8_JSON", "harness/data/h8_iv_baseline.json.gz")
H8_BASELINE = json.load(gzip.open(H8_JSON, "rt")) if H8_VOLSPIKE else {}

# K5-J7 ENGINE-APPLY-CANDIDATE #2 (Kaufman b10, Connors VIX RSI2 p859): prev-day
# VIX 2d-RSI > hi + SPY > 200d MA -> CALL-entry qty boost. Strictly causal:
# baseline built from prior-day VIX close + prior SPY closes only (exp299).
# Default off = EXACT-safe.
VIXRSI_GATE = bool(OV.get("vixrsi_gate", False))
VIXRSI_HI = float(OV.get("vixrsi_hi", 90.0))
VIXRSI_MULT = float(OV.get("vixrsi_mult", 1.0))  # 1.0 = EXACT-safe off
# exp300 SETU bridges: PUT-block on VIX-spike-fade days (drift up = PUT fights it);
# xonly = flag sirf RSI2 cross-above day pe (spike START, sustained nahi).
VIXRSI_PUTBLOCK = bool(OV.get("vixrsi_putblock", False))
VIXRSI_XONLY = bool(OV.get("vixrsi_xonly", False))
VIXRSI_ON = VIXRSI_GATE or VIXRSI_PUTBLOCK
VIXRSI_JSON = os.environ.get("HARNESS_VIXRSI_JSON", "harness/data/vix_rsi2_baseline.json.gz")
VIXRSI_DAYS = json.load(gzip.open(VIXRSI_JSON, "rt")) if VIXRSI_ON else {}
# B3-D1 ILAAJ: al_mid_pctl > 0 switches the al_mid gate from absolute band to era-stable
# HIGH-for-regime percentile (prev-VIX >= trailing-252d pctl). 0.0 = absolute-band mode.
AL_MID_PCTL = float(OV.get("al_mid_pctl", 0.0))

RISK_KW = dict(adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
               after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
               vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=1.0,
               chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
               dead_zone_mult=1.5, high_vol_mult=1.1,
               gas_ignite_mult=2.0, flash_sale_mult=2.0,
               monopoly_mult=1.0, ghost_mult=1.0, **RX)
RISK_KW.update(OV.get("risk", {}))

BOOST_SET = set(OV.get("boost_days", []))
BOOST_MULT = float(OV.get("boost_mult", 1.0))

if BOOST_SET or VTS_REF > 0.0 or AL_HOT_MULT > 0.0 or K2_LADDER:
    class BoostRisk(AdaptiveRiskManager):
        day_tag = None

        def position_size(self, premium, balance=None):
            _pk = getattr(self, "_al_peak", None)
            if balance is not None and (_pk is None or balance > _pk):
                self._al_peak = balance
                _pk = balance
            _al_hot = False
            if AL_HOT_MULT > 0.0:
                if self.day_tag and self._last_trade_loss:
                    _dd_ok = True
                    if AL_HOT_DDMAX > 0.0 and _pk:
                        _dd_ok = (_pk - balance) / _pk * 100.0 <= AL_HOT_DDMAX
                    if _dd_ok:
                        _pv = _prev_vix(self.day_tag)
                        if _pv is not None and _pv >= AL_HOT_VIX:
                            _al_hot = True
            if _al_hot:
                _orig = self.after_loss_mult
                self.after_loss_mult = AL_HOT_MULT
                try:
                    base = super().position_size(premium, balance=balance)
                finally:
                    self.after_loss_mult = _orig
            else:
                base = super().position_size(premium, balance=balance)
            out = base
            if BOOST_SET and self.day_tag in BOOST_SET:
                out = max(1, int(out * BOOST_MULT))
            if VTS_REF > 0.0:
                _v = _prev_vix(self.day_tag)
                if _v:
                    out = max(1, int(out * min(VTS_CAP, (VTS_REF / _v) ** VTS_K)))
            if AL_MID_MULT != 1.0 and self.day_tag:  # != 1.0 (was > 1.0): B3-D1 mirror test needs mult<1 size-REDUCTION too; 1.0 default stays EXACT no-op
                _pv_mid = _prev_vix(self.day_tag)
                if _pv_mid is not None:
                    if AL_MID_PCTL > 0.0:  # era-stable high-for-regime mode (B3-D1 ILAAJ)
                        if _vix_hpctl_ok(self.day_tag, AL_MID_PCTL):
                            out = max(1, int(out * AL_MID_MULT))
                    elif AL_MID_LO <= _pv_mid < AL_MID_HI:
                        out = max(1, int(out * AL_MID_MULT))
            if K2_LADDER and balance is not None and _pk:  # exp316 K2: dd-size ladder, add-back on recovery
                _ddp = (_pk - balance) / _pk * 100.0
                if _ddp > 10.0:
                    out = max(1, int(out * 0.25))
                elif _ddp > 5.0:
                    out = max(1, int(out * 0.5))
                elif _ddp > 2.0:
                    out = max(1, int(out * 0.75))
            return out
    risk = BoostRisk(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s, **RISK_KW)
else:
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s, **RISK_KW)

# exp340: universal size-bridge — failed GATE knobs ko size-modulator banao (block nahi, SAB entries pe mult)
UB = OV.get("ub") or ({"feat": "gex", "th": 0, "mult_hi": 1.25, "mult_lo": 0.75} if OV.get("dd_mode") else None)  # dd_mode: exp341 DD-priority preset (10y +13,820.48/-466.47, DD -49pct)
_ub_cache = {"dy": None, "m": 1.0}
MLW = None
if OV.get("ub_ml"):
    with open(os.path.join(%(repo)r, 'harness', 'data', 'spy_ml_sizer.json')) as _mlf:
        MLW = json.loads(_mlf.read())
def _ub_feat_val(feat):
    if feat == "gap":
        _tdo = day_stats.get(dy, {}).get("open")
        _pdc = day_stats.get(days_seq[-2], {}).get("close") if len(days_seq) >= 2 else None
        if _tdo and _pdc:
            return (_tdo / _pdc - 1.0) * 100.0
        return None
    _oi = _bisect.bisect_left(_of_dates, dy) - 1
    _of = _optf[_of_dates[_oi]] if _oi >= 0 else None
    if _of is None:
        return None
    return _of.get(feat)
def _ml_forward(x):
    _h1 = [MLW["b1"][j] + sum(x[i] * MLW["w1"][j][i] for i in range(len(x))) for j in range(len(MLW["b1"]))]
    _h1 = [v if v > 0 else 0.0 for v in _h1]
    _h2 = [MLW["b2"][j] + sum(_h1[i] * MLW["w2"][j][i] for i in range(len(_h1))) for j in range(len(MLW["b2"]))]
    _h2 = [v if v > 0 else 0.0 for v in _h2]
    return MLW["b3"][0] + sum(_h2[i] * MLW["w3"][0][i] for i in range(len(_h2)))
def _ub_ml_mult():
    _oi = _bisect.bisect_left(_of_dates, dy) - 1
    _of = _optf[_of_dates[_oi]] if _oi >= 0 else None
    if _of is None:
        return 1.0
    _vi = _bisect.bisect_left(_sv10_dates, dy) - 1
    if _vi < 0:
        return 1.0
    _v = [_of.get(f) for f in MLW["feats"][:10]]
    _v.append(_season_vix[_sv10_dates[_vi]])
    if any(x is None for x in _v):
        return 1.0
    _xn = [(_v[i] - MLW["mu"][i]) / MLW["sd"][i] for i in range(len(_v))]
    _z = (_ml_forward(_xn) - MLW["ymu"]) / MLW["ysd"]
    _m = 1.0 + MLW.get("k", 0.5) * _z
    return max(MLW.get("lo", 0.5), min(MLW.get("hi", 1.5), _m))
def _ub_mult():
    if MLW is not None:
        if _ub_cache["dy"] == dy:
            return _ub_cache["m"]
        _m = _ub_ml_mult()
        _ub_cache["dy"] = dy
        _ub_cache["m"] = _m
        return _m
    if not UB:
        return 1.0
    if _ub_cache["dy"] == dy:
        return _ub_cache["m"]
    _v = _ub_feat_val(UB.get("feat"))
    if _v is None:
        _m = 1.0
    else:
        _m = float(UB.get("mult_hi", 1.25)) if _v >= float(UB.get("th", 0.0)) else float(UB.get("mult_lo", 0.75))
    _ub_cache["dy"] = dy
    _ub_cache["m"] = _m
    return _m
_orig_ub_ps = risk.position_size
def _ub_ps(premium, balance=None):
    _q = _orig_ub_ps(premium, balance=balance)
    _um = _ub_mult()
    if _um != 1.0 and _q > 0:
        return max(1, int(_q * _um))
    return _q
risk.position_size = _ub_ps

# day-level context (causal): daily close/vol from 5m bars, dd_count rolling 25 CLOSED days
day_stats = {}
days_seq = []
day_hilo = {}
day_box = {}
for bar in bars:
    ts = naive(bar.timestamp)
    dy = ts.strftime("%%Y-%%m-%%d")
    if dy not in day_stats:
        day_stats[dy] = dict(close=bar.close, open=bar.open, vol=0.0)
        days_seq.append(dy)
        day_hilo[dy] = [bar.high, bar.low]
        day_box[dy] = []
    day_stats[dy]["nbars"] = day_stats[dy].get("nbars", 0) + 1
    day_stats[dy]["close"] = bar.close
    day_stats[dy]["vol"] += bar.volume
    _dh = day_hilo[dy]
    if bar.high > _dh[0]:
        _dh[0] = bar.high
    if bar.low < _dh[1]:
        _dh[1] = bar.low
    _dbx = day_box[dy]
    _dbx.append((bar.high, bar.low))
    if len(_dbx) > 24:
        _dbx.pop(0)
prev_close = None
prev_vol = None
dd_hist = []
NR7_MAP, INSIDE_MAP = {}, {}  # exp346: per-day True jab PREV closed day NR7 / inside-bar
for _i in range(8, len(days_seq)):
    _pr = day_hilo[days_seq[_i - 1]]
    _rngs = [day_hilo[days_seq[_j]][0] - day_hilo[days_seq[_j]][1] for _j in range(_i - 7, _i)]
    NR7_MAP[days_seq[_i]] = (_pr[0] - _pr[1]) <= min(_rngs)
    _pp = day_hilo[days_seq[_i - 2]]
    INSIDE_MAP[days_seq[_i]] = _pr[0] < _pp[0] and _pr[1] > _pp[1]
# exp348: causal ATR maps (Varsity ATR-inverse sizing) — ATR14/ATR252 of daily range pct, prev-days only
_ranges_pct = [(day_hilo[_dd][0] - day_hilo[_dd][1]) / max(day_hilo[_dd][1], 0.01) for _dd in days_seq]
ATR14_MAP, ATR252_MAP = {}, {}
for _i2 in range(len(days_seq)):
    _r14 = _ranges_pct[max(0, _i2 - 14):_i2]
    _r252 = _ranges_pct[max(0, _i2 - 252):_i2]
    ATR14_MAP[days_seq[_i2]] = sum(_r14) / len(_r14) if _r14 else None
    ATR252_MAP[days_seq[_i2]] = sum(_r252) / len(_r252) if _r252 else None
for dy in days_seq:
    st = day_stats[dy]
    if prev_close:
        chg = (st["close"] / prev_close - 1.0) * 100.0
        hi_vol = prev_vol is not None and st["vol"] > prev_vol
        st["chg"] = chg
        dd_hist.append(1 if (chg <= -0.2 and hi_vol) else 0)
        st["dd_count"] = sum(dd_hist[-25:])
        st["hi_vol"] = hi_vol
    prev_close, prev_vol = st["close"], st["vol"]

# exp221-bridge CAUSAL pdchg: prev-DAY close-to-close chg (close[k-1] vs
# close[k-2]) — dono CLOSED days, aaj ke OPEN pe known. day_stats["chg"]
# (aaj ka close-vs-prev) din ke END pe pata chalta hai = LOOK-AHEAD, gate
# me KABHI nahi (exp204/215 bar-0). Chunk day-1/2 me prev-prev close nahi
# hota → pdchg None → gate SKIP karega (default-0 NAHI — exp221 bug-fix).
PDCHG = {}
for _k in range(2, len(days_seq)):
    _c1 = day_stats[days_seq[_k - 1]].get("close")
    _c2 = day_stats[days_seq[_k - 2]].get("close")
    if _c1 and _c2:
        PDCHG[days_seq[_k]] = (_c1 / _c2 - 1.0) * 100.0

# BOOK MANTRA q1 (Sinclair Ch2): estimator-spread regime — Parkinson(W)/CloseClose(W).
# LOW spread = overnight/gap-dominant variance = forward-vol danger regime
# (SPY 10y pure-data: bottom-decile spread fwd-20d vol 22.1pct vs ~14pct rest;
#  ON-variance-share 0.48 D1 -> 0.34 D10 monotone). Causal: window ends YESTERDAY.
# Default-off (ESS_MULT 1.0) = EXACT-safe. q1 cell, ILAAJ TWO WHEELS under bake-bar 5/5.
ESS_W = int(OV.get("ess_w", 20))
ESS_MULT = float(OV.get("ess_size_mult", 1.0))
ESS_TH = float(OV.get("ess_th", 0.70))
# BOOK MANTRA q5 (Sinclair Ch8): plain sizing scale OV — Kelly growth/drawdown
# empirical check. Default 1.0 = EXACT-safe. Pure-data: current sizing = 0.001x f*
# (naive f* = 8.99 = absurd, heavy tails + 101t estimation error; Browne seekh:
# human-timescale sizing respects drawdown, not asymptotic Kelly dominance).
KS_MULT = float(OV.get("ks_mult", 1.0))
# BOOK MANTRA q1-fav (ILAAJ wheel-2, favourable-only): low-spread (high-fwd-vol) days par
# PUT-side only size boost — vol expansion se puts benefit; blanket upsize cap-break karta
# hai (q5), isliye side-targeted + gated. Default 1.0 = off (EXACT-safe).
ESS_PUT_MULT = float(OV.get("ess_put_mult", 1.0))
ESS_MAP = {}
if ESS_MULT != 1.0:
    _ess_lr = []
    for _k in range(len(days_seq)):
        _h = day_hilo[days_seq[_k]][0]
        _l = day_hilo[days_seq[_k]][1]
        _ess_lr.append(math.log(_h / _l) ** 2 if (_h > 0 and _l > 0) else 0.0)
    for _k in range(ESS_W, len(days_seq)):
        _ess_rets = [day_stats[days_seq[j]]["close"] / day_stats[days_seq[j - 1]]["close"] - 1.0
                     for j in range(_k - ESS_W + 1, _k)]
        if len(_ess_rets) < ESS_W - 2:
            continue
        _ess_m = sum(_ess_rets) / len(_ess_rets)
        _ess_cc = math.sqrt(sum((r - _ess_m) ** 2 for r in _ess_rets) / len(_ess_rets) * 252)
        if _ess_cc > 1e-9:
            _ess_pk = math.sqrt(sum(_ess_lr[_k - ESS_W:_k]) / (ESS_W * 4 * math.log(2)) * 252)
            ESS_MAP[days_seq[_k]] = _ess_pk / _ess_cc

# BOOK5 K5-A1b (Kaufman CH1 efficiency-ratio seekh): ER = abs(net move) / sum(abs moves),
# window ends YESTERDAY (causal, ESS pattern mirror). Measured 10y: our trades avg pnl by
# entry-day ER tercile = noisy +12.39 / mid +37.95 / clean +129.79 (monotone 10.5x).
# Gate: noisy days (trailing-252d ER percentile below erg_pctl) get size mult erg_size_mult.
# Percentile mode era-stable (B3-D1 ILAAJ seekh). Default 1.0 = EXACT-safe off.
ERG_W = int(OV.get("erg_w", 10))
ERG_MULT = float(OV.get("erg_size_mult", 1.0))
ERG_PCTL = float(OV.get("erg_pctl", 0.33))
ERG_MINHIST = int(OV.get("erg_minhist", 60))
ERG_MAP = {}
ERG_PCTL_MAP = {}
if ERG_MULT != 1.0:
    _erg_closes = [day_stats[days_seq[_k]]["close"] for _k in range(len(days_seq))]
    for _k in range(ERG_W, len(days_seq)):
        _net = abs(_erg_closes[_k - 1] - _erg_closes[_k - ERG_W])
        _s = sum(abs(_erg_closes[_j] - _erg_closes[_j - 1]) for _j in range(_k - ERG_W + 1, _k))
        if _s > 1e-9:
            ERG_MAP[days_seq[_k]] = _net / _s
    _erg_hist = []
    for _k in range(len(days_seq)):
        _e = ERG_MAP.get(days_seq[_k])
        if _e is None:
            continue
        if len(_erg_hist) >= ERG_MINHIST:
            ERG_PCTL_MAP[days_seq[_k]] = sum(1 for _v in _erg_hist if _v < _e) / len(_erg_hist)
        _erg_hist.append(_e)

# exp222 REBUILT definitions (originals pre-chat1 lost — pre-registered guesses,
# default-off; older-chat-backup milne par original-compare hoga):
# LOG_tail = prev-day LOG-return upper tail (blowoff) gate.
LOGRET = {}
for _k in range(2, len(days_seq)):
    _c1 = day_stats[days_seq[_k - 1]].get("close")
    _c2 = day_stats[days_seq[_k - 2]].get("close")
    if _c1 and _c2:
        LOGRET[days_seq[_k]] = math.log(_c1 / _c2)
LOGTAIL_BLOCK = bool(OV.get("logtail_block", False))
LOGTAIL_TH = float(OV.get("logtail_th", 0.03))
# T6/T7 = consecutive falling-bars exhaustion trigger.
T67_BLOCK = bool(OV.get("t67_block", False))
T67_N = int(OV.get("t67_n", 6))
T67_SIZE = float(OV.get("t67_size", 1.0))
# exp242 bars-friend: exp241f bars micro mean-reverting (49.04 cont, red pe 47.94);
# jab engine signal None aur pichle 2 bars red -> CALL entry (reversion-friend). Default-off.
BARSFRIEND = bool(OV.get("barsfriend", True))  # BAKE #48
BARSFRIEND_SIZE = float(OV.get("barsfriend_size", 0.25))  # BAKE #48
# exp243 bridges: paper-fC edge sirf UP-day pullback me (dn<=-1: -2.29/t, up>=1: +2.57/t);
# UPDAY gate = close > day-open (units-safe); LATE = bars-since-day-start >= 60 (units-safe)
BARSFRIEND_UPDAY = bool(OV.get("barsfriend_upday", False))  # (baked #48 set: late+max2+s25+nofall+pctl25)
BARSFRIEND_LATE = bool(OV.get("barsfriend_late", True))  # BAKE #48
BARSFRIEND_MAXDAY = int(OV.get("barsfriend_maxday", 2))  # BAKE #48; 0 = off; N = max friend entries per day
# exp243c: paper-forensic — friend on falling days = -2.29/trade (dd driver); NOFALL gate = day-so-far >= -1 pct
BARSFRIEND_NOFALL = bool(OV.get("barsfriend_nofall", True))  # BAKE #48
# exp243d dd-floor bridges: NOVIX (crisis-day friend off) + ONLYPEAK (equity within 1 pct of peak only)
BARSFRIEND_NOVIX = bool(OV.get("barsfriend_novix", False))
BARSFRIEND_ONLYPEAK = bool(OV.get("barsfriend_onlypeak", False))
# exp297a bridge: friend only in calm regime - prev-day VIXCLS >= X -> friend entry blocked
BARSFRIEND_VIXMAX = float(OV.get("barsfriend_vixmax", 0.0))
# exp297a-swing3: adaptive calm gate - friend only when prev-day VIX <= its own trailing-252d PCTL percentile
BARSFRIEND_VIXPCTL = float(OV.get("barsfriend_vixpctl", 25.0))  # BAKE #48
# exp244 dd-circuit-breaker: trip when equity < peak*(1-X), latch until new peak; 0 = off
BARSFRIEND_DDBREAK = float(OV.get("barsfriend_ddbreak", 0.0))
# BOOK MANTRA q13 (Sinclair 0.75sd MR-entry seekh + Eq 6.28 fat-tail warning):
# z-score gate on BARSFRIEND (the engine's MR-flavored entry, BAKE #48) —
# entry only when close z <= -ZTH vs rolling W closes. Default 0.0 = off (EXACT-safe).
# Pure-data: per-trade expectancy RISES with depth (0.5sd +0.046 -> 2.0sd +0.077);
# tail warning CONFIRMED: worst-5 trades = -24..-30pct of total MR profit.
BF_ZTH = float(OV.get("barsfriend_zth", 0.0))
BF_ZW = int(OV.get("barsfriend_zw", 20))
# BOOK MANTRA q13-fav (ILAAJ wheel-2, favourable-only): z-gate sirf LOW-VIX dinon par —
# 10y gain regime-concentrated tha (pre-2022 +385, post -264); low-vol regime = jahan help tha.
BF_Z_VIXMAX = float(OV.get("barsfriend_z_vixmax", 0.0))  # 0 = off; >0 = gate only when M15 VIX proxy < this
# exp245 red-map bridge: block PUT entries on flat prev-day (pdchg -1..+1 pct), 0 = off
FLATPUT_BLOCK = bool(OV.get("flatput_block", False))
# exp246 seekh-apply: block PUT entry when entry close sits below X of day-range (dip-bottom fade guard); 0 = off
PUT_RANGEFLOOR = float(OV.get("put_rangefloor", 0.0))
PUT_RANGEFLOOR_VIXMIN = float(OV.get("put_rangefloor_vixmin", 0.0))
# exp297d zoom-out: 10y graph se nikla tinka - May (month-05) PUT bleed dono-era negative; comma months, default-off
PUT_BLOCK_MONTHS = str(OV.get("put_block_months", ""))
# exp245g seekh-apply: green-churn capture - force one CALL entry in first H hours of day
# when no signal and no CALL trade yet today (andha missed-green pocket, default-off)
GREEN_CAP_H = float(OV.get("green_cap_hour", 0.0))
GREEN_CAP_SIZE = float(OV.get("green_cap_size", 1.0))
# exp245g refinement: capture only on fear-days (vix spike after / prev-day crash <= -1) - dono-era positive separator
GREEN_CAP_MODE = str(OV.get("green_cap_mode", ""))
# exp245g-bridge: capture bypasses veto-gates via direct mini-entry (structural limits only)
GREEN_CAP_BYPASS = bool(OV.get("green_cap_bypass", False))
# exp245g-bridge3: pause capture while engine in drawdown (equity < peak*(1-X)) - dd-compounding guard
GREEN_CAP_DDPAUSE = float(OV.get("green_cap_ddpause", 0.0))
# exp245g-cure: rolling-window peak dd-pause (fast local drawdown catch, causal)
GREEN_CAP_DDROLL = float(OV.get("green_cap_ddroll", 0.0))
GREEN_CAP_DDROLL_W = int(OV.get("green_cap_ddroll_w", 1680))
GREEN_CAP_ADAPT = int(OV.get("green_cap_adapt", 0))
FVG_TOUCH_ON = bool(int(OV.get("fvg_touch_on", 0)))
FVG_TOUCH_SIZE = float(OV.get("fvg_touch_size", 1.0))
FVG_TOUCH_MAX = int(OV.get("fvg_touch_max", 2))
# exp256 m15-retrace module (zenchartism 4-step): m15 CHoCH->FVG->retrace entry,
# native spot tgt/SL exits + SmartExit backstop. Causal: pivots K m15-bars lag.
# BAKED (exp256b, user-authorized r3-waiver): defaults = s05 config (on, 0.5x).
M15_ON = int(OV.get("m15_on", 1))
M15_SIZE = float(OV.get("m15_size", 0.5))
M15_MAX = int(OV.get("m15_max", 3))
M15_K = int(OV.get("m15_k", 3))
M15_TIMEOUT = int(OV.get("m15_timeout", 96))
M15_SIDE = str(OV.get("m15_side", "both"))
M15_CLEAN = int(OV.get("m15_clean", 0))
M15_DDPAUSE = float(OV.get("m15_ddpause", 0.0))  # pause module entries while equity < peak*(1-X)
# exp258 m15-MANAGER: VIX-regime governor - module entries only when prev-day
# VIXCLS >= X (causal: FRED prev-day close known at open). Uncovered/None = allow.
M15_VIXMIN = float(OV.get("m15_vixmin", 0.0))
POCKET_VIXMIN = float(OV.get("pocket_vix_min", 0.0))
POCKET_VIXMAX = float(OV.get("pocket_vix_max", 20.0))  # BAKE #47: calm-gate for hi-band
_M15_VIX = {"fn": None}
if M15_VIXMIN > 0.0 or VTS_REF > 0.0 or POCKET_VIXMIN > 0.0 or POCKET_VIXMAX > 0.0 or BARSFRIEND_VIXMAX > 0.0 or BARSFRIEND_VIXPCTL > 0.0 or MODULE_VIXPCTL > 0.0 or PUT_NOLOW_VIXMAX > 0.0 or PUT_RANGEFLOOR_VIXMIN > 0.0 or TP15_VIXMIN > 0.0:
    _vpath = os.environ.get("HARNESS_VIX_CSV", os.path.join(%(repo)r, "harness/data/fred_vixcls.csv"))
    if os.path.exists(_vpath):
        import bisect as _vbis
        _vdates, _vvals = [], []
        with open(_vpath) as _vf:
            _vf.readline()
            for _vl in _vf:
                _p = _vl.strip().split(",")
                if len(_p) >= 2 and _p[1] not in (".", ""):
                    try:
                        _vvals.append(float(_p[1]))
                        _vdates.append(_p[0])
                    except ValueError:
                        pass
        from datetime import date as _vdate
        def _prev_vix(dy):
            _i = _vbis.bisect_left(_vdates, dy)
            if _i == 0:
                return None
            _pd = _vdates[_i - 1]
            _y1, _m1, _d1 = int(dy[:4]), int(dy[5:7]), int(dy[8:10])
            _y0, _m0, _d0 = int(_pd[:4]), int(_pd[5:7]), int(_pd[8:10])
            if (_vdate(_y1, _m1, _d1) - _vdate(_y0, _m0, _d0)).days > 10:
                return None
            return _vvals[_i - 1]
        _M15_VIX = {"fn": _prev_vix}
        def _vix_hpctl_ok(dy, pctl):
            # B3-D1 ILAAJ: era-stable HIGH-for-regime test - prev-VIX >= trailing-252d percentile.
            # Absolute VIX bands flip sign across eras; relative stress is the era-stable state.
            _pi = _vbis.bisect_left(_vdates, dy)
            if _pi < 60:
                return False
            _pvwin = sorted(_vvals[max(0, _pi - 252):_pi])
            _pvx = _prev_vix(dy)
            if _pvx is None:
                return False
            return _pvx >= _pvwin[int(pctl / 100.0 * (len(_pvwin) - 1))]
        def _vix_pctl_ok(dy, pctl):
            _pi = _vbis.bisect_left(_vdates, dy)
            if _pi < 60:
                return False
            _pvwin = sorted(_vvals[max(0, _pi - 252):_pi])
            _pvx = _prev_vix(dy)
            if _pvx is None:
                return False
            return _pvx <= _pvwin[int(pctl / 100.0 * (len(_pvwin) - 1))]
# exp265 sweep->MSS->0.71-fib entry + negative-fib deep-TP module (exp259/264 survivors).
# Sweep of confirmed K-pivot -> MSS close beyond sweep-candle extreme -> pending limit at 0.71 retrace
# -> fill on touch; SL = sweep extreme, TP = leg-origin + ms_tp legs beyond (deep-tail target).
# Native spot exits + SmartExit backstop. All default-off (EXACT-safe).
MS_ON = int(OV.get("ms_on", 0))
MS_SIZE = float(OV.get("ms_size", 0.5))
MS_K = int(OV.get("ms_k", 3))
MS_TP = float(OV.get("ms_tp", 4.5))
MS_FIB = float(OV.get("ms_fib", 0.71))
MS_FILL_TO = int(OV.get("ms_fill_to", 40))
MS_HOLD = int(OV.get("ms_hold", 200))
MS_MAX = int(OV.get("ms_max", 3))
MS_SIDE = str(OV.get("ms_side", "both"))
# exp297c seekh-reuse: BAKE #48 adaptive calm-gate (generation-2) MS module pe -
# module entries sirf jab prev-day VIX trailing-252d pctl ke niche (inert 0=off)
MODULE_VIXPCTL = float(OV.get("module_vixpctl", 0.0))
# exp297c bridge-2: BAKE #48 nofall seekh reuse - MS retrace-continuation falling days pe fail;
# gate = day-so-far >= -1 pct (inert default off)
MS_NOFALL = bool(OV.get("ms_nofall", False))
# exp297d ILAAJ CHAKRA P1 (exp259 bridge): MS sweep-continuation high-bp (trend/pocket) regime pe -
# exp292/296d seekh: breadth-mid = bounce-priority days, wahan retrace-fail; gate = bp >= MS_BPMIN (inert 0=off)
MS_BPMIN = float(OV.get("ms_bpmin", 0.0))
MS_BPMAX = float(OV.get("ms_bpmax", 0.0))
# exp297d ILAAJ P1 (exp220 bridge): F&G extreme day-gate - prev-day FNG >= hi (greed) / <= lo (fear) block (inert 0=off)
# exp297d ILAAJ P1 (exp250 bridge): FVG-touch entries sirf high-bp (bounce-trend) regime pe (inert 0=off)
FVG_BPMIN = float(OV.get("fvg_bpmin", 0.0))
FNG_EXT_HI = float(OV.get("fng_ext_hi", 0.0))
FNG_EXT_LO = float(OV.get("fng_ext_lo", 0.0))
_FNG = {}
_FNG_D = []
if FNG_EXT_HI > 0.0 or FNG_EXT_LO > 0.0:
    _fngp = os.path.join(%(repo)r, "harness/data/cnn_fng_daily.json")
    if os.path.exists(_fngp):
        _FNG = json.load(open(_fngp))
        _FNG_D = sorted(_FNG.keys())
def _fng_prev(dy):
    import bisect as _fb
    _fi = _fb.bisect_left(_FNG_D, dy)
    if _fi <= 0:
        return None
    return _FNG[_FNG_D[_fi - 1]]
# sanity = day-range gate (wild/broken day).
SANITY_BLOCK = bool(OV.get("sanity_block", True))
SANITY_TH = float(OV.get("sanity_th", 0.02))
# exp222 GEX: prev-day EOD net-GEX regime gate (Kaggle dudesurfin chain,
# VOL-GEX 2016-2023). Causal: day EOD value known next open. Uncovered days
# (pre-2016/post-2023) = SKIP (None-pattern, exp221 rule).
GEX_BLOCK = str(OV.get("gex_block", ""))
GEX_REGIME = {}
GEX_EXTREME_PCT = float(OV.get("gex_extreme_pct", 0))
if GEX_BLOCK in ("short", "long") or GEX_EXTREME_PCT > 0:
    _gpath = os.environ.get("HARNESS_GEX_CSV", os.path.join(%(repo)r, "harness/data/exp222_daily_gex.csv"))
    if os.path.exists(_gpath):
        import bisect as _bis
        _gdates, _gvals = [], []
        with open(_gpath) as _gf:
            _gf.readline()
            for _gl in _gf:
                _p = _gl.strip().split(",")
                if len(_p) >= 3:
                    _gdates.append(_p[0])
                    _gvals.append(float(_p[1]))
        from datetime import date as _date
        def _prev_gex(dy):
            _i = _bis.bisect_left(_gdates, dy)
            if _i == 0:
                return None
            _pd = _gdates[_i - 1]
            _y1, _m1, _d1 = int(dy[:4]), int(dy[5:7]), int(dy[8:10])
            _y0, _m0, _d0 = int(_pd[:4]), int(_pd[5:7]), int(_pd[8:10])
            if (_date(_y1, _m1, _d1) - _date(_y0, _m0, _d0)).days > 10:
                return None
            return _gvals[_i - 1]
        GEX_REGIME = {"fn": _prev_gex}
GEX_EX_TH = None
if GEX_EXTREME_PCT > 0 and GEX_REGIME:
    _short_abs = sorted(abs(_v) for _v in _gvals if _v < 0)
    if _short_abs:
        GEX_EX_TH = _short_abs[min(len(_short_abs) - 1, int(len(_short_abs) * GEX_EXTREME_PCT))]

# exp194 EMOTION-BRIDGE: gap-up open day = GREEDGAP (nature194 Stage A:
# next-6-bar -2.68bps, dono era negative). Gap causal: today open vs
# prev CLOSED day close.
GAPUP_MULT = float(OV.get("emo_gapup_mult", 1.0))
GAPUP_TH = float(OV.get("emo_gapup_th", 0.5))
GAPUP_BLOCK = bool(OV.get("emo_gapup_block", False))
day_gap = {}
for _k in range(1, len(days_seq)):
    _pc = day_stats[days_seq[_k - 1]].get("close")
    _o = day_stats[days_seq[_k]].get("open")
    if _pc and _o:
        day_gap[days_seq[_k]] = (_o / _pc - 1.0) * 100.0
GAPUP_DAYS = {d for d, g in day_gap.items() if g >= GAPUP_TH}

DD_GATE = OV.get("dd_gate")  # truthy = block entries in selloff state

# exp197 IV-CRUSH gate: sidecar {date: iv_chg} (DoltHub volatility_history, causal
# D-1/D-2 ctx). nature197: crush-day fade-edge dono era negative (-0.8/-1.5bps).
CRUSH_BLOCK = bool(OV.get("iv_crush_block", False))
# exp272 BS-TP BRIDGE: bookscore-conditional TP (exp270 tp15ts18 fail-bridge, exp271 forensics:
# changed trades bs>=+1 -> -1,661.8 / bs<=0 -> +1,061.7). TP15 sirf bs<=th entries pe, baaki TP9.
# BAKE #46; exp351 UN-BAKED (user waiver decision REJECTED): honest-lens flip stand — official+syn
# defend par realistic-premium lens me lose; house precedent exp345c/#40+#55 (honest lens authority).
# Re-enable: {"bs_tp_bridge": true}
BS_TP_BRIDGE = bool(OV.get("bs_tp_bridge", False))
BS_TP_BRIDGE_TH = float(OV.get("bs_tp_bridge_th", 1.0))
BS_TP_BRIDGE_TP = float(OV.get("bs_tp_bridge_tp", 15.0))
# exp197b bridge: TP relax sirf high-IV (prev-day VIX >= th) regime me - winners wahan aage daudte hain
TP15_VIXMIN = float(OV.get("tp15_vixmin", 0.0))
TP15_VIX_TP = float(OV.get("tp15_vix_tp", 15.0))
_cur_bs_bridge = {"bs": None}

# exp291 PUT NO-LOW EXIT: seekh (new-low = down-continuation, new-high = reversal) -> audit: put x
# new-low-during-hold n=256 +22,974 z+5.12 win59, put x noNL n=414 -3,348 win23. Rule: put jo pehle
# K bars me fresh session-low na bana de wo theta-bleed hai -> early exit. Default-off = EXACT-safe.
PUT_NOLOW_EXIT = bool(OV.get("put_nolow_exit", False))
PUT_NOLOW_BARS = int(OV.get("put_nolow_bars", 6))
PUT_NOLOW_VIXMAX = float(OV.get("put_nolow_vixmax", 0.0))

CRUSH_MULT = float(OV.get("iv_crush_mult", 1.0))
# exp211 BRIDGE: 12 same-sign sub-threshold book-signals composite (nature211 proof
# score<=-2 both-era -1.4bps, score>=+2 both-era +1.0bps). Default-off.
BOOKSCORE_BLOCK = bool(OV.get("bookscore_block", True))  # BAKE #38 default-ON
# exp221-bridge: block-threshold family (default -2 = BAKE #38 EXACT unchanged;
# -1 = bs=-1 bucket candidate — sirf negative bucket jahan tail-mass < non-tail loss).
BS_BLOCK_TH = int(OV.get("bs_block_th", -2))
# exp222 archaeology: VAIRAGYA (definition recovered from chat-backup): 'jeet ke
# baad ahankar nahi' — next trade after a WIN gets reduced size (0.75x).
# Default 1.0 = off. Purana 60d test: -275 net par WR 57.1 pct + dd -13.04.
VAIRAGYA_X = float(OV.get("vairagya_x", 1.0))
BOOKSCORE_MULT = float(OV.get("bookscore_mult", 1.0))
LOG_META = bool(OV.get("log_meta", False))
BOOKSCORE_ON = BOOKSCORE_BLOCK or BOOKSCORE_MULT != 1.0 or LOG_META or BS_TP_BRIDGE
BOOKSCORE_DROP = set(OV.get("bookscore_drop", []))
# exp214 BRIDGE: FRED VIXCLS prev-day spike (+3pt jump) din pe entries dono-era
# -17.7bps avg (nature214, n=1662) — bleed-cluster detector #2. Default-off (screen).
VIX_BLOCK = bool(OV.get("vix_block", False))
# exp297d ILAAJ P1 (exp215 bridge): vix-block sirf PUT-side pe (side-conditional, inert default off)
VIX_PUT_SIDE = bool(OV.get("vix_put_side", False))
VIX_PUT_MULT = float(OV.get("vix_put_mult", 1.0))
VIX_ON = VIX_BLOCK or VIX_PUT_MULT != 1.0
VIX_SPIKE = load_vix_spikes() if (VIX_ON or BARSFRIEND_NOVIX) else {}
# exp297b bridge: FOMC announcement intraday window block - decision din ke announcement
# (2pm ET -> 18/19 UTC by DST) ke +-window me naye entries block (ex-ante calendar, repo data). Default-off.
FOMC_PRE_MIN = float(OV.get("fomc_pre_min", 0.0))
FOMC_POST_MIN = float(OV.get("fomc_post_min", 0.0))
_FOMC_DAYS = set()
if FOMC_PRE_MIN > 0.0 or FOMC_POST_MIN > 0.0:
    from datetime import datetime as _fdt, timedelta as _ftd
    _fdir = os.path.join(%(repo)r, "harness", "data", "fomc")
    try:
        for _fsrc in ("fomc_decision_dates_2021_2026.json", "fomc_monetary_gap_2018_2020.json"):
            for _fdy in json.load(open(os.path.join(_fdir, _fsrc))):
                _FOMC_DAYS.add(f"{_fdy[:4]}-{_fdy[4:6]}-{_fdy[6:8]}")
    except Exception:
        pass
    try:
        with open(os.path.join(_fdir, "fomcdates_1936_2018.csv")) as _fcsv:
            for _fl in _fcsv:
                _fp = _fl.strip().split(",")
                if len(_fp) >= 2 and _fp[1].isdigit() and len(_fp[1]) == 8:
                    _FOMC_DAYS.add(f"{_fp[1][:4]}-{_fp[1][4:6]}-{_fp[1][6:8]}")
    except Exception:
        pass
    def _fomc_nth_sun(year, month, n):
        _fd1 = _fdt(year, month, 1)
        return _fd1 + _ftd(days=(6 - _fd1.weekday()) + 7 * (n - 1))
    def _fomc_ann_utc(dy):
        _fd0 = _fdt(int(dy[:4]), int(dy[5:7]), int(dy[8:10]))
        _foff = -4 if (_fomc_nth_sun(_fd0.year, 3, 2) + _ftd(hours=2)) <= _fd0 < (_fomc_nth_sun(_fd0.year, 11, 1) + _ftd(hours=6)) else -5
        return _fd0 + _ftd(hours=14 - _foff)
# exp219 BRIDGE: breakdown bars (poora bar prior-20d-close-low ke neeche) price-fwd
# dono-era +1.5/+1.1bps (n=33610) — sign-inversion layer: positive fwd = PUT-kill.
BRKDN_BLOCK = bool(OV.get("brkdn_block", False))
NONBRKDN_SIZE = float(OV.get("nonbrkdn_size", 1.0))
# exp221-bridge: log_meta = entry-level causal meta logging (log-only, no
# behavior change). BRKDN map + bookscore structures isse bhi build hote
# hain taaki meta me brkdn/bs flags milein (lost-session bug-fix).
WL_BOOST = float(OV.get("wl_boost", 1.0))
# exp222 seekh-apply: watchlist-batch seekh (carriers opbelow/orb/nocsd cover ~122
# pct; non-carriers div/doji/zsup/pma_anti no-power/era-flip) ka doosra ratha —
# carrier-boost catastrophic nikla (balance-PATH destruction), ab non-carrier
# soft-size cut (state-based, seekh-endorsed). Default 1.0 = off.
NONCARRIER_SIZE = float(OV.get("noncarrier_size", 1.0))
# exp222 root-cause bridge: non-carrier cut fail ka cause-ka-cause = tags era-FLIP
# labels hain (pma_up_anti pre +696/post -137, div pre +784/post -189), era causal
# nahi — fixed cut positive-regime mass bhi kaatta hai. Bridge: causal trailing-K
# realized-PnL detector (UPDAY_ADAPT pattern) — cut SIRF jab tagged population
# currently bleed kar rahi ho. Cold-start disarmed (conservative). Default off.
NONCARRIER_ADAPT = bool(OV.get("noncarrier_adapt", False))
NONCARRIER_ADAPT_K = int(OV.get("noncarrier_adapt_k", 12))
NONCARRIER_ADAPT_SIZE = float(OV.get("noncarrier_adapt_size", 0.5))
# exp221-bridge gate: prev-day chg UP-day block (CAUSAL pdchg se). Chunk
# day-1/2 (pdchg None) = SKIP, default-0 NAHI. Default-off.
UPDAY_BLOCK = bool(OV.get("upday_block", False))
UPDAY_TH = float(OV.get("upday_th", 0.0))
# exp221-bridge adaptive variant: block UP-day entries ONLY jab trailing-K
# realized UP-day-trade PnL < 0 (regime detector, causal — sirf realized
# trades; chunk cold-start = disarmed = conservative). Default-off.
UPDAY_ADAPT = bool(OV.get("upday_adapt", False))
UPDAY_ADAPT_K = int(OV.get("upday_adapt_k", 20))
BRKDN_ON = BRKDN_BLOCK or NONBRKDN_SIZE != 1.0 or LOG_META
BRKDN_LO20 = {}
if BRKDN_ON:
    for _i, _dy in enumerate(days_seq):
        if _i >= 20:
            BRKDN_LO20[_dy] = min(day_stats[days_seq[_m]]["close"] for _m in range(_i - 20, _i))
PMA_SLOPE = {}
if LOG_META:
    for _k in range(4, len(days_seq)):
        _p1 = day_stats[days_seq[_k - 1]].get("close")
        _p4 = day_stats[days_seq[_k - 4]].get("close")
        if _p1 and _p4:
            PMA_SLOPE[days_seq[_k]] = _p1 - _p4
CRUSH_DAYS = {}
if (CRUSH_BLOCK or CRUSH_MULT != 1.0) and OV.get("iv_crush_sidecar"):
    try:
        CRUSH_DAYS = json.load(open(OV["iv_crush_sidecar"]))
    except Exception:
        CRUSH_DAYS = {}

# exp196 PREHIGH-BREAK-FADE: sidecar windows (causal, pre-market context se
# bane). Modes: block / call_block / boost-mult on entries inside window.
FADE_MODE = OV.get("fade_mode")
FADE_MULT = float(OV.get("fade_mult", 1.0))
FADE_EVENTS = {}
if FADE_MODE and OV.get("fade_sidecar"):
    try:
        FADE_EVENTS = json.load(open(OV["fade_sidecar"]))
    except Exception:
        FADE_EVENTS = {}
FADE_WINDOWS = {}
for _d, _e in FADE_EVENTS.items():
    try:
        fh = int(_e["fade"][11:13]) * 60 + int(_e["fade"][14:16])
        eh = int(_e["end"][11:13]) * 60 + int(_e["end"][14:16])
        FADE_WINDOWS[_d] = (fh, eh)
    except Exception:
        pass
BLOCKED = set()
BOOST_FTD = set()
if DD_GATE or OV.get("ftd"):
    selloff_seen = False
    for i, dy in enumerate(days_seq):
        st = day_stats[dy]
        if st.get("dd_count", 0) >= 5:
            selloff_seen = True
        if "chg" not in st:
            continue
        if DD_GATE and selloff_seen:
            BLOCKED.add(dy)
        if OV.get("ftd") and selloff_seen and st["chg"] >= 1.25 and st["hi_vol"]:
            for j in range(1, 6):
                if i + j < len(days_seq):
                    BOOST_FTD.add(days_seq[i + j])
            selloff_seen = False

if BOOST_SET:
    BOOST_FTD |= BOOST_SET

# exp419 DMA200 gate: prev-day close < 200DMA(prev200) = gate (full-history CSV; chunk-local impossible, MS#21).
DMA200_BLOCK = bool(OV.get("dma200_block", False))
DMA200_DAYS = set()
if DMA200_BLOCK:
    _d2_path = os.environ.get("HARNESS_DMA_CSV", os.path.join(%(repo)r, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
    _d2_op = gzip.open if _d2_path.endswith(".gz") else open
    with _d2_op(_d2_path, "rt") as _d2f:
        _d2r = csv.reader(_d2f)
        _d2hdr = next(_d2r)
        _d2ci = _d2hdr.index("Close") if "Close" in _d2hdr else 4
        _d2_dates, _d2_closes = [], []
        for _d2row in _d2r:
            if len(_d2row) > _d2ci and _d2row[_d2ci]:
                _d2_dates.append(_d2row[0])
                _d2_closes.append(float(_d2row[_d2ci]))
    for _d2i in range(200, len(_d2_closes)):
        if _d2_closes[_d2i - 1] < sum(_d2_closes[_d2i - 200:_d2i]) / 200.0:
            DMA200_DAYS.add(_d2_dates[_d2i])

# exp422 IV/HV boost (K5-I2 T4): net=stoch(VIX,10)-stoch(HV20,10)<-80 prevday = 2x bounce (n=297).
IVHV_MULT = float(OV.get("ivhv_mult", 1.0))
IVHV_DAYS = set()
if IVHV_MULT != 1.0:
    _iv_d, _iv_v = [], []
    with open(os.path.join(%(repo)r, "harness/data/fred_vixcls.csv")) as _ivf:
        _ivr = csv.reader(_ivf)
        next(_ivr)
        for _ivrow in _ivr:
            if len(_ivrow) >= 2 and _ivrow[1] not in (".", ""):
                _iv_d.append(_ivrow[0])
                _iv_v.append(float(_ivrow[1]))
    _x4_d, _x4_c = [], []
    _x4_path = os.environ.get("HARNESS_DMA_CSV", os.path.join(%(repo)r, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
    _x4_op = gzip.open if _x4_path.endswith(".gz") else open
    with _x4_op(_x4_path, "rt") as _x4f:
        _x4r = csv.reader(_x4f)
        _x4h = next(_x4r)
        _x4ci = _x4h.index("Close") if "Close" in _x4h else 4
        for _x4row in _x4r:
            if len(_x4row) > _x4ci and _x4row[_x4ci]:
                _x4_d.append(_x4row[0])
                _x4_c.append(float(_x4row[_x4ci]))
    _hv_list, _rets = [], []
    for _ii in range(1, len(_x4_c)):
        _rets.append(_x4_c[_ii] / _x4_c[_ii - 1] - 1.0)
        if len(_rets) >= 20:
            _a = _rets[-20:]
            _m = sum(_a) / 20.0
            _hv_list.append((_x4_d[_ii], (sum((x - _m) ** 2 for x in _a) / 19.0) ** 0.5 * 15.8745 * 100.0))
    _ivset = set(_iv_d)
    _hv_common = [(d, v) for d, v in _hv_list if d in _ivset]
    _cd = [d for d, _ in _hv_common]
    _cv = [v for _, v in _hv_common]
    _vidx = {d: i for i, d in enumerate(_iv_d)}
    _net_d, _net_v = [], []
    for _ci in range(9, len(_cd)):
        _vi = _vidx.get(_cd[_ci])
        if _vi is None or _vi < 9:
            continue
        _hw = _cv[_ci - 9:_ci + 1]
        _vw = _iv_v[_vi - 9:_vi + 1]
        _sh = (_cv[_ci] - min(_hw)) / (max(_hw) - min(_hw)) * 100.0 if max(_hw) > min(_hw) else 50.0
        _sv = (_iv_v[_vi] - min(_vw)) / (max(_vw) - min(_vw)) * 100.0 if max(_vw) > min(_vw) else 50.0
        _net_d.append(_cd[_ci])
        _net_v.append(_sv - _sh)
    for _ni in range(len(_net_d) - 1):
        if _net_v[_ni] < -80.0:
            IVHV_DAYS.add(_net_d[_ni + 1])

if BOOKSCORE_ON:
    day_pos = {dy: i for i, dy in enumerate(days_seq)}
    hi20_at = {}
    boxprev_at = {}
    pdhlc_at = {}
    for _i, _dy in enumerate(days_seq):
        if _i >= 20:
            hi20_at[_dy] = max(day_hilo[days_seq[_m]][0] for _m in range(_i - 20, _i))
        if _i >= 1:
            _pdy = days_seq[_i - 1]
            pdhlc_at[_dy] = (day_hilo[_pdy][0], day_hilo[_pdy][1], day_stats[_pdy]["close"])
            _dbx = day_box[_pdy]
            if len(_dbx) >= 12:
                boxprev_at[_dy] = (max(x[0] for x in _dbx), min(x[1] for x in _dbx))

    def bookscore(dy, ts, bar, window):
        _px, _h, _l, _c = bar.close, bar.high, bar.low, bar.close
        _m, _wd = ts.month, ts.weekday()
        _d = BOOKSCORE_DROP
        _score = 0
        if "jan" not in _d and _m == 1: _score += 1
        if "dow_mon" not in _d and _wd == 0: _score += 1
        if "q2" not in _d and 4 <= _m <= 6: _score += 1
        if "q4" not in _d and _m >= 10: _score -= 1
        if "dow_tue" not in _d and _wd == 1: _score -= 1
        if len(window) >= 13:
            _wb = window[-13:-1]
            _whi = max(b.high for b in _wb)
            _wlo = min(b.low for b in _wb)
            if "false_brk" not in _d and ((_h > _whi and _c < _whi) or (_l < _wlo and _c > _wlo)):
                _score += 1
        if len(window) >= 15:
            _cls = [b.close for b in window[-15:-1]]
            _gs, _ls = [], []
            for _x in range(1, len(_cls)):
                _ch = _cls[_x] - _cls[_x - 1]
                (_gs if _ch > 0 else _ls).append(abs(_ch))
            _ag = sum(_gs) / len(_gs) if _gs else 0.0
            _al = sum(_ls) / len(_ls) if _ls else 0.0
            _rsi = 100.0 - 100.0 / (1.0 + _ag / _al) if _al > 0 else 100.0
            if "rsi_ext" not in _d and (_rsi <= 30 or _rsi >= 70):
                _score -= 1
        _bp = boxprev_at.get(dy)
        if "box_brk" not in _d and _bp and (_h > _bp[0] or _l < _bp[1]):
            _score += 1
        _pd = pdhlc_at.get(dy)
        if "cam_H3" not in _d and _pd:
            _R = _pd[0] - _pd[1]
            if _R > 0 and abs(_px - (_pd[2] + _R * 1.1 / 4.0)) / _px <= 0.001:
                _score -= 1
        _k = day_pos.get(dy, -1)
        if "pb_mid" not in _d and _k >= 20:
            _ddp = (hi20_at[dy] - _px) / hi20_at[dy] * 100.0
            if 3.0 < _ddp <= 7.0:
                _score -= 1
        _dh = day_hilo.get(dy)
        if "pct_lo" not in _d and _dh and _dh[0] > _dh[1]:
            if (_px - _dh[1]) / (_dh[0] - _dh[1]) <= 0.3:
                _score -= 1
        return _score, _score >= 2

if (GAPUP_MULT != 1.0 or GAPUP_BLOCK) and GAPUP_DAYS:
    class GapRiskWrap(type(risk)):
        def position_size(self, premium, balance=None):
            base = super().position_size(premium, balance=balance)
            if self.day_tag in GAPUP_DAYS:
                return max(1, int(base * GAPUP_MULT)) if GAPUP_MULT > 0 else 0
            return base
    risk.__class__ = GapRiskWrap

COOLDOWN = int(OV.get("cooldown_loss", 0))

START_BAL = float(OV.get("start_balance", 10000.0))
broker = PaperBroker(starting_balance=START_BAL, leverage_proxy=8.0, underlying="BT")
if BS_TP_BRIDGE:
    _orig_buy = broker.buy_option
    def _buy_bs_bridge(contract, qty, premium, direction=None):
        res = _orig_buy(contract, qty, premium, direction)
        if res.filled and broker.position is not None and _cur_bs_bridge["bs"] is not None \
                and _cur_bs_bridge["bs"] <= BS_TP_BRIDGE_TH:
            broker.position.tp_pct_override = BS_TP_BRIDGE_TP
        return res
    broker.buy_option = _buy_bs_bridge
if TP15_VIXMIN > 0.0:
    _orig_buy15 = broker.buy_option
    def _buy_tp15_vix(contract, qty, premium, direction=None):
        res = _orig_buy15(contract, qty, premium, direction)
        if res.filled and broker.position is not None:
            _pv = _M15_VIX["fn"](dy) if _M15_VIX.get("fn") else None
            if _pv is not None and _pv >= TP15_VIXMIN:
                broker.position.tp_pct_override = TP15_VIX_TP
        return res
    broker.buy_option = _buy_tp15_vix
PUT_MAY_SZ = float(OV.get("put_may_sz", 1.0))  # 1.0 = off (EXACT-safe); May put entry size multiplier (echo-soften bridge exp297i)
PUT_MAY_VIXMAX = float(OV.get("put_may_vixmax", 0.0))  # 0.0 = off; shrink only on calm prev-VIX days (churn separator)
if PUT_MAY_SZ != 1.0:
    _orig_buy_may = broker.buy_option
    def _buy_may_sz(contract, qty, premium, direction=None):
        if "-C-" not in contract and dy[5:7] == "05":
            _may_ok = True
            if PUT_MAY_VIXMAX > 0.0:
                _pvx = _M15_VIX["fn"](dy) if _M15_VIX.get("fn") else None
                _may_ok = _pvx is not None and _pvx <= PUT_MAY_VIXMAX
            if _may_ok:
                qty = max(1, int(qty * PUT_MAY_SZ))
        return _orig_buy_may(contract, qty, premium, direction)
    broker.buy_option = _buy_may_sz
BE_LOCK_VIX = float(OV.get("be_lock_vix", 0.0))  # 0.0 = off (EXACT-safe); breakeven-lock arm on prev-VIX >= threshold (exp297i Cell-B bridge)
BE_LOCK_TRIG = float(OV.get("be_lock_trig", 2.0))  # gain-pct at which lock arms
if BE_LOCK_VIX > 0.0:
    _orig_buy_bel = broker.buy_option
    def _buy_be_lock(contract, qty, premium, direction=None):
        res = _orig_buy_bel(contract, qty, premium, direction)
        if res.filled and broker.position is not None:
            _pv = _M15_VIX["fn"](dy) if _M15_VIX.get("fn") else None
            if _pv is not None and _pv >= BE_LOCK_VIX:
                broker.position.be_lock_trigger_pct = BE_LOCK_TRIG
        return res
    broker.buy_option = _buy_be_lock
if PREM_MODEL == "real":
    from tradebot.broker.base import Quote as _Quote
    def _real_gop(contract):
        _S = broker._bars[-1].close if broker._bars else 0.0
        _m = max(1, int(_mleft_now))
        if broker.position and broker.position.contract == contract:
            _K = getattr(broker, "_real_strike", None) or _S
            if PREM_STRAD1 > 0:
                _s1m = _odx_strad1_prev(dy)
                if _s1m is None or _s1m <= 0:
                    _st = _optf_strad_prev(dy)
                else:
                    _st = _s1m / _ODX_MED_RATIO
            else:
                _st = _optf_strad_prev(dy)
            _T = _m / 98280.0
            _sig = (_prem_g(_m) * _st / (0.3989 * _T ** 0.5)) if (_st and _T > 0) else 0.0
            _sig *= PREM_SIG_SCALE
            _p = _bs_prem(_S, _K, _T, _sig, "-C-" in contract)
            return _Quote(premium=round(max(0.01, _p - PREM_SLIP * 0.5), 4))
        return _Quote(premium=round(_prem_atm(_S, _m, dy) + PREM_SLIP * 0.5, 4))
    broker.get_option_premium = _real_gop
    _orig_buy_real = broker.buy_option
    def _buy_real_strike(contract, qty, premium, direction=None):
        res = _orig_buy_real(contract, qty, premium, direction)
        if res.filled and broker._bars:
            broker._real_strike = broker._bars[-1].close
        return res
    broker.buy_option = _buy_real_strike
if ATR_SIZE_ON > 0:  # exp348: Varsity ATR-inverse sizing (Zerodha Varsity seekh, mining r3)
    _orig_buy_atr = broker.buy_option
    def _buy_atr(contract, qty, premium, direction=None):
        _aa14 = ATR14_MAP.get(dy)
        _aa252 = ATR252_MAP.get(dy)
        if _aa14 and _aa252:
            _am = _aa252 / _aa14
            _am = max(0.6, min(1.5, _am))
            qty = max(1, int(qty * _am))
        return _orig_buy_atr(contract, qty, premium, direction)
    broker.buy_option = _buy_atr
window, day = [], None
trades, trade_log, boosted = [], [], 0
open_side = None
entries_barsfriend = 0
friend_ddbreak_blocks = 0
entry_meta = None
entry_upday = False
upday_trade_pnls = []
closes_all = []
rsi_all = []
_rsi_a = _rsi_b = 0.0
_rsi_prev = None
orb_hi = orb_lo = None
orb_up_used = orb_dn_used = False
_og_hi = _og_lo = None  # exp329 ORB gate window
_og_dir = 0
_gf_cnt = 0  # exp330 gap-fill
entries_on_orb = 0
entries_gf = 0
j_in_day = 0
_mleft_now = 390  # exp339: minutes-left in session (bar close -> end), updated per bar
_bf_day = None
_bf_daycount = 0
_bf_break = False
last_trade_win = False
_exp_streak = 0  # exp326
_win_streak = 0  # exp346
_day_hi = None  # exp327 regime tracking
_prev_day_close = None  # exp328 gap tracking
_day_last_close = None
_today_open = None
_today_open_set = False
_hi_hist = []
_lo_hist = []
_rng_hist = []
_regime_chop = False
_regime_inside = False
_regime_trend = False
_exp_day_pnl = {}  # exp326
entries_on_upday = 0
entries_on_logtail = 0
entries_on_t67 = 0
entries_on_sanity = 0
entries_on_putmonth = 0
entries_on_gex = 0
nc_hist = []
entry_nc = False
entries_on_nc = 0
rsilo_hist = []
entry_rsilo = False
entry_gc = False
entries_rsilo = 0
entries_lateup = 0
entries_bsneg = 0
entries_open20 = 0
entries_dow = 0
entries_lunch = 0
entries_nr7 = 0
entries_inside = 0
entries_wstreak = 0
entries_wm = 0
entries_crashfade = 0
entries_upgap = 0
entries_andha = 0
REJECT_LOG = {}
def _rej(ts, reason):
    k = str((ts.hour * 60 + ts.minute) // 60) + "_" + reason
    REJECT_LOG[k] = REJECT_LOG.get(k, 0) + 1
entries_on_blocked = 0
entries_on_gapup = 0
entries_on_crush = 0
entries_on_flatput = 0
entries_on_rangefloor = 0
entries_greencap = 0
entries_ess = 0
_gc_day = None
_gc_calls = 0
_gc_entry = False
_eq_hist = []
_gc_pnls = []
_fvg_zones = []
_fvg_signal = None
_fvg_prev_h = None
_fvg_prev_l = None
_fvg_prev2_h = None
_fvg_prev2_l = None
_fvg_day_count = 0
_fvt_entered_bar = False
entries_fvgtouch = 0
entry_fvgtouch = False
_m15_bars = []
_m15_cur = None
_m15_bucket = None
_m15_m = -1
_m15_last_ph = None
_m15_last_pl = None
_m15_state = 0
_m15_tgt = None
_m15_sl = None
_m15_arm_m = -1
_m15_fvg_top = None
_m15_fvg_bot = None
_m15_fvg_form = -1
_m15_sig_dir = None
_m15_day_count = 0
_m15_entered_bar = False
_m15_entry_bar = -1
_m15_lvl = None
entries_m15 = 0
entry_m15 = False
_ms_bars = []
_ms_cur = None
_ms_bucket = None
_ms_last_ph = None
_ms_last_pl = None
_ms_st = 0
_ms_sweep_lo = 0.0
_ms_sweep_hi = 0.0
_ms_leg = None
_ms_entry = None
_ms_sl = 0.0
_ms_tgt = 0.0
_ms_arm_m = -1
_ms_pend = None
_ms_day_count = 0
entries_ms = 0
entry_ms = False
_ms_entry_bar = -1
_ms_lvl = None
entries_in_fade = 0
fade_blocked = 0
entries_k10 = 0
k9_scaled = 0
_k9_done = set()
entries_on_bs = 0
entries_on_vix = 0
entries_on_brkdn = 0
lock_until = -1
_day_lo = None
_day_lo_prev = None
_pos_contract = None
_sh_net = 0.0
_pos_p1530 = None
_pos_pre_lo = None
_pos_minlo = None
_pos_open_i = -1
bar_i = 0
peak, equity, max_dd = START_BAL, START_BAL, 0.0
_h8_pc = None
_h8_spike_dn = False
entries_h8 = 0
_vix_dy = None
_vix_flag = False
_vix_prsi = 0.0
entries_vix = 0
vixr_blocks = 0
for bar in bars:
    ts = naive(bar.timestamp)
    bar_i += 1
    dy = ts.strftime("%%Y-%%m-%%d")
    if day != ts.date():
        day = ts.date()
        risk.day_tag = dy
        risk.reset_day()
        orb_hi = orb_lo = None
        orb_up_used = orb_dn_used = False
        _og_hi = _og_lo = None  # exp329
        _og_dir = 0
        _gf_cnt = 0  # exp330
        j_in_day = 0
        _fvg_zones = []
        _fvg_signal = None
        _fvg_prev_h = None
        _fvg_prev_l = None
        _fvg_prev2_h = None
        _fvg_prev2_l = None
        _fvg_day_count = 0
        _fvt_entered_bar = False
        _m15_day_count = 0
        _m15_entered_bar = False
        _m15_sig_dir = None
        _ms_day_count = 0
        _rf_hi = None
        _rf_lo = None
        if _day_hi is not None and _day_lo is not None:  # exp327 regime
            _rng_hist.append(_day_hi - _day_lo)
            _hi_hist.append(_day_hi)
            _lo_hist.append(_day_lo)
            if len(_rng_hist) > 6:
                _rng_hist.pop(); _hi_hist.pop(); _lo_hist.pop()
            if len(_rng_hist) >= 6:
                _yst = _rng_hist[-1]
                _avg5 = sum(_rng_hist[-6:-1]) / 5.0
                _regime_chop = _yst < REGIME_CT * _avg5
                _regime_trend = _yst > REGIME_ET * _avg5
                _regime_inside = (_hi_hist[-1] < _hi_hist[-2]) and (_lo_hist[-1] > _lo_hist[-2])
        _prev_day_close = _day_last_close  # exp328
        _today_open_set = False
        _day_hi = None
        _day_lo = None
    _day_lo_prev = _day_lo
    _day_lo = bar.low if _day_lo is None else min(_day_lo, bar.low)
    _day_hi = bar.high if _day_hi is None else max(_day_hi, bar.high)
    _day_last_close = bar.close  # exp328
    if not _today_open_set:
        _today_open = bar.open  # exp328
        _today_open_set = True
    window.append(bar)
    j_in_day += 1
    _mleft_now = (day_stats.get(dy, {}).get("nbars", 0) - j_in_day) * 5  # exp339: per-bar minutes-left
    if H8_VOLSPIKE:
        _h8_base = H8_BASELINE.get(dy, {}).get(str(ts.hour * 60 + ts.minute))
        _h8_spike_dn = bool(_h8_base is not None and _h8_pc is not None and bar.close < _h8_pc and bar.volume >= H8_SPIKE * _h8_base)
    _h8_pc = bar.close
    if VIXRSI_ON and dy != _vix_dy:
        _vix_dy = dy
        _vd = VIXRSI_DAYS.get(dy)
        _vix_rsi = float(_vd.get("rsi2", 0.0)) if _vd else 0.0
        _vix_flag = bool(_vix_rsi > VIXRSI_HI and _vd is not None and _vd.get("ma_ok") and (not VIXRSI_XONLY or _vix_prsi <= VIXRSI_HI))
        _vix_prsi = _vix_rsi
    if PUT_RANGEFLOOR > 0.0 or SANITY_BLOCK:
        _rf_c = bar.close
        _rf_hi = _rf_c if _rf_hi is None else max(_rf_hi, _rf_c)
        _rf_lo = _rf_c if _rf_lo is None else min(_rf_lo, _rf_c)
    closes_all.append(bar.close)
    if _rsi_prev is not None:
        _ch = bar.close - _rsi_prev
        _rsi_a = (_rsi_a * 13.0 + max(_ch, 0.0)) / 14.0
        _rsi_b = (_rsi_b * 13.0 + max(-_ch, 0.0)) / 14.0
        _rsi_v = 100.0 if _rsi_b == 0 else 100.0 - 100.0 / (1.0 + _rsi_a / _rsi_b)
    else:
        _rsi_v = None
    _rsi_prev = bar.close
    rsi_all.append(_rsi_v)
    if j_in_day <= 6:
        orb_hi = bar.high if orb_hi is None else max(orb_hi, bar.high)
        orb_lo = bar.low if orb_lo is None else min(orb_lo, bar.low)
    if ORB_GATE:  # exp329
        if j_in_day <= ORB_GATE_BARS:
            _og_hi = bar.high if _og_hi is None else max(_og_hi, bar.high)
            _og_lo = bar.low if _og_lo is None else min(_og_lo, bar.low)
        if j_in_day == ORB_GATE_BARS and _today_open is not None:
            _og_dir = 1 if bar.close > _today_open else (-1 if bar.close < _today_open else 0)
    if FVG_TOUCH_ON:
        _fvt_entered_bar = False
        if _fvg_prev2_h is not None and bar.low > _fvg_prev2_h:
            _fvg_zones.append(dict(top=bar.low, bot=_fvg_prev2_h, expire=bar_i + 24, created=bar_i, min_low=None, used=False))
            if len(_fvg_zones) > 10:
                _fvg_zones.pop(0)
        for _fz in _fvg_zones:
            if _fz["used"] or bar_i <= _fz["created"] or bar_i > _fz["expire"]:
                continue
            if bar.low <= _fz["top"]:
                _fz["min_low"] = bar.low if _fz["min_low"] is None else min(_fz["min_low"], bar.low)
                _fz["mid"] = _fz["bot"] + 0.5 * (_fz["top"] - _fz["bot"])
                if _fz["min_low"] <= _fz["mid"]:
                    _fz["used"] = True
                elif _fvg_signal is None:
                    _fvg_signal = _fz
        _fvg_zones = [z for z in _fvg_zones if z["expire"] > bar_i and not z["used"]]
        _fvg_prev2_h = _fvg_prev_h
        _fvg_prev2_l = _fvg_prev_l
        _fvg_prev_h = bar.high
        _fvg_prev_l = bar.low
    if M15_ON:
        _m15_entered_bar = False
        _m15_slot = (ts.hour * 60 + ts.minute) // 15
        if _m15_cur is None or _m15_slot != _m15_bucket:
            if _m15_cur is not None:
                _m15_bars.append(list(_m15_cur))
                _m15_m += 1
                _mb = _m15_bars
                _mm = len(_mb) - 1
                if _mm >= 2 * M15_K:
                    _mj = _mm - M15_K
                    _mh = _mb[_mj][1]
                    if _mh > max(_mb[_z][1] for _z in range(_mj - M15_K, _mj)) and _mh > max(_mb[_z][1] for _z in range(_mj + 1, _mj + M15_K + 1)):
                        _m15_last_ph = (_mj, _mh)
                    _ml = _mb[_mj][2]
                    if _ml < min(_mb[_z][2] for _z in range(_mj - M15_K, _mj)) and _ml < min(_mb[_z][2] for _z in range(_mj + 1, _mj + M15_K + 1)):
                        _m15_last_pl = (_mj, _ml)
                if _m15_state == 0 and _m15_last_ph is not None and _m15_last_pl is not None:
                    _m15_c = _mb[_mm][3]
                    _m15_cp = _mb[_mm - 1][3] if _mm > 0 else None
                    if _m15_c > _m15_last_ph[1] and not (_m15_cp is not None and _m15_cp > _m15_last_ph[1]):
                        if _m15_last_pl[1] < _m15_last_ph[1]:
                            _m15_state = 1
                            _m15_tgt = _m15_last_ph[1]
                            _m15_sl = _m15_last_pl[1]
                            _m15_arm_m = _mm
                            _m15_fvg_top = _m15_fvg_bot = None
                            _m15_fvg_form = -1
                    elif _m15_c < _m15_last_pl[1] and not (_m15_cp is not None and _m15_cp < _m15_last_pl[1]):
                        if _m15_last_ph[1] > _m15_last_pl[1]:
                            _m15_state = 1
                            _m15_tgt = _m15_last_pl[1]
                            _m15_sl = _m15_last_ph[1]
                            _m15_arm_m = _mm
                            _m15_fvg_top = _m15_fvg_bot = None
                            _m15_fvg_form = -1
                elif _m15_state == 1:
                    _m15_bull = _m15_sl < _m15_tgt
                    if (_m15_bull and _mb[_mm][3] < _m15_sl) or ((not _m15_bull) and _mb[_mm][3] > _m15_sl):
                        _m15_state = 0
                    else:
                        if _mm - 2 >= _m15_arm_m:
                            if _m15_bull and _mb[_mm][2] > _mb[_mm - 2][1]:
                                _m15_fvg_top = _mb[_mm][2]
                                _m15_fvg_bot = _mb[_mm - 2][1]
                                _m15_fvg_form = _mm
                            elif (not _m15_bull) and _mb[_mm][1] < _mb[_mm - 2][2]:
                                _m15_fvg_bot = _mb[_mm][1]
                                _m15_fvg_top = _mb[_mm - 2][2]
                                _m15_fvg_form = _mm
            _m15_cur = [bar.open, bar.high, bar.low, bar.close]
            _m15_bucket = _m15_slot
        else:
            _m15_cur[1] = max(_m15_cur[1], bar.high)
            _m15_cur[2] = min(_m15_cur[2], bar.low)
            _m15_cur[3] = bar.close
        if _m15_state == 1 and _m15_fvg_top is not None and _m15_sig_dir is None:
            _m15_bull = _m15_sl < _m15_tgt
            if _m15_bull and bar.low <= _m15_fvg_top and bar.low > _m15_sl and bar.close > _m15_sl:
                if (M15_SIDE in ("both", "bull")) and (not M15_CLEAN or bar.low > _m15_fvg_bot):
                    _m15_sig_dir = "bull"
            elif (not _m15_bull) and bar.high >= _m15_fvg_bot and bar.high < _m15_sl and bar.close < _m15_sl:
                if (M15_SIDE in ("both", "bear")) and (not M15_CLEAN or bar.high < _m15_fvg_top):
                    _m15_sig_dir = "bear"
    if MS_ON:
        _ms_slot = (ts.hour * 60 + ts.minute) // 15
        if _ms_cur is None or _ms_slot != _ms_bucket:
            if _ms_cur is not None:
                _ms_bars.append(list(_ms_cur))
                _mbb = _ms_bars
                _mmi = len(_mbb) - 1
                _mcc = _mbb[_mmi][3]
                _mhh = _mbb[_mmi][1]
                _mll = _mbb[_mmi][2]
                if _ms_st == 0:
                    if _ms_last_pl is not None and _mll < _ms_last_pl:
                        _ms_st = 1
                        _ms_sweep_lo = _mll
                        _ms_sweep_hi = _mhh
                        _ms_leg = _ms_last_ph if (_ms_last_ph is not None and _ms_last_ph > _mll) else None
                    elif _ms_last_ph is not None and _mhh > _ms_last_ph:
                        _ms_st = 2
                        _ms_sweep_hi = _mhh
                        _ms_sweep_lo = _mll
                        _ms_leg = _ms_last_pl if (_ms_last_pl is not None and _ms_last_pl < _mhh) else None
                elif _ms_st == 1:
                    if _mcc < _ms_sweep_lo:
                        _ms_st = 0
                    elif _mcc > _ms_sweep_hi:
                        if _ms_leg is not None and _ms_leg > _mhh:
                            _lg = _ms_leg - _ms_sweep_lo
                            if _lg > 0:
                                _ms_entry = _mhh - MS_FIB * (_mhh - _ms_sweep_lo)
                                _ms_sl = _ms_sweep_lo
                                _ms_tgt = _ms_leg + MS_TP * _lg
                                _ms_arm_m = _mmi
                                _ms_st = 3
                        else:
                            _ms_st = 0
                elif _ms_st == 2:
                    if _mcc > _ms_sweep_hi:
                        _ms_st = 0
                    elif _mcc < _ms_sweep_lo:
                        if _ms_leg is not None and _ms_leg < _mll:
                            _lg = _ms_sweep_hi - _ms_leg
                            if _lg > 0:
                                _ms_entry = _mll + MS_FIB * (_ms_sweep_hi - _mll)
                                _ms_sl = _ms_sweep_hi
                                _ms_tgt = _ms_leg - MS_TP * _lg
                                _ms_arm_m = _mmi
                                _ms_st = 4
                        else:
                            _ms_st = 0
                elif _ms_st == 3:
                    if _mcc < _ms_sl or _mmi - _ms_arm_m > MS_FILL_TO:
                        _ms_st = 0
                    elif _mll <= _ms_entry and _mll > _ms_sl:
                        if MS_SIDE in ("both", "bull"):
                            _ms_pend = dict(d="bull", e=_ms_entry, sl=_ms_sl, tg=_ms_tgt, arm=bar_i)
                        _ms_st = 0
                elif _ms_st == 4:
                    if _mcc > _ms_sl or _mmi - _ms_arm_m > MS_FILL_TO:
                        _ms_st = 0
                    elif _mhh >= _ms_entry and _mhh < _ms_sl:
                        if MS_SIDE in ("both", "bear"):
                            _ms_pend = dict(d="bear", e=_ms_entry, sl=_ms_sl, tg=_ms_tgt, arm=bar_i)
                        _ms_st = 0
                if _mmi >= 2 * MS_K:
                    _mkj = _mmi - MS_K
                    _khi = _mbb[_mkj][1]
                    if _khi > max(_mbb[_z][1] for _z in range(_mkj - MS_K, _mkj)) and _khi > max(_mbb[_z][1] for _z in range(_mkj + 1, _mkj + MS_K + 1)):
                        _ms_last_ph = _khi
                    _kli = _mbb[_mkj][2]
                    if _kli < min(_mbb[_z][2] for _z in range(_mkj - MS_K, _mkj)) and _kli < min(_mbb[_z][2] for _z in range(_mkj + 1, _mkj + MS_K + 1)):
                        _ms_last_pl = _kli
            _ms_cur = [bar.open, bar.high, bar.low, bar.close]
            _ms_bucket = _ms_slot
        else:
            _ms_cur[1] = max(_ms_cur[1], bar.high)
            _ms_cur[2] = min(_ms_cur[2], bar.low)
            _ms_cur[3] = bar.close
    broker.feed_bars(window)
    pos = broker.open_position()
    if pos:
        q = broker.get_option_premium(pos.contract)
        if pos.contract != _pos_contract:
            _pos_contract = pos.contract
            _pos_pre_lo = _day_lo_prev
            _pos_minlo = bar.low
            _pos_open_i = bar_i
            _pos_p1530 = None
            _pos_mleft_e = (day_stats.get(dy, {}).get("nbars", 0) - j_in_day) * 5 if THETA_AWARE else None
            _pos_strike = round(bar.close) if EOD_SETTLE == "intrinsic" else None  # exp338: SPY $1 strike grid, entry-spot se
        else:
            _pos_minlo = bar.low if _pos_minlo is None else min(_pos_minlo, bar.low)
        if REAL_R2_MARK and _pos_p1530 is None:  # exp335: 15:30-zone me pehla synthetic premium = real-1530 anchor
            _nbt3 = day_stats.get(dy, {}).get("nbars", 0)
            if _nbt3 > 0 and j_in_day >= _nbt3 - 6:
                _pos_p1530 = q.premium
        reason = None
        if entry_m15 and _m15_lvl is not None:
            _m_dir, _m_tgt, _m_sl = _m15_lvl
            if _m_dir == "bull":
                if bar.low <= _m_sl:
                    reason = "m15_sl"
                elif bar.high >= _m_tgt:
                    reason = "m15_tgt"
            else:
                if bar.high >= _m_sl:
                    reason = "m15_sl"
                elif bar.low <= _m_tgt:
                    reason = "m15_tgt"
        if not reason and M15_TIMEOUT > 0 and entry_m15 and _m15_entry_bar >= 0 and bar_i - _m15_entry_bar >= M15_TIMEOUT:
            reason = "m15_to"
        if not reason and entry_ms and _ms_lvl is not None:
            _xs_dir, _xs_tgt, _xs_sl = _ms_lvl
            if _xs_dir == "bull":
                if bar.low <= _xs_sl:
                    reason = "ms_sl"
                elif bar.high >= _xs_tgt:
                    reason = "ms_tgt"
            else:
                if bar.high >= _xs_sl:
                    reason = "ms_sl"
                elif bar.low <= _xs_tgt:
                    reason = "ms_tgt"
        if not reason and MS_HOLD > 0 and entry_ms and _ms_entry_bar >= 0 and bar_i - _ms_entry_bar >= MS_HOLD:
            reason = "ms_to"
        if not reason and CUT1530_BARS > 0:  # exp334 real-data bridge: din ke last-X-bars me sab flat (theta-bleed zone)
            _nbt = day_stats.get(dy, {}).get("nbars", 0)
            _cok = True
            if CUT1530_VIX > 0.0:
                _pv10 = _prior_vix(dy)
                _cok = _pv10 is not None and _pv10 > CUT1530_VIX
            if _cok and _nbt > 0 and (j_in_day >= _nbt - CUT1530_BARS):
                reason = "cut1530"
        if not reason and EOD_SETTLE in ("synth", "intrinsic"):  # exp337/338: 0DTE EOD settlement — din ke last bar pe force-close (overnight carry = phantom)
            _nbt6 = day_stats.get(dy, {}).get("nbars", 0)
            if _nbt6 > 0 and j_in_day >= _nbt6:
                reason = "eod_settle"
        if not reason and EXIT_IMPL_K > 0.0 and _today_open:  # exp348: implied-move exit (real strad1_prev, optionsDX)
            _s1x = _odx_strad1_prev(dy)
            if _s1x and _s1x > 0:
                _mvx = (bar.close / _today_open - 1.0) * 100.0
                _impx = _s1x * 100.0 * EXIT_IMPL_K
                if ("-C-" in pos.contract and _mvx >= _impx) or ("-P-" in pos.contract and _mvx <= -_impx):
                    reason = "exit_implied"
        if not reason:
            reason = s.should_exit(pos, window, q.premium)
        if not reason and K9_TP1 > 0.0 and pos.qty > 1:  # exp316 K9 multi-target scaling-out
            _k9key = (pos.contract, str(pos.entry_time))
            if _k9key not in _k9_done and bar.high >= pos.entry_premium * (1.0 + K9_TP1 / 100.0):
                _k9r = broker.sell_option(pos.contract, pos.qty // 2, partial=True)
                if _k9r.filled:
                    _k9_done.add(_k9key)
                    _k9pnl = (_k9r.premium - pos.entry_premium) * 100 * _k9r.qty
                    risk.record_trade_close(_k9pnl)
                    equity += _k9pnl
                    peak = max(peak, equity)
                    max_dd = min(max_dd, (equity - peak) / peak * 100)
                    trades.append(_k9pnl)
                    k9_scaled += 1
        if not reason and PUT_NOLOW_EXIT and open_side == "put" and _pos_pre_lo is not None \
                and bar_i - _pos_open_i >= PUT_NOLOW_BARS and _pos_minlo >= _pos_pre_lo:
            _nl_ok = True
            if PUT_NOLOW_VIXMAX > 0.0:
                _pvx = _M15_VIX["fn"](dy) if _M15_VIX.get("fn") else None
                _nl_ok = _pvx is not None and _pvx <= PUT_NOLOW_VIXMAX
            if _nl_ok:
                reason = "put_nolow"
        if not reason and entry_rsilo:
            _upnl = (q.premium - pos.entry_premium) * 100.0 * pos.qty
            if RSILO_SL is not None and _upnl <= -RSILO_SL:
                reason = "rsilo_sl"
            elif RSILO_TP is not None and _upnl >= RSILO_TP:
                reason = "rsilo_tp"
        if reason:
            res = broker.sell_option(pos.contract, pos.qty)
            _sh_trade_pnl = None
            if res.filled:
                if EOD_SETTLE == "intrinsic" and reason == "eod_settle" and _pos_strike is not None \
                        and open_side in ("call", "put"):  # exp338: EXACT intrinsic settlement (strike-tracked)
                    res.premium = max(0.0, (bar.close - _pos_strike) if open_side == "call" else (_pos_strike - bar.close))
                pnl = (res.premium - pos.entry_premium) * 100 * res.qty
                _sh_fill = None
                if THETA_AWARE and not (reason == "eod_settle" and EOD_SETTLE == "intrinsic") \
                        and open_side in ("call", "put") and _pos_mleft_e is not None \
                        and naive(pos.entry_time).date() == ts.date():  # 0DTE: cross-day carries ko theta-mark nahi (alag ginenge)
                    _ths = "C" if open_side == "call" else "P"
                    _nbt5 = day_stats.get(dy, {}).get("nbars", 0)
                    _mleft_x = (_nbt5 - j_in_day) * 5 if _nbt5 > 0 else None
                    if _mleft_x is not None:
                        _thx = _theta_at(_ths, _mleft_x)
                        _the = _theta_at(_ths, _pos_mleft_e)
                        if _thx > 0 and _the > 0:
                            _sh_fill = max(0.01, res.premium * (_thx / _the))
                if REAL_R2_MARK and dy in _r2map and open_side in ("call", "put") \
                        and _pos_p1530 is not None:
                    _nbt4 = day_stats.get(dy, {}).get("nbars", 0)
                    if _nbt4 > 0 and j_in_day >= _nbt4:  # exp335: final-bar exit -> REAL shadow mark = synth-1530 x (1+r2_real)
                        _r2v = _r2map[dy].get("C" if open_side == "call" else "P")
                        if _r2v is not None:
                            _sh_fill = max(0.01, _pos_p1530 * (1.0 + _r2v))
                if _sh_fill is not None:  # exp336: SHADOW book — decisions synthetic pe, theta-marked pnl alag (koi path-divergence nahi)
                    _sh_pnl = (_sh_fill - pos.entry_premium) * 100 * res.qty
                    _sh_net += (_sh_pnl - pnl)
                    _sh_trade_pnl = _sh_pnl
                risk.record_trade_close(pnl)
                equity += pnl
                peak = max(peak, equity)
                max_dd = min(max_dd, (equity - peak) / peak * 100)
                trades.append(pnl)
                last_trade_win = pnl > 0
                _exp_streak = 0 if pnl > 0 else _exp_streak + 1  # exp326
                _win_streak = _win_streak + 1 if pnl > 0 else 0  # exp346
                _exp_day_pnl[dy] = _exp_day_pnl.get(dy, 0.0) + pnl  # exp326
                if entry_upday:
                    upday_trade_pnls.append(pnl)
                    entry_upday = False
                if entry_nc:
                    nc_hist.append(pnl)
                    entry_nc = False
                if entry_rsilo:
                    rsilo_hist.append(pnl)
                    entry_rsilo = False
                if entry_gc:
                    _gc_pnls.append(pnl)
                    entry_gc = False
                if entry_fvgtouch:
                    entry_fvgtouch = False
                if entry_m15:
                    entry_m15 = False
                    _m15_lvl = None
                if entry_ms:
                    entry_ms = False
                    _ms_lvl = None
                _es = (s._exit_state.get(pos.contract, {}) or {})
                trade_log.append(dict(ts=dy, pnl=round(pnl, 2), side=open_side,
                                      bars=_es.get("bars"),
                                      qty=pos.qty, prem=round(pos.entry_premium, 2),
                                      reason=str(reason),
                                      peak_pct=round(((_es.get("peak") or pos.entry_premium) / pos.entry_premium - 1.0) * 100.0, 1),
                                      etime=str(pos.entry_time),
                                      **(dict(shpnl=round(_sh_trade_pnl, 2)) if _sh_trade_pnl is not None else {}),
                                      **(entry_meta or {})))
                entry_meta = None
                if COOLDOWN and pnl < 0:
                    lock_until = max(lock_until, bar_i + COOLDOWN)
    else:
        blocked_now = (DD_GATE and dy in BLOCKED)
        if DAILY_STOP_PNL:  # exp326 + exp328 spike-relax
            _dsl = DAILY_STOP_PNL
            if DAILY_STOP_SPIKE != 0.0:
                _vi3 = _bisect.bisect_left(_vc_dates, dy) - 1
                if _vi3 >= 0 and _vix_chg[_vc_dates[_vi3]] >= 8.0:
                    _dsl = DAILY_STOP_SPIKE
            if _exp_day_pnl.get(dy, 0.0) <= _dsl:
                _rej(ts, "daily_stop")
                continue
        if REGIME_VETO_MODE == 'contract' and _regime_chop:  # exp327
            _rej(ts, "regime_chop")
            continue
        if REGIME_VETO_MODE == 'inside' and _regime_inside:  # exp327
            _rej(ts, "regime_inside")
            continue
        if REGIME_VETO_MODE == 'trend' and _regime_trend:  # exp327: skip after big-range (expensive premium) day
            _rej(ts, "regime_trend")
            continue
        if VIX_SPIKE_MIN:  # exp328: buy-fear gate (prior-day VIX change, causal)
            _vi = _bisect.bisect_left(_vc_dates, dy) - 1
            _vprev = _vix_chg[_vc_dates[_vi]] if _vi >= 0 else 0.0
            if _vprev < VIX_SPIKE_MIN:
                _rej(ts, "vix_spike")
                continue
        if GAP_MODE and _prev_day_close:  # exp328: gap-down opens only
            _gap_pct = (_today_open / _prev_day_close - 1.0) * 100.0
            if GAP_MODE == 'down' and _gap_pct >= 0.0:
                _rej(ts, "gap_not_down")
                continue
            if GAP_MODE == 'down30' and _gap_pct > -0.3:
                _rej(ts, "gap_not_down30")
                continue
        if IVP_MIN or IVP_MAX or GEX_SIGN or D0S_MIN or EM0_MIN or TSR_MIN or TSR_MAX or TH_MIN or TH_MAX:  # exp331/333 options-chain day gate (prev-day EOD, causal)
            _oi = _bisect.bisect_left(_of_dates, dy) - 1
            _of = _optf[_of_dates[_oi]] if _oi >= 0 else None
            if _of is None:
                _rej(ts, "opt_nodata")
                continue
            if IVP_MIN and (_of.get('ivp') is None or _of['ivp'] < IVP_MIN):
                _rej(ts, "ivp_min")
                continue
            if IVP_MAX and (_of.get('ivp') is None or _of['ivp'] > IVP_MAX):
                _rej(ts, "ivp_max")
                continue
            if GEX_SIGN and _of.get('gex') is not None:
                if GEX_SIGN == 'pos' and _of['gex'] <= 0:
                    _rej(ts, "gex_pos")
                    continue
                if GEX_SIGN == 'neg' and _of['gex'] >= 0:
                    _rej(ts, "gex_neg")
                    continue
            if D0S_MIN and (_of.get('d0s') is None or _of['d0s'] < D0S_MIN):
                _rej(ts, "d0s_min")
                continue
            if EM0_MIN and (_of.get('em0') is None or _of['em0'] < EM0_MIN):
                _rej(ts, "em0_min")
                continue
            if TSR_MIN and (_of.get('tsr') is None or _of['tsr'] < TSR_MIN):
                _rej(ts, "tsr_min")
                continue
            if TSR_MAX and (_of.get('tsr') is None or _of['tsr'] > TSR_MAX):
                _rej(ts, "tsr_max")
                continue
            if TH_MIN and (_of.get('th30') is None or _of['th30'] < TH_MIN):
                _rej(ts, "th_min")
                continue
            if TH_MAX and (_of.get('th30') is None or _of['th30'] > TH_MAX):
                _rej(ts, "th_max")
                continue
        if YFTS_MIN or YFTS_MAX or YFVR_MIN or YFVR_MAX or YFSKEW_MIN or YFSKEW_MAX:  # exp350 index vol-family gate (prev-day close, causal; nodata passes)
            _yi = _bisect.bisect_left(_yf_dates, dy) - 1
            _yf = _yff[_yf_dates[_yi]] if _yi >= 0 else None
            if _yf is not None:
                if YFTS_MIN and _yf['ts_ratio'] < YFTS_MIN:
                    _rej(ts, "yfts_min")
                    continue
                if YFTS_MAX and _yf['ts_ratio'] > YFTS_MAX:
                    _rej(ts, "yfts_max")
                    continue
                if YFVR_MIN and _yf['vvol_ratio'] < YFVR_MIN:
                    _rej(ts, "yfvr_min")
                    continue
                if YFVR_MAX and _yf['vvol_ratio'] > YFVR_MAX:
                    _rej(ts, "yfvr_max")
                    continue
                if YFSKEW_MIN and (_yf.get('skew') is None or _yf['skew'] < YFSKEW_MIN):
                    _rej(ts, "yfskew_min")
                    continue
                if YFSKEW_MAX and (_yf.get('skew') is None or _yf['skew'] > YFSKEW_MAX):
                    _rej(ts, "yfskew_max")
                    continue
        if COOLDOWN and bar_i <= lock_until:
            _rej(ts, "cooldown")
            continue
        pf, nf = fracs_for(bar.timestamp)
        s.breadth_pos_frac = pf
        s.breadth_neg_frac = nf
        if (POCKET_VIXMIN > 0.0 or POCKET_VIXMAX > 0.0) and _M15_VIX["fn"] is not None:
            _pv = _M15_VIX["fn"](dy)
            s.pocket_vix_regime = (_pv is not None and _pv >= POCKET_VIXMIN
                                   and (POCKET_VIXMAX <= 0.0 or _pv <= POCKET_VIXMAX))
        if FVG_TOUCH_ON and _fvg_signal is not None and _fvg_day_count < FVG_TOUCH_MAX and (FVG_BPMIN <= 0.0 or (pf or 0.0) >= FVG_BPMIN):
            _fvt_block = (COOLDOWN and bar_i <= lock_until) or not risk.can_enter()
            if not _fvt_block and j_in_day >= 3:
                _ft2 = broker.pick_contract("BT", Direction.CALL)
                _ftq = broker.get_option_premium(_ft2)
                _ftqty = int(risk.position_size(_ftq.premium, balance=broker.balance))
                if FVG_TOUCH_SIZE != 1.0 and _ftqty > 0:
                    _ftqty = max(1, int(_ftqty * FVG_TOUCH_SIZE))
                if _ftqty > 0 and broker.buy_option(_ft2, _ftqty, _ftq.premium).filled:
                    open_side = "call"
                    entry_upday = False
                    entry_nc = False
                    entry_rsilo = False
                    entry_gc = False
                    entry_fvgtouch = True
                    entries_fvgtouch += 1
                    _fvg_day_count += 1
                    _fvg_signal["used"] = True
                    _fvt_entered_bar = True
                    if LOG_META:
                        entry_meta = dict(pdchg=PDCHG.get(dy), tod=ts.hour * 60 + ts.minute, fvt=True)
                    if dy in BOOST_FTD:
                        boosted += 1
            _fvg_signal = None
        elif M15_ON and _m15_sig_dir is not None and _m15_day_count < M15_MAX:
            _m15_block = (COOLDOWN and bar_i <= lock_until) or not risk.can_enter() or (M15_DDPAUSE > 0.0 and equity < peak * (1.0 - M15_DDPAUSE))
            if not _m15_block and M15_VIXMIN > 0.0 and _M15_VIX["fn"] is not None:
                _mv = _M15_VIX["fn"](dy)
                _m15_block = _mv is not None and _mv < M15_VIXMIN
            if not _m15_block and j_in_day >= 3:
                _m15_dc = Direction.CALL if _m15_sig_dir == "bull" else Direction.PUT
                _m15_c2 = broker.pick_contract("BT", _m15_dc)
                _m15_q = broker.get_option_premium(_m15_c2)
                _m15_qty = int(risk.position_size(_m15_q.premium, balance=broker.balance))
                if M15_SIZE != 1.0 and _m15_qty > 0:
                    _m15_qty = max(1, int(_m15_qty * M15_SIZE))
                if _m15_qty > 0 and broker.buy_option(_m15_c2, _m15_qty, _m15_q.premium).filled:
                    open_side = "call" if _m15_sig_dir == "bull" else "put"
                    entry_upday = False
                    entry_nc = False
                    entry_rsilo = False
                    entry_gc = False
                    entry_fvgtouch = False
                    entry_m15 = True
                    entries_m15 += 1
                    _m15_day_count += 1
                    _m15_entered_bar = True
                    _m15_entry_bar = bar_i
                    _m15_lvl = (_m15_sig_dir, _m15_tgt, _m15_sl)
                    if LOG_META:
                        entry_meta = dict(pdchg=PDCHG.get(dy), tod=ts.hour * 60 + ts.minute, m15=True)
                    _m15_state = 0
            _m15_sig_dir = None
        elif MS_ON and _ms_pend is not None:
            _pd = _ms_pend["d"]
            if (_pd == "bull" and bar.close < _ms_pend["sl"]) or (_pd == "bear" and bar.close > _ms_pend["sl"]) or bar_i - _ms_pend["arm"] > MS_FILL_TO * 4:
                _ms_pend = None
            elif _ms_day_count < MS_MAX and j_in_day >= 3 and risk.can_enter() and not (COOLDOWN and bar_i <= lock_until) and (MODULE_VIXPCTL <= 0.0 or _vix_pctl_ok(dy, MODULE_VIXPCTL)) and (not MS_NOFALL or (day_stats.get(dy, {}).get("open") or 0) > 0 and bar.close / day_stats[dy]["open"] - 1.0 >= -0.01) and (MS_BPMIN <= 0.0 or (pf or 0.0) >= MS_BPMIN) and (MS_BPMAX <= 0.0 or (pf or 0.0) <= MS_BPMAX):
                _fill = False
                if _pd == "bull" and bar.low <= _ms_pend["e"] and bar.low > _ms_pend["sl"]:
                    _fill = True
                elif _pd == "bear" and bar.high >= _ms_pend["e"] and bar.high < _ms_pend["sl"]:
                    _fill = True
                if _fill:
                    _xs_dc = Direction.CALL if _pd == "bull" else Direction.PUT
                    _xs_c2 = broker.pick_contract("BT", _xs_dc)
                    _xs_q = broker.get_option_premium(_xs_c2)
                    _xs_qty = int(risk.position_size(_xs_q.premium, balance=broker.balance))
                    if MS_SIZE != 1.0 and _xs_qty > 0:
                        _xs_qty = max(1, int(_xs_qty * MS_SIZE))
                    if _xs_qty > 0 and broker.buy_option(_xs_c2, _xs_qty, _xs_q.premium).filled:
                        open_side = "call" if _pd == "bull" else "put"
                        entry_upday = False
                        entry_nc = False
                        entry_rsilo = False
                        entry_gc = False
                        entry_fvgtouch = False
                        entry_m15 = False
                        entry_ms = True
                        entries_ms += 1
                        _ms_day_count += 1
                        _ms_entry_bar = bar_i
                        _ms_lvl = (_pd, _ms_pend["tg"], _ms_pend["sl"])
                        if LOG_META:
                            entry_meta = dict(pdchg=PDCHG.get(dy), tod=ts.hour * 60 + ts.minute, ms=True)
                    _ms_pend = None
        if S2 is not None:
            S2.breadth_pos_frac = pf
            S2.breadth_neg_frac = nf
        dd = s.entry_signal(window)
        dd2_probe = None
        if S2 is not None:
            dd2_probe = S2.entry_signal(window)
        _rsilo_rec = False
        if dd is None and dd2_probe is not None:
            _gate_ok = True
            if RSILO_GATE == "orb":
                _gate_ok = bool(orb_lo is not None and bar.close < orb_lo
                                and not orb_dn_used and j_in_day >= 7
                                and dd2_probe.value == "put")
            elif RSILO_GATE == "opbelow":
                _dopen_g = day_stats.get(dy, {}).get("open")
                _gate_ok = bool(_dopen_g is not None and bar.close < _dopen_g)
            if _gate_ok:
                _ok = False
                if RSILO_GATE:
                    _ok = True
                elif RSILO_SOFT_ON:
                    _ok = True
                elif RSILO_ADAPT and len(rsilo_hist) >= RSILO_ADAPT_K and sum(rsilo_hist[-RSILO_ADAPT_K:]) > 0:
                    _ok = True
                if _ok:
                    dd = dd2_probe
                    _rsilo_rec = True
                    entries_rsilo += 1
        _bf_entry = False
        _gc_entry = False
        if dy != _gc_day:
            _gc_day = dy
            _gc_calls = 0
        if dy != _bf_day:
            _bf_day = dy
            _bf_daycount = 0
        if BARSFRIEND_DDBREAK > 0.0:
            if equity < peak * (1.0 - BARSFRIEND_DDBREAK):
                _bf_break = True
            elif equity >= peak:
                _bf_break = False
        if dd is None and BARSFRIEND and len(window) >= 2:
            _fb1, _fb2 = window[-2], window[-1]
            if _fb1.close < _fb1.open and _fb2.close < _fb2.open:
                _bf_ok = True
                if BARSFRIEND_UPDAY:
                    _dopen_b = day_stats.get(dy, {}).get("open")
                    _bf_ok = bool(_dopen_b is not None and _fb2.close > _dopen_b)
                if _bf_ok and BARSFRIEND_LATE:
                    _bf_ok = bool(j_in_day >= 60)
                if _bf_ok and BARSFRIEND_NOFALL:
                    _dopen_f = day_stats.get(dy, {}).get("open")
                    _bf_ok = bool(_dopen_f is not None and _dopen_f > 0 and _fb2.close / _dopen_f - 1.0 >= -0.01)
                if _bf_ok and BF_ZTH > 0.0 and len(closes_all) >= BF_ZW:
                    _bf_zw = closes_all[-BF_ZW:]
                    _bf_zm = sum(_bf_zw) / len(_bf_zw)
                    _bf_zsd = math.sqrt(sum((x - _bf_zm) ** 2 for x in _bf_zw) / len(_bf_zw))
                    _bf_zgate = bool(_bf_zsd > 1e-9 and (_fb2.close - _bf_zm) / _bf_zsd <= -BF_ZTH)
                    if _bf_zgate is False and BF_Z_VIXMAX > 0.0 and _M15_VIX["fn"] is not None:
                        _bf_zv = _M15_VIX["fn"](dy)
                        _bf_zgate = bool(_bf_zv is not None and _bf_zv < BF_Z_VIXMAX)
                    _bf_ok = _bf_zgate
                if _bf_ok and BARSFRIEND_NOVIX and VIX_SPIKE.get(dy):
                    _bf_ok = False
                if _bf_ok and BARSFRIEND_VIXMAX > 0.0 and _M15_VIX["fn"] is not None:
                    _bf_vix = _M15_VIX["fn"](dy)
                    if _bf_vix is not None and _bf_vix >= BARSFRIEND_VIXMAX:
                        _bf_ok = False
                if _bf_ok and BARSFRIEND_VIXPCTL > 0.0 and _M15_VIX["fn"] is not None:
                    _bi = _vbis.bisect_left(_vdates, dy)
                    if _bi >= 60:
                        _vwin = sorted(_vvals[max(0, _bi - 252):_bi])
                        _bvp = _M15_VIX["fn"](dy)
                        _bthr = _vwin[int(BARSFRIEND_VIXPCTL / 100.0 * (len(_vwin) - 1))]
                        if _bvp is None or _bvp > _bthr:
                            _bf_ok = False
                    else:
                        _bf_ok = False
                if _bf_ok and BARSFRIEND_ONLYPEAK and equity < peak * 0.99:
                    _bf_ok = False
                if _bf_ok and BARSFRIEND_MAXDAY and _bf_daycount >= BARSFRIEND_MAXDAY:
                    _bf_ok = False
                if _bf_ok and _bf_break:
                    _bf_ok = False
                    friend_ddbreak_blocks += 1
                if _bf_ok:
                    dd = Direction.CALL
                    _bf_entry = True
                    _bf_daycount += 1
                    entries_barsfriend += 1
        if dd is None and GREEN_CAP_H > 0.0 and j_in_day < int(GREEN_CAP_H * 12) and _gc_calls == 0:
            if GREEN_CAP_DDROLL > 0.0:
                _eq_hist.append(equity)
            _gc_ok = GREEN_CAP_DDPAUSE <= 0.0 or equity >= peak * (1.0 - GREEN_CAP_DDPAUSE)
            if _gc_ok and GREEN_CAP_DDROLL > 0.0 and _eq_hist:
                _rp = max(_eq_hist[-GREEN_CAP_DDROLL_W:])
                _gc_ok = equity >= _rp * (1.0 - GREEN_CAP_DDROLL)
            if _gc_ok and GREEN_CAP_ADAPT > 0 and len(_gc_pnls) >= GREEN_CAP_ADAPT and sum(_gc_pnls[-GREEN_CAP_ADAPT:]) < 0:
                _gc_ok = False
            if _gc_ok and GREEN_CAP_MODE == "vix":
                _gc_ok = bool(VIX_SPIKE.get(dy))
            elif GREEN_CAP_MODE == "pddn":
                _gp = PDCHG.get(dy)
                _gc_ok = _gp is not None and _gp <= -1.0
            elif GREEN_CAP_MODE == "fear":
                _gp = PDCHG.get(dy)
                _gc_ok = bool(VIX_SPIKE.get(dy)) or (_gp is not None and _gp <= -1.0)
            if _gc_ok and GREEN_CAP_BYPASS:
                _gc_block = bool(COOLDOWN and bar_i <= lock_until) or not risk.can_enter()
                if not _gc_block:
                    _gc_c2 = broker.pick_contract("BT", Direction.CALL)
                    _gc_qt = broker.get_option_premium(_gc_c2)
                    _gc_qty = int(risk.position_size(_gc_qt.premium, balance=broker.balance))
                    if GREEN_CAP_SIZE != 1.0 and _gc_qty > 0:
                        _gc_qty = max(1, int(_gc_qty * GREEN_CAP_SIZE))
                    if not _fvt_entered_bar and not _m15_entered_bar and _gc_qty > 0 and broker.buy_option(_gc_c2, _gc_qty, _gc_qt.premium).filled:
                        open_side = "call"
                        entry_upday = False
                        entry_nc = False
                        entry_rsilo = False
                        entry_gc = True
                        _gc_calls += 1
                        entries_greencap += 1
                        if LOG_META:
                            entry_meta = dict(pdchg=PDCHG.get(dy), tod=ts.hour * 60 + ts.minute, gc=True)
                        if dy in BOOST_FTD:
                            boosted += 1
                dd = None
                _gc_entry = False
            elif _gc_ok:
                dd = Direction.CALL
                _gc_entry = True
        if GF_ON and _prev_day_close and _today_open and _gf_cnt < GF_MAX \
                and ((_today_open / _prev_day_close - 1.0) * 100.0) <= -GF_MIN_GAP \
                and j_in_day >= 3 and len(window) >= 2 \
                and window[-2].close <= _prev_day_close < bar.close:  # exp330 gap-fill fade
            _gf_block = (COOLDOWN and bar_i <= lock_until) or not risk.can_enter()
            if not _gf_block:
                _gf_c = broker.pick_contract("BT", Direction.CALL)
                _gf_q = broker.get_option_premium(_gf_c)
                _gf_qty = int(risk.position_size(_gf_q.premium, balance=broker.balance))
                if _gf_qty > 0 and broker.buy_option(_gf_c, _gf_qty, _gf_q.premium).filled:
                    open_side = "call"
                    entry_upday = False
                    entry_nc = False
                    entry_rsilo = False
                    entry_gc = False
                    entry_fvgtouch = False
                    entry_m15 = False
                    entry_ms = False
                    _gf_cnt += 1
                    entries_gf += 1
                    dd = None
                    if LOG_META:
                        entry_meta = dict(pdchg=PDCHG.get(dy), tod=ts.hour * 60 + ts.minute, gf=True)
                    if dy in BOOST_FTD:
                        boosted += 1
        if dd and risk.can_enter():
            if blocked_now:
                _rej(ts, "ddgate")
                entries_on_blocked += 1
                continue
            if GAPUP_BLOCK and dy in GAPUP_DAYS:
                _rej(ts, "gapup")
                entries_on_gapup += 1
                continue
            if CRUSH_BLOCK and dy in CRUSH_DAYS:
                _rej(ts, "crush")
                entries_on_crush += 1
                continue
            if FLATPUT_BLOCK and dd == Direction.PUT:
                _fp = PDCHG.get(dy)
                if _fp is not None and -1.0 < _fp < 1.0:
                    _rej(ts, "flatput")
                    entries_on_flatput += 1
                    continue
            if PUT_RANGEFLOOR > 0.0 and dd == Direction.PUT and _rf_hi and _rf_hi > _rf_lo \
                    and (PUT_RANGEFLOOR_VIXMIN <= 0.0 or (_M15_VIX.get("fn") and ((_M15_VIX["fn"](dy) or 0.0) >= PUT_RANGEFLOOR_VIXMIN))):
                if (bar.close - _rf_lo) / (_rf_hi - _rf_lo) < PUT_RANGEFLOOR:
                    _rej(ts, "rangefloor")
                    entries_on_rangefloor += 1
                    continue
            if ORB_GATE:  # exp329: opening-range tone gate
                if j_in_day <= ORB_GATE_BARS:
                    _rej(ts, "orb_early")
                    entries_on_orb += 1
                    continue
                if ORB_GATE == 'dir' and _og_dir != (1 if dd.value == "call" else -1):
                    _rej(ts, "orb_dir")
                    entries_on_orb += 1
                    continue
                if ORB_GATE == 'break':
                    _og_ok = (bar.close > _og_hi) if dd.value == "call" else (bar.close < _og_lo)
                    if not _og_ok:
                        _rej(ts, "orb_break")
                        entries_on_orb += 1
                        continue
            if WALL_CALLROOM or WALL_PUTROOM or WALL_PIN:  # exp332 OI-wall gates (prev-day EOD, causal)
                _ow = _bisect.bisect_left(_of_dates, dy) - 1
                _owf = _optf[_of_dates[_ow]] if _ow >= 0 else None
                if _owf is not None:
                    if WALL_PIN:
                        _pinhit = ((_owf.get('cw_d') is not None and _owf['cw_d'] <= WALL_PIN) or
                                   (_owf.get('pw_d') is not None and _owf['pw_d'] <= WALL_PIN))
                        if _pinhit:
                            _rej(ts, "wall_pin")
                            entries_on_orb += 1
                            continue
                    if WALL_CALLROOM and dd.value == "call" and _owf.get('cw_d') is not None and _owf['cw_d'] < WALL_CALLROOM:
                        _rej(ts, "wall_callroom")
                        entries_on_orb += 1
                        continue
                    if WALL_PUTROOM and dd.value == "put" and _owf.get('pw_d') is not None and _owf['pw_d'] < WALL_PUTROOM:
                        _rej(ts, "wall_putroom")
                        entries_on_orb += 1
                        continue
            if WALLBREAK and _prev_day_close:  # exp333 OI-wall break regime (today open vs prev-day walls)
                _ow = _bisect.bisect_left(_of_dates, dy) - 1
                _owf = _optf[_of_dates[_ow]] if _ow >= 0 else None
                if _owf is not None and _owf.get('cw') is not None and _owf.get('pw') is not None:
                    _up_break = _today_open is not None and _today_open > _owf['cw']
                    _dn_break = _today_open is not None and _today_open < _owf['pw']
                    if WALLBREAK == 'withbreak' and dd.value == "call" and _dn_break:
                        _rej(ts, "wb_with")
                        entries_on_orb += 1
                        continue
                    if WALLBREAK == 'withbreak' and dd.value == "put" and _up_break:
                        _rej(ts, "wb_with")
                        entries_on_orb += 1
                        continue
                    if WALLBREAK == 'againstbreak' and dd.value == "call" and (not WB_SIDE or WB_SIDE == 'call') and _up_break:
                        _rej(ts, "wb_against")
                        entries_on_orb += 1
                        continue
                    if WALLBREAK == 'againstbreak' and dd.value == "put" and (not WB_SIDE or WB_SIDE == 'put') and _dn_break:
                        _rej(ts, "wb_against")
                        entries_on_orb += 1
                        continue
            _bs_ge2 = False
            _bs_val = None
            if BOOKSCORE_ON:
                _bs, _bs_ge2 = bookscore(dy, ts, bar, window)
                _bs_val = _bs
                if BS_TP_BRIDGE:
                    _cur_bs_bridge["bs"] = _bs
                if BOOKSCORE_BLOCK and _bs <= BS_BLOCK_TH:
                    _rej(ts, "bs")
                    entries_on_bs += 1
                    continue
            if VIX_BLOCK and VIX_SPIKE.get(dy) and (not VIX_PUT_SIDE or (dd is not None and dd.value == "put")):
                _rej(ts, "vix")
                entries_on_vix += 1
                continue
            if (FOMC_PRE_MIN > 0.0 or FOMC_POST_MIN > 0.0) and dy in _FOMC_DAYS:
                _fann = _fomc_ann_utc(dy)
                if (_fann - _ftd(minutes=FOMC_PRE_MIN)) <= ts < (_fann + _ftd(minutes=FOMC_POST_MIN)):
                    _rej(ts, "fomc")
                    continue
            if (FNG_EXT_HI > 0.0 or FNG_EXT_LO > 0.0) and _FNG:
                _fv = _fng_prev(dy)
                if _fv is not None and ((FNG_EXT_HI > 0.0 and _fv >= FNG_EXT_HI) or (FNG_EXT_LO > 0.0 and _fv <= FNG_EXT_LO)):
                    _rej(ts, "fng")
                    continue
            if GEX_BLOCK in ("short", "long") and GEX_REGIME:
                _pgx = GEX_REGIME["fn"](dy)
                if _pgx is not None:
                    if GEX_BLOCK == "short" and _pgx < 0:
                        _rej(ts, "gex")
                        entries_on_gex += 1
                        continue
                    if GEX_BLOCK == "long" and _pgx >= 0:
                        _rej(ts, "gex")
                        entries_on_gex += 1
                        continue
            if GEX_EX_TH is not None and GEX_REGIME:
                _pgx_e = GEX_REGIME["fn"](dy)
                if _pgx_e is not None and _pgx_e < 0 and abs(_pgx_e) >= GEX_EX_TH:
                    _rej(ts, "gex")
                    entries_on_gex += 1
                    continue
            if DMA200_BLOCK and dy in DMA200_DAYS:
                _rej(ts, "dma200")
                continue
            _pdg = PDCHG.get(dy)
            _is_upday = _pdg is not None and _pdg >= UPDAY_TH
            if LOGTAIL_BLOCK:
                _lr = LOGRET.get(dy)
                if _lr is not None and _lr >= LOGTAIL_TH:
                    _rej(ts, "logtail")
                    entries_on_logtail += 1
                    continue
            _t67_hit = False
            if (T67_BLOCK or T67_SIZE != 1.0) and len(window) >= T67_N:
                _fall = 0
                for _bi in range(len(window) - 1, 0, -1):
                    if window[_bi].close < window[_bi - 1].close:
                        _fall += 1
                    else:
                        break
                if _fall >= T67_N:
                    if T67_SIZE != 1.0:
                        _t67_hit = True
                    else:
                        _rej(ts, "t67")
                        entries_on_t67 += 1
                        continue
            if SANITY_BLOCK and _rf_hi is not None and _rf_lo is not None and j_in_day and len(window) >= j_in_day:
                _dop = window[-j_in_day].open
                if _dop > 0 and (_rf_hi - _rf_lo) / _dop >= SANITY_TH:
                    _rej(ts, "sanity")
                    entries_on_sanity += 1
                    continue
            if dd == Direction.PUT and PUT_BLOCK_MONTHS and dy[5:7] in PUT_BLOCK_MONTHS.split(","):
                _rej(ts, "putmonth")
                entries_on_putmonth += 1
                continue
            if _is_upday:
                if UPDAY_BLOCK:
                    _rej(ts, "upday")
                    entries_on_upday += 1
                    continue
                if UPDAY_ADAPT and len(upday_trade_pnls) >= UPDAY_ADAPT_K \
                        and sum(upday_trade_pnls[-UPDAY_ADAPT_K:]) < 0:
                    _rej(ts, "upday")
                    entries_on_upday += 1
                    continue
            _is_brkdn = False
            if BRKDN_ON:
                _l20 = BRKDN_LO20.get(dy)
                _is_brkdn = bool(_l20 and bar.high <= _l20 * 1.0025)
                if BRKDN_BLOCK and _is_brkdn:
                    _rej(ts, "brkdn")
                    entries_on_brkdn += 1
                    continue
            _hm = ts.hour * 60 + ts.minute
            _fw = FADE_WINDOWS.get(dy)
            _in_fade = bool(_fw and _fw[0] <= _hm <= _fw[1])
            _in_crush = dy in CRUSH_DAYS
            if _in_fade:
                entries_in_fade += 1
                if FADE_MODE == "block" or (FADE_MODE == "call_block" and dd.value == "call") \
                        or (FADE_MODE == "put_block" and dd.value == "put"):  # exp316 K5 fade-side
                    _rej(ts, "fade")
                    fade_blocked += 1
                    continue
            if K10_TH > 0.0 and _hm >= K10_TIME * 60.0:  # exp316 K10 VaR pre-close gate
                _dhk = day_hilo.get(dy)
                if _dhk and _dhk[0] > 0 and (_dhk[0] - bar.close) / _dhk[0] * 100.0 >= K10_TH:
                    _rej(ts, "k10_var")
                    entries_k10 += 1
                    continue
            if LATE_BLOCK_BARS > 0:  # exp334: din ke last-X-bars me naye entries band (real 0DTE theta-bleed zone)
                _nbt2 = day_stats.get(dy, {}).get("nbars", 0)
                if _nbt2 > 0 and (j_in_day >= _nbt2 - LATE_BLOCK_BARS):
                    _rej(ts, "late_block")
                    entries_on_orb += 1
                    continue
            _wl = None
            if LOG_META or WL_BOOST != 1.0 or NONCARRIER_SIZE != 1.0 or NONCARRIER_ADAPT:
                _c = bar.close
                _o = bar.open
                _l = bar.low
                _rng = bar.high - bar.low
                _i = bar_i - 1
                _div = False
                if _i >= 32 and rsi_all[_i] is not None:
                    _seg = closes_all[_i - 30:_i - 2]
                    if _seg:
                        _mi = (_i - 30) + _seg.index(min(_seg))
                        if _c < min(_seg) and rsi_all[_mi] is not None and rsi_all[_i] > rsi_all[_mi] + 2.0:
                            _div = True
                _pma = PMA_SLOPE.get(dy)
                _orb = False
                if j_in_day >= 7 and not (dd.value == "call" and orb_up_used) and not (dd.value == "put" and orb_dn_used):
                    if dd.value == "call" and orb_hi is not None and _c > orb_hi:
                        _orb = True
                        orb_up_used = True
                    elif dd.value == "put" and orb_lo is not None and _c < orb_lo:
                        _orb = True
                        orb_dn_used = True
                _l20 = BRKDN_LO20.get(dy)
                _dopen = day_stats[dy].get("open")
                _wl = dict(zsup=bool(_l20 is not None and _l <= _l20 * 1.0025),
                           div=_div,
                           opbelow=bool(_dopen is not None and _c < _dopen),
                           pma_dn_anti=bool(_pma is not None and _pma < 0 and dd.value == "call"),
                           pma_up_anti=bool(_pma is not None and _pma > 0 and dd.value == "put"),
                           orb=_orb,
                           doji=(_rng > 0 and abs(_c - _o) / _rng <= 0.10),
                           nocsd=bool(s.csd_checked and not s.fresh_csd))
            c2 = broker.pick_contract("BT", dd)
            qt = broker.get_option_premium(c2)
            qty = int(risk.position_size(qt.premium, balance=broker.balance))
            if _in_fade and FADE_MODE == "boost" and qty > 0:
                qty = max(1, int(qty * FADE_MULT))
            if _in_crush and CRUSH_MULT != 1.0 and qty > 0:
                qty = max(1, int(qty * CRUSH_MULT))
            if _bs_ge2 and BOOKSCORE_MULT != 1.0 and qty > 0:
                qty = max(1, int(qty * BOOKSCORE_MULT))
            if VIX_SPIKE.get(dy) and dd.value == "put" and VIX_PUT_MULT != 1.0 and qty > 0:
                qty = max(1, int(qty * VIX_PUT_MULT))
            if NONBRKDN_SIZE != 1.0 and not _is_brkdn and qty > 0:
                qty = max(1, int(qty * NONBRKDN_SIZE))
            if BARSFRIEND_SIZE != 1.0 and _bf_entry and qty > 0:
                qty = max(1, int(qty * BARSFRIEND_SIZE))
            if GREEN_CAP_SIZE != 1.0 and _gc_entry and qty > 0:
                qty = max(1, int(qty * GREEN_CAP_SIZE))
            if ESS_MULT != 1.0 and ESS_MAP.get(dy) is not None and ESS_MAP[dy] < ESS_TH and qty > 0:
                qty = max(1, int(qty * ESS_MULT))
                entries_ess += 1
            if ESS_PUT_MULT != 1.0 and dd.value == "put" and ESS_MAP.get(dy) is not None and ESS_MAP[dy] < ESS_TH and qty > 0:
                qty = max(1, int(qty * ESS_PUT_MULT))
                entries_ess += 1
            # exp325: VIX-band size mult (prior-day VIX band -> qty multiplier; [[lo,hi,mult],...])
            if VIXBAND_SIZE and qty > 0:
                _vb_pv = _M15_VIX["fn"](dy) if _M15_VIX.get("fn") else None
                if _vb_pv is not None:
                    for _vb_lo, _vb_hi, _vb_m in VIXBAND_SIZE:
                        if _vb_lo <= _vb_pv < _vb_hi:
                            qty = max(1, int(qty * _vb_m))
                            break
            if STREAK_SIZE_TH and _exp_streak >= STREAK_SIZE_TH and qty > 0:  # exp326
                qty = max(1, int(qty * STREAK_SIZE_MULT))
            if NR7_BOOST != 1.0 and NR7_MAP.get(dy) and qty > 0:  # exp346
                _nr7_ok = True
                if NR7_VIX > 0.0:
                    _nr7_vix = _M15_VIX["fn"](dy) if _M15_VIX.get("fn") else None
                    _nr7_ok = (_nr7_vix is not None and _nr7_vix > NR7_VIX)
                if _nr7_ok and (not NR7_SIDE or (NR7_SIDE == "call" and dd.value == "call") or (NR7_SIDE == "put" and dd.value == "put")):
                    qty = max(1, int(qty * NR7_BOOST))
                    entries_nr7 += 1
            if INSIDE_BOOST != 1.0 and INSIDE_MAP.get(dy) and qty > 0:  # exp346
                qty = max(1, int(qty * INSIDE_BOOST))
                entries_inside += 1
            if WINSTREAK_TH and _win_streak >= WINSTREAK_TH and qty > 0:  # exp346
                qty = max(1, int(qty * WINSTREAK_MULT))
                entries_wstreak += 1
            _regime_hit = ((REGIME_BOOST_ON == 'trend' and _regime_trend) or
                           (REGIME_BOOST_ON == 'chop' and _regime_chop) or
                           (REGIME_BOOST_ON == 'inside' and _regime_inside))
            if REGIME_BOOST_ON == 'vixspike':
                _vi2 = _bisect.bisect_left(_vc_dates, dy) - 1
                _regime_hit = (_vi2 >= 0 and _vix_chg[_vc_dates[_vi2]] >= 8.0)
            elif REGIME_BOOST_ON == 'novspike':  # exp328: cut on NORMAL days (quality signal inverse)
                _vi2 = _bisect.bisect_left(_vc_dates, dy) - 1
                _regime_hit = (_vi2 < 0 or _vix_chg[_vc_dates[_vi2]] < 8.0)
            elif REGIME_BOOST_ON == 'gapdown':  # exp328: cut on gap-down days (worse per-trade)
                _regime_hit = bool(_prev_day_close and _today_open and (_today_open / _prev_day_close - 1.0) < 0.0)
            if REGIME_BOOST_MULT > 0.0 and _regime_hit and qty > 0:  # exp327 regime-day size push
                qty = max(1, int(qty * REGIME_BOOST_MULT))
            if ERG_MULT != 1.0 and qty > 0:
                _erg_p = ERG_PCTL_MAP.get(dy)
                if _erg_p is not None and _erg_p < ERG_PCTL:
                    qty = max(1, int(qty * ERG_MULT))
            if KS_MULT != 1.0 and qty > 0:
                qty = max(1, int(qty * KS_MULT))
            if IVHV_MULT != 1.0 and dy in IVHV_DAYS and qty > 0:  # exp422
                qty = max(1, int(qty * IVHV_MULT))
            _open20 = bool(810 <= _hm < 830)
            if _open20 and OPEN20_BLOCK:
                _rej(ts, "open20")
                entries_open20 += 1
                continue
            if OPEN20_SIZE != 1.0 and _open20 and qty > 0:
                qty = max(1, int(qty * OPEN20_SIZE))
                entries_open20 += 1
            if DOW_BLOCK and ((DOW_BLOCK == "mon" and ts.weekday() == 0) or (DOW_BLOCK == "fri" and ts.weekday() == 4) or (DOW_BLOCK == "mon_fri" and ts.weekday() in (0, 4))):
                _rej(ts, "dow")
                entries_dow += 1
                continue
            if LUNCH_BLOCK and 960 <= _hm < 1050:
                _rej(ts, "lunch")
                entries_lunch += 1
                continue
            _wm = bool(ts.month in (11, 12, 1, 2, 3) and 870 <= _hm < 930)
            if _wm and WM_BLOCK:
                _rej(ts, "wmorning")
                entries_wm += 1
                continue
            if WM_SIZE != 1.0 and _wm and qty > 0:
                qty = max(1, int(qty * WM_SIZE))
                entries_wm += 1
            _crashfade = bool(dd.value == "put" and (PDCHG.get(dy) or 0) <= -3.0)
            if _crashfade and CRASHFADE_BLOCK:
                _rej(ts, "crashfade")
                entries_crashfade += 1
                continue
            if CRASHFADE_SIZE != 1.0 and _crashfade and qty > 0:
                qty = max(1, int(qty * CRASHFADE_SIZE))
                entries_crashfade += 1
            _upgap = bool(dd.value == "put" and (PDCHG.get(dy) or 0) >= 2.0 and _hm < 1080)
            if _upgap and UPGAP_BLOCK:
                _rej(ts, "upgap")
                entries_upgap += 1
                continue
            if UPGAP_SIZE != 1.0 and _upgap and qty > 0:
                qty = max(1, int(qty * UPGAP_SIZE))
                entries_upgap += 1
            _andha = bool(dd.value == "put" and (_hm // 60) == 18)
            if _andha and ANDHA_BLOCK:
                _rej(ts, "andha")
                entries_andha += 1
                continue
            if ANDHA_SIZE != 1.0 and _andha and qty > 0:
                qty = max(1, int(qty * ANDHA_SIZE))
                entries_andha += 1
            _ah2 = (_hm // 60) in ((19, 20) if dd.value == "put" else (20,))
            if _ah2 and ANDHA_BLOCK2:
                _rej(ts, "andha2")
                entries_andha += 1
                continue
            _abst = bool(dd.value == "call" and (_hm // 60) in (17, 18, 19))
            if ANDHA_BOOST != 1.0 and _abst and qty > 0:
                qty = max(1, int(qty * ANDHA_BOOST))
                entries_andha += 1
            _lateup = bool(dd.value == "put" and (PDCHG.get(dy) or 0) > 0 and _hm >= 1080)
            if _lateup and LATEUP_BLOCK:
                _rej(ts, "lateup")
                entries_lateup += 1
                continue
            if LATEUP_SIZE != 1.0 and _lateup and qty > 0:
                qty = max(1, int(qty * LATEUP_SIZE))
                entries_lateup += 1
            if VIXRSI_PUTBLOCK and _vix_flag and dd.value == "put":
                _rej(ts, "vixrsi_putblock")
                vixr_blocks += 1
                continue
            _bsneg = bool(_bs_val is not None and _bs_val <= -1)
            if BSNEG_SIZE != 1.0 and _bsneg and qty > 0:
                qty = max(1, int(qty * BSNEG_SIZE))
                entries_bsneg += 1
            if VAIRAGYA_X != 1.0 and last_trade_win and qty > 0:
                qty = max(1, int(qty * VAIRAGYA_X))
            if T67_SIZE != 1.0 and _t67_hit and qty > 0:
                qty = max(1, int(qty * T67_SIZE))
                entries_on_t67 += 1
            if WL_BOOST != 1.0 and _wl is not None and (_wl.get("opbelow") or _wl.get("orb") or _wl.get("nocsd")) and qty > 0:
                qty = max(1, int(qty * WL_BOOST))
            if RSILO_SOFT != 1.0 and _rsilo_rec and qty > 0:
                qty = max(1, int(qty * RSILO_SOFT))
            _nc_tag = bool(_wl is not None and (_wl.get("div") or _wl.get("doji") or _wl.get("zsup") or _wl.get("pma_dn_anti") or _wl.get("pma_up_anti")))
            if NONCARRIER_SIZE != 1.0 and _nc_tag and qty > 0:
                qty = max(1, int(qty * NONCARRIER_SIZE))
            if NONCARRIER_ADAPT and _nc_tag and len(nc_hist) >= NONCARRIER_ADAPT_K and sum(nc_hist[-NONCARRIER_ADAPT_K:]) < 0 and qty > 0:
                qty = max(1, int(qty * NONCARRIER_ADAPT_SIZE))
                entries_on_nc += 1
            if H8_VOLSPIKE and H8_MULT != 1.0 and _h8_spike_dn and qty > 0:
                qty = max(1, int(qty * H8_MULT))
                entries_h8 += 1
            if VIXRSI_GATE and VIXRSI_MULT != 1.0 and _vix_flag and dd.value == "call" and qty > 0:
                qty = max(1, int(qty * VIXRSI_MULT))
                entries_vix += 1
            if not _fvt_entered_bar and not _m15_entered_bar and qty > 0 and broker.buy_option(c2, qty, qt.premium).filled:
                _rej(ts, "taken")
                open_side = dd.value
                entry_upday = _is_upday
                entry_nc = _nc_tag
                entry_rsilo = _rsilo_rec
                entry_gc = _gc_entry
                if dd.value == "call":
                    _gc_calls += 1
                if _gc_entry:
                    entries_greencap += 1
                if LOG_META and _wl is not None:
                    entry_meta = dict(pdchg=PDCHG.get(dy), tod=_hm,
                                      bs=_bs_val, brkdn=_is_brkdn, rsilo_rec=_rsilo_rec, bf=_bf_entry, gc=_gc_entry, **_wl)
                if dy in BOOST_FTD:
                    boosted += 1
w = sum(1 for t in trades if t > 0)
out = dict(trades=len(trades), net=round(sum(trades), 2), dd=round(max_dd * 100, 2),
           boosted=boosted, win=round(100.0 * w / max(len(trades), 1), 1),
           entries_on_blocked=entries_on_blocked,
           entries_on_gapup=entries_on_gapup,
           entries_on_crush=entries_on_crush,
           entries_on_flatput=entries_on_flatput,
           entries_on_rangefloor=entries_on_rangefloor,
           entries_greencap=entries_greencap,
           entries_ess=entries_ess,
           entries_fvgtouch=entries_fvgtouch,
           entries_m15=entries_m15,
           entries_in_fade=entries_in_fade, fade_blocked=fade_blocked,
           entries_on_bs=entries_on_bs,
           entries_on_vix=entries_on_vix,
           entries_on_brkdn=entries_on_brkdn,
           entries_on_upday=entries_on_upday,
           entries_on_logtail=entries_on_logtail,
           entries_on_t67=entries_on_t67,
           entries_on_sanity=entries_on_sanity,
           entries_on_putmonth=entries_on_putmonth,
           entries_on_gex=entries_on_gex,
           entries_on_nc=entries_on_nc,
           entries_rsilo=entries_rsilo,
           entries_barsfriend=entries_barsfriend,
           friend_ddbreak_blocks=friend_ddbreak_blocks,
           entries_lateup=entries_lateup,
           entries_bsneg=entries_bsneg,
           entries_h8=entries_h8,
           entries_vix=entries_vix,
           vixr_blocks=vixr_blocks,
           entries_open20=entries_open20,
           entries_dow=entries_dow,
           entries_lunch=entries_lunch,
           entries_nr7=entries_nr7,
           entries_inside=entries_inside,
           entries_wstreak=entries_wstreak,
           entries_wm=entries_wm,
           entries_crashfade=entries_crashfade,
           entries_upgap=entries_upgap,
           entries_andha=entries_andha,
           entries_gf=entries_gf)
if OV.get("log_trades"):
    out["trade_log"] = trade_log
out["shadow_net"] = round(_sh_net, 2)  # exp336: theta/real-marked SHADOW pnl delta (same trade population, koi path-divergence nahi)
if LOG_REJECT:
    out["reject_log"] = REJECT_LOG
print("EXP189R:" + json.dumps(out))
''' % dict(repo=REPO)


def chunk_start(p):
    with open(p) as f:
        f.readline()
        return f.readline().split(",")[0][:10]


def parse_out(p):
    for line in p.stdout.splitlines():
        if line.startswith("EXP189R:"):
            return json.loads(line[8:])
    return None


def run_local(label, over, log_trades=False):
    env = dict(os.environ, EXP189_OVERRIDES=json.dumps({**over, "log_trades": log_trades}))
    p = subprocess.run([sys.executable], input=WORKER, capture_output=True, text=True,
                       env=env, cwd=REPO)
    r = parse_out(p)
    if r is None:
        print(f"{label} WORKER-FAIL:", p.stdout[-200:], p.stderr[-300:], flush=True)
        return None
    print(f"{label}: {r['trades']}t net {r['net']:+.2f} win {r['win']}% dd {r['dd']} boosted {r['boosted']}", flush=True)
    return r


PROGRESS = {}


def save_progress():
    json.dump(PROGRESS, open(f"{OUT}/progress.json", "w"), indent=1)


def run_10y(tag, over, par=PAR):
    def run_chunk(i, csv_path):
        out = f"{OUT}/{tag}_%03d.json" % i
        if os.path.exists(out):
            return json.load(open(out))
        bj = glob.glob("/tmp/era163_bj_%03d.json" % i)
        env = dict(os.environ, EXP189_OVERRIDES=json.dumps(over),
                   HARNESS_SPY_CSV=csv_path, HARNESS_BREADTH_JSON=bj[0] if bj else "")
        p = subprocess.run([sys.executable], input=WORKER, capture_output=True, text=True,
                           env=env, cwd=REPO)
        r = parse_out(p)
        if r is None:
            return None
        r["start"] = chunk_start(csv_path)
        json.dump(r, open(out, "w"))
        return r

    t0 = time.time()
    res, errs = [], []
    with ThreadPoolExecutor(max_workers=par) as ex:
        futs = {ex.submit(run_chunk, i, c): i for i, c in enumerate(JOBS)}
        for f in futs:
            i = futs[f]
            r = f.result()
            (res.append(r) if r else errs.append(i))
    rows = [r for r in res if r]
    tot = sum(r["net"] for r in rows)
    tr = sum(r["trades"] for r in rows)
    era = {"pre2022": round(sum(r["net"] for r in rows if r["start"] < "2022-01-01"), 2),
           "post2022": round(sum(r["net"] for r in rows if r["start"] >= "2022-01-01"), 2)}
    worst = min((r["dd"] for r in rows), default=0.0)
    out = dict(tag=tag, chunks=len(rows), errors=len(errs), trades=tr, net=round(tot, 2),
               era=era, worst_chunk_dd=worst)
    print(f"[{tag}] {len(rows)}/120 {tr}t net {tot:+.2f} era pre {era['pre2022']:+.0f} post {era['post2022']:+.0f} worstDD {worst} errors {len(errs)}", flush=True)
    json.dump(out, open(f"{OUT}/y10_{tag}.json", "w"), indent=1)
    PROGRESS[f"y10_{tag}"] = out
    save_progress()
    return out


if __name__ == "__main__":
    t0 = time.time()
    print("=== STAGE 0: BASELINE EXACT CHECK ===", flush=True)
    base = run_local("BASE", {})
    if not base or abs(base["net"] - 5897.63) > 1.0:
        print("BASELINE MISMATCH — STOP", flush=True)
        sys.exit(1)
    PROGRESS["baseline"] = base
    save_progress()

    print("=== STAGE B: DIVERGENCE FORENSICS ===", flush=True)
    base_log = run_local("BASE-LOG", {}, log_trades=True)
    vix = json.load(open("/tmp/exp188/VIX_10y.json"))
    from datetime import datetime, timezone
    vix_chg, prev_c = {}, None
    for t, o, h, l, c in vix:
        dy = datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%d")
        if prev_c:
            vix_chg[dy] = (c / prev_c - 1.0) * 100.0
        prev_c = c
    prev_crash_days = {d for d, v in vix_chg.items() if v <= -3.941}
    removed = [t for t in base_log["trade_log"] if t["ts"] in prev_crash_days]
    div = dict(removed_n=len(removed), removed_net=round(sum(t["pnl"] for t in removed), 2),
               removed_win=round(100.0 * sum(1 for t in removed if t["pnl"] > 0) / max(len(removed), 1), 1))
    by_year = defaultdict(lambda: [0, 0.0])
    for t in removed:
        y = t["ts"][:4]
        by_year[y][0] += 1
        by_year[y][1] += t["pnl"]
    div["removed_by_year"] = {y: [n, round(s, 2)] for y, (n, s) in sorted(by_year.items())}
    print("DIVERGENCE:", json.dumps(div), flush=True)
    json.dump(div, open(f"{OUT}/divergence.json", "w"), indent=1)
    PROGRESS["divergence"] = div
    save_progress()

    print("=== STAGE C: WATCHLIST OFFICIAL SCREENS ===", flush=True)
    screens = {}
    screens["W1_cooldown6"] = run_local("W1-COOLDOWN-6", {"cooldown_loss": 6})
    screens["W1_cooldown12"] = run_local("W1-COOLDOWN-12", {"cooldown_loss": 12})
    screens["W2_consec125"] = run_local("W2-CONSEC-1.25", {"risk": {"consec_loss_mult": 1.25}})
    screens["W2_consec150"] = run_local("W2-CONSEC-1.5", {"risk": {"consec_loss_mult": 1.5}})
    screens["W3_p12"] = run_local("W3-P12", {"pocket_mode": "p12"})
    screens["W4_dd_gate_block"] = run_local("W4-DDGATE-BLOCK", {"dd_gate": "block"})
    screens["W5_ftd_boost"] = run_local("W5-FTD-BOOST", {"ftd": True, "boost_mult": 1.5})
    json.dump(screens, open(f"{OUT}/screens.json", "w"), indent=1)
    PROGRESS["screens"] = {k: {kk: v[kk] for kk in ("trades", "net", "dd")} for k, v in screens.items() if v}
    save_progress()

    print("=== STAGE C2: 10y FOR OPEN WATCHLIST ITEMS ===", flush=True)
    run_10y("consec125", {"risk": {"consec_loss_mult": 1.25}})
    run_10y("consec150", {"risk": {"consec_loss_mult": 1.5}})
    run_10y("cooldown6", {"cooldown_loss": 6})
    run_10y("p12", {"pocket_mode": "p12"})
    run_10y("ddgate_block", {"dd_gate": "block"})
    run_10y("ftd_boost", {"ftd": True, "boost_mult": 1.5})

    print("=== STAGE A: GATE-BAKES LEAVE-ONE-OUT 10y ===", flush=True)
    GATE_LOO = [
        ("loo_block_sweep", {"block_sweep_fades": False}),
        ("loo_block_call_after", {"block_call_after": 0.0}),
        ("loo_dead_zone", {"dead_zone_vap": 0.0}),
        ("loo_high_vol", {"high_vol_range_pct": 0.0}),
        ("loo_entry_vol_dead", {"entry_vol_dead_zone": ()}),
        ("loo_gap_dip", {"entry_gap_dip_zone": ()}),
        ("loo_tight_cross", {"tight_cross_sep": 0.0}),
        ("loo_gamma_fri", {"gamma_expiry_weekdays": ()}),
        ("loo_event_days", {"event_days": ()}),
        ("loo_round_dist", {"round_dist_atr": 0.0}),
    ]
    for tag, fx in GATE_LOO:
        run_10y(tag, {"fx": fx})

    print(f"EXP189 BATCH DONE in {time.time()-t0:.0f}s", flush=True)
