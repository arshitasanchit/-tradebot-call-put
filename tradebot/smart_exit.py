from __future__ import annotations

import bisect
import datetime
from dataclasses import dataclass
from typing import Dict, List, Optional

from tradebot.confluence import ConfluenceConfig, ConfluenceStrategy
from tradebot.indicators import adx, macd_hist, rsi, round_number_dist, trend_r2, volume_at_price_ratio
from tradebot.strategy import Position


@dataclass
class SmartExitConfig(ConfluenceConfig):
    tp_pct: float = 10.0
    trail_arm_pct: float = 0.0
    trail_give_pct: float = 0.0
    trail_floor_pct: float = 0.0
    tp_ride_level_pct: float = 0.0
    tp_ride_band: tuple = ()
    time_stop_bars: int = 15
    time_stop_min_gain_pct: float = 2.0
    time_stop_bars_post: int = 0  # exp319: 0 = off; era-gated time stop (post-2022 only)
    time_stop_min_gain_pct_post: float = 0.0  # exp319: gain th for era-gated time stop
    midhold_cut_bars: int = 0  # exp321 BAKE #54 was 4; exp342 UN-BAKED: honest lenses flip (real -6,824.38, real+intrinsic -6,552.19). Re-enable: fx midhold_cut_bars=4
    midhold_cut_th_pct: float = -1.0  # exp321 BAKE #54: premium below entry*(1+th/100) at bar K -> exit
    midhold_cut_vix_th: float = 20.0  # exp321 BAKE #54: sirf high-VIX regime (prior-day close > 20)
    midhold_np_bars: int = 0  # exp323: 0=off; no-progress cut — bar K tak peak < peak_th AND premium < entry -> exit
    midhold_np_peak_pct: float = 1.0  # exp323: peak threshold pct
    midhold_np_vix_th: float = 0.0  # exp323: VIX gate (0=off, sirf prior-day close > th dinon me fire)
    trend_adx_min: float = 0.0
    trend_require_macd: bool = False
    skip_first_bar: bool = False
    rsi_block_hi: float = 0.0
    rsi_block_lo: float = 0.0
    block_sweep_fades: bool = False
    event_days: tuple = ()
    blocked_days: tuple = ()
    season_veto_th: float = 0.0  # exp320 BAKE #53: 0=off; prior-day FRED VIX close > th -> Jul/Oct veto
    season_veto_months: tuple = ()  # exp320: veto months (7, 10)
    season_veto_post_only: bool = False  # exp320: era gate 2022-01-01 se
    season_vix_close: dict = None  # exp320: {date: vix_close} map (worker inject karta hai)
    call_veto_vix_th: float = 0.0  # exp321: call entry veto jab prior-day VIX close > th (0=off)
    call_veto_vix_hi: float = 0.0  # exp322: call veto sirf range me (th < pv < hi); 0 = koi upper bound nahi
    call_veto_vchg_th: float = 0.0  # exp324: call veto jab prev-day VIX %change > th (rising-VIX din calls dead)
    entry_vix_ma_len: int = 0  # exp322: naya entry veto jab pv > apne last-N FRED closes ka mean (0=off)
    block_call_before: float = 0.0  # exp322: calls us time se pehle block (hours, 0=off)
    pocket_block: bool = True
    pocket_l3_block: bool = True
    pocket_breadth_block: bool = True
    pocket_breadth_band: tuple = (0.5, 0.55)  # BAKE #47: bandLo
    pocket_breadth_negmin: float = 0.0
    pocket_breadth_band_vix: tuple = (0.55, 0.65)  # BAKE #47: calm-gate hi-band (pocket_vix_regime)
    dead_zone_vap: float = 0.0
    high_vol_range_pct: float = 0.0
    round_dist_atr: float = 0.0
    block_call_after: float = 0.0
    min_truth_score: int = 0
    operator_sig_lookback: int = 6
    operator_sig_p90_bars: int = 200
    operator_sig_body_frac: float = 0.6
    gamma_expiry_weekdays: tuple = ()
    tpo_single_lookback: int = 78
    tpo_single_max_time: int = 2
    tight_cross_sep: float = 0.0
    crowd_rush_th: float = 0.0
    gap_dn_boost_th: float = 0.0
    gas_box_th: float = 0.0
    ignite_vol_th: float = 0.0
    flash_th: float = 0.0
    monop_th: float = 0.0
    ghost_vol_th: float = 0.0
    ghost_rng_th: float = 0.0
    min_flags: int = 0
    streak_th: int = 0
    bullseye_th: float = 0.0
    poc_th: float = 0.0
    liq_th: float = 0.0
    pd_deep: bool = False
    htf_sweep: bool = False
    lvn_stack: bool = False
    stretch_th: float = 0.0
    fvg15: bool = False
    h4_align: bool = False
    session_block: tuple = ()
    stoch_rsi_block: bool = False
    doji_body_frac: float = 0.0
    csd_lookback: int = 0
    # BOOK (Trading in the Zone p135-136): scale-out thirds + risk-free stop
    # 0 = disabled; >0 = premium is itne % gain par 1/3 book + stop entry pe
    scaleout_gain_pct: float = 0.0
    # BOOK3 EDIT-4 (Tharp, Super Trader p6/p117): market-type regime gate.
    # market_type_allow: empty tuple = gate OFF; else allow-list of the six
    # Tharp types (bull/bear/sideways x volatile/quiet). market_type_align:
    # bull -> call only, bear -> put only, sideways -> no trade.
    market_type_allow: tuple = ()
    market_type_align: bool = False
    # exp174 ENTRY-WATER killer (baked): toxic entry block — voldead(0.8-1.0)
    # + gap-dip(-0.5..-0.2) dono ek saath = immediate-water pocket (10y: 47t
    # net -2933; block karne par 10y +803 -> +3693, official +5606.81)
    entry_vol_dead_zone: tuple = ()
    entry_gap_dip_zone: tuple = ()


class SmartExitStrategy(ConfluenceStrategy):
    def __init__(self, config: SmartExitConfig):
        super().__init__(config)
        self._exit_state: Dict[str, Dict] = {}
        self._last_day: Optional[object] = None
        self.last_adx: Optional[float] = None
        self.event_kind: str = "normal"
        self.blocked_today: bool = False
        self._sv_dates = None
        self.vol_rising: bool = False
        self.vol_dry: bool = False
        self.or_break: bool = False
        self.range_middle: bool = False
        self.chop: bool = False
        self.bos: bool = False
        # BOOK3 EDIT-4: aaj ka Tharp market-type (runner/harness set karta hai)
        self.market_type_today: str = ""
        self.breadth_pos_frac: Optional[float] = None
        self.breadth_neg_frac: Optional[float] = None
        self.breadth_strong: bool = False
        self.vap_ratio: Optional[float] = None
        self.vap_dead: bool = False
        self.high_vol_regime: bool = False
        self.round_near: bool = False
        self.crook_up: bool = False
        self.operator_footprint: bool = False
        self.gamma_expiry: bool = False
        self.delta_fade: bool = False
        self.va_breakout: bool = False
        self.tpo_single: bool = False
        self.tight_cross: bool = False
        self.crowd_rush: bool = False
        self.gap_dn: bool = False
        self.gas_ignite: bool = False
        self.flash_sale: bool = False
        self.monopoly: bool = False
        self.ghost: bool = False
        self.doji_last: bool = False
        self.csd_checked: bool = False
        self.fresh_csd: bool = False
        self.flag_count: int = 0
        self.aligned_streak: int = 0
        self.streak_hot: bool = False
        self.secret_agree: bool = False
        self.pd_break: bool = False
        self.poc_near: bool = False
        self.liq_sweep: bool = False
        self.pd_deep: bool = False
        self.htf_sweep: bool = False
        self.lvn_stack: bool = False
        self.stretched: bool = False
        self.fvg15: bool = False
        self.h4_align: bool = False

    def _entry_toxic_block(self, bars: List) -> bool:
        if not self.config.entry_vol_dead_zone or not self.config.entry_gap_dip_zone:
            return False
        if len(bars) < 14:
            return False
        closed = bars[:-1]
        vols = [b.volume for b in closed[-13:-1]]
        if not vols or not sum(vols):
            return False
        vr = closed[-1].volume / (sum(vols) / len(vols))
        lo_v, hi_v = self.config.entry_vol_dead_zone
        if not (lo_v <= vr < hi_v):
            return False
        today = bars[-1].timestamp.date()
        prev_close = None
        for b in reversed(bars):
            if b.timestamp.date() != today:
                prev_close = b.close
                break
        if not prev_close:
            return False
        gap = (bars[-1].close / prev_close - 1.0) * 100
        lo_g, hi_g = self.config.entry_gap_dip_zone
        return lo_g <= gap < hi_g

    def _prev_vix_close(self, d):
        if not self.config.season_vix_close:
            return None
        if self._sv_dates is None:
            self._sv_dates = sorted(self.config.season_vix_close)
        _i = bisect.bisect_left(self._sv_dates, d.isoformat())
        if _i > 0:
            return self.config.season_vix_close[self._sv_dates[_i - 1]]
        return None

    def entry_signal(self, bars: List) -> Optional[object]:
        self.last_adx = adx(bars) if bars else None
        self.bos = False
        r2 = trend_r2([b.close for b in bars]) if bars else None
        self.chop = bool(r2 is not None and r2 < 0.25)
        self.vol_rising = False
        self.vol_dry = False
        if len(bars) >= 3:
            vols = [b.volume for b in bars[-21:-1]]
            avg_vol = sum(vols) / len(vols) if vols else 0.0
            self.vol_rising = bars[-1].volume > bars[-2].volume
            self.vol_dry = bool(avg_vol > 0 and bars[-1].volume < 0.7 * avg_vol)
        self.high_vol_regime = False
        if self.config.high_vol_range_pct > 0 and len(bars) >= 50:
            today = bars[-1].timestamp.date()
            prev_day = None
            for b in reversed(bars[:-1]):
                if b.timestamp.date() != today:
                    prev_day = b.timestamp.date()
                    break
            if prev_day is not None:
                pbars = [b for b in bars if b.timestamp.date() == prev_day]
                if pbars and pbars[0].open > 0:
                    prev_range = (max(x.high for x in pbars) - min(x.low for x in pbars)) / pbars[0].open
                    self.high_vol_regime = bool(prev_range >= self.config.high_vol_range_pct)
        if bars and self.config.event_days:
            day_str = bars[-1].timestamp.strftime("%Y-%m-%d")
            self.event_kind = "event_day" if day_str in self.config.event_days else "normal"
        else:
            self.event_kind = "normal"
        if bars and self.config.blocked_days:
            day_str = bars[-1].timestamp.strftime("%Y-%m-%d")
            self.blocked_today = day_str in self.config.blocked_days
        else:
            self.blocked_today = False
        # exp320 BAKE #53 season veto: Jul/Oct + prior-day VIX close > th (post-2022 gate)
        if bars and self.config.season_veto_th and self.config.season_vix_close \
                and not self.blocked_today:
            _ts = bars[-1].timestamp
            _d = _ts.date() if hasattr(_ts, "date") else _ts
            _gate = (not self.config.season_veto_post_only) or _d >= datetime.date(2022, 1, 1)
            if _gate and _d.month in self.config.season_veto_months:
                if self._sv_dates is None:
                    self._sv_dates = sorted(self.config.season_vix_close)
                _i = bisect.bisect_left(self._sv_dates, _d.isoformat())
                if _i > 0:
                    _pv = self.config.season_vix_close[self._sv_dates[_i - 1]]
                    if _pv > self.config.season_veto_th:
                        self.blocked_today = True
        if self.blocked_today:
            return None
        if self.config.skip_first_bar and bars:
            day = bars[-1].timestamp.date()
            if day != self._last_day:
                self._last_day = day
                return None
        direction = super().entry_signal(bars)
        if direction is None:
            return None
        # exp321: high-VIX call veto (prior-day VIX close > th -> calls blocked)
        # exp322: hi bound add — veto sirf th < pv < hi range me (0 = no upper bound)
        if self.config.call_veto_vix_th and direction.value == "call" and bars:
            _cv_ts = bars[-1].timestamp
            _cv_d = _cv_ts.date() if hasattr(_cv_ts, "date") else _cv_ts
            _cv_pv = self._prev_vix_close(_cv_d)
            if _cv_pv is not None and _cv_pv > self.config.call_veto_vix_th:
                if not (self.config.call_veto_vix_hi and _cv_pv >= self.config.call_veto_vix_hi):
                    return None
        # exp324: rising-VIX call veto (prev-day VIX %change > th -> IV-expansion din calls dead)
        if self.config.call_veto_vchg_th and direction.value == "call" and bars:
            _cg_ts = bars[-1].timestamp
            _cg_d = _cg_ts.date() if hasattr(_cg_ts, "date") else _cg_ts
            if self._sv_dates is None:
                self._sv_dates = sorted(self.config.season_vix_close) if self.config.season_vix_close else []
            _cg_i = bisect.bisect_left(self._sv_dates, _cg_d.isoformat())
            if _cg_i >= 2:
                _cg_pv = self.config.season_vix_close[self._sv_dates[_cg_i - 1]]
                _cg_ppv = self.config.season_vix_close[self._sv_dates[_cg_i - 2]]
                if _cg_ppv and (_cg_pv / _cg_ppv - 1.0) * 100.0 > self.config.call_veto_vchg_th:
                    return None
        # exp322: rising-VIX entry gate (pv > last-N FRED closes ka mean -> naya entry blocked)
        if self.config.entry_vix_ma_len and bars and self.config.season_vix_close:
            _vm_ts = bars[-1].timestamp
            _vm_d = _vm_ts.date() if hasattr(_vm_ts, "date") else _vm_ts
            if self._sv_dates is None:
                self._sv_dates = sorted(self.config.season_vix_close)
            _vm_i = bisect.bisect_left(self._sv_dates, _vm_d.isoformat())
            if _vm_i > 0:
                _vm_pv = self.config.season_vix_close[self._sv_dates[_vm_i - 1]]
                _vm_lo = max(0, _vm_i - int(self.config.entry_vix_ma_len))
                if _vm_i - _vm_lo >= int(self.config.entry_vix_ma_len):
                    _vm_ma = sum(self.config.season_vix_close[self._sv_dates[j]] for j in range(_vm_lo, _vm_i)) / int(self.config.entry_vix_ma_len)
                    if _vm_pv > _vm_ma:
                        return None
        # exp322: early-session call block (theta/IV crush seekh — calls open ke pehle hisse me)
        if self.config.block_call_before and direction.value == "call" and bars:
            _bc_ts = bars[-1].timestamp
            _bc_h = _bc_ts.hour + _bc_ts.minute / 60.0 if hasattr(_bc_ts, "hour") else 0.0
            if _bc_h < self.config.block_call_before:
                return None
        if self.config.pocket_block and len(bars) >= 5:
            closed = bars[:-1]
            l3 = (closed[-1].close / closed[-4].close - 1.0) * 10000
            vols = [b.volume for b in closed[-13:-1]]
            vr = closed[-1].volume / (sum(vols) / len(vols)) if vols and sum(vols) else 0.0
            bp = self.breadth_pos_frac if self.breadth_pos_frac is not None else 0.5
            vd = 0.8 <= vr < 1.0
            if self.config.pocket_l3_block and vd and l3 < -15:
                return None
            if (self.config.pocket_breadth_block and vd
                    and self.config.pocket_breadth_band[0] <= bp < self.config.pocket_breadth_band[1]
                    and (self.breadth_neg_frac or 0.0) >= self.config.pocket_breadth_negmin):
                return None
            _vb = self.config.pocket_breadth_band_vix
            if (_vb and vd and _vb[0] <= bp < _vb[1]
                    and getattr(self, "pocket_vix_regime", False)):
                return None
        if (self.config.entry_vol_dead_zone and self.config.entry_gap_dip_zone
                and self._entry_toxic_block(bars)):
            return None
        # BOOK3 EDIT-4 (Tharp market-type regime gate)
        if self.config.market_type_allow:
            from tradebot.market_type import gate_allows
            if not gate_allows(self.market_type_today, self.config.market_type_allow):
                return None
        if self.config.market_type_align:
            from tradebot.market_type import align_allows
            if not align_allows(self.market_type_today, direction.value):
                return None
        if self.config.block_call_after > 0 and direction.value == "call":
            ts = bars[-1].timestamp
            if ts.hour + ts.minute / 60.0 >= self.config.block_call_after:
                return None
        if self.config.session_block:
            ts = bars[-1].timestamp
            hm = ts.hour + ts.minute / 60.0
            for lo, hi in self.config.session_block:
                if lo <= hm < hi:
                    return None
        if self.config.stoch_rsi_block and direction.value == "put":
            _, dk = self._stoch_rsi_state([b.close for b in bars])
            if dk is not None and dk < 0:
                return None
        if self.config.trend_adx_min > 0:
            value = self.last_adx
            if value is None or value < self.config.trend_adx_min:
                return None
        if self.config.trend_require_macd:
            hist = macd_hist([b.close for b in bars])
            if hist is None:
                return None
            if direction.value == "call" and hist <= 0:
                return None
            if direction.value == "put" and hist >= 0:
                return None
        if self.config.rsi_block_hi > 0 or self.config.rsi_block_lo > 0:
            value = rsi([b.close for b in bars])
            if value is not None:
                if direction.value == "call" and self.config.rsi_block_hi > 0 and value > self.config.rsi_block_hi:
                    return None
                if direction.value == "put" and self.config.rsi_block_lo > 0 and value < self.config.rsi_block_lo:
                    return None
        if self.config.block_sweep_fades and len(bars) >= 13:
            b = bars[-1]
            if direction.value == "call":
                prior_low = min(x.low for x in bars[-13:-1])
                if b.low < prior_low and b.close > prior_low:
                    return None
            else:
                prior_high = max(x.high for x in bars[-13:-1])
                if b.high > prior_high and b.close < prior_high:
                    return None
        if len(bars) >= 13:
            b = bars[-1]
            prior_high = max(x.high for x in bars[-13:-1])
            prior_low = min(x.low for x in bars[-13:-1])
            if (direction.value == "call" and b.close > prior_high) or (direction.value == "put" and b.close < prior_low):
                self.bos = True
        self.breadth_strong = False
        if self.breadth_pos_frac is not None:
            if direction.value == "call" and self.breadth_pos_frac >= 0.7:
                self.breadth_strong = True
            if direction.value == "put" and self.breadth_neg_frac is not None and self.breadth_neg_frac >= 0.7:
                self.breadth_strong = True
        self.vap_ratio = volume_at_price_ratio(bars)
        self.vap_dead = bool(
            self.config.dead_zone_vap > 0
            and self.vap_ratio is not None
            and self.vap_ratio < self.config.dead_zone_vap
        )
        self.round_near = False
        self.bullseye = False
        if self.config.round_dist_atr > 0:
            rnd = round_number_dist(bars)
            self.round_near = rnd is not None and rnd <= self.config.round_dist_atr
            if self.config.bullseye_th > 0:
                self.bullseye = rnd is not None and rnd <= self.config.bullseye_th
        self.crook_up = False
        if direction.value == "call" and len(bars) >= 3:
            for b, p in ((bars[-1], bars[-2]), (bars[-2], bars[-3])):
                if b.low < p.low and b.close > b.open:
                    self.crook_up = True
                    break
        self.operator_footprint = False
        if self.config.operator_sig_lookback > 0 and len(bars) >= 2:
            look = bars[-self.config.operator_sig_lookback:]
            seg = bars[-self.config.operator_sig_p90_bars:] if self.config.operator_sig_p90_bars > 0 else bars
            vols = sorted(x.volume for x in seg)
            th = vols[int(len(vols) * 0.9)]
            for b in look:
                rng = b.high - b.low
                if b.volume >= th and rng > 0 and abs(b.close - b.open) >= self.config.operator_sig_body_frac * rng:
                    self.operator_footprint = True
                    break
        self.gamma_expiry = bool(
            self.config.gamma_expiry_weekdays
            and bars[-1].timestamp.weekday() in self.config.gamma_expiry_weekdays
        )
        self.delta_fade = False
        if len(bars) >= 7 and bars[-1].high > bars[-1].low:
            d6 = sum(
                x.volume * (2 * (x.close - x.low) / (x.high - x.low) - 1)
                for x in bars[-6:] if x.high > x.low  # zero-range bar guard (4y data me bad print mila)
            )
            self.delta_fade = (direction.value == "call" and d6 <= 0) or (
                direction.value == "put" and d6 >= 0
            )
        self.va_breakout = False
        va = self._prev_day_value_area(bars)
        if va is not None:
            val, vah = va
            self.va_breakout = (direction.value == "call" and bars[-1].close > vah) or (
                direction.value == "put" and bars[-1].close < val
            )
        self.tpo_single = False
        if self.config.tpo_single_lookback > 0:
            t = self._tpo_time_at_price(bars, self.config.tpo_single_lookback)
            if t is not None:
                self.tpo_single = t <= self.config.tpo_single_max_time
        self.tight_cross = False
        if self.config.tight_cross_sep > 0 and len(bars) >= 15:
            ev = self.ema_series(bars)[-1]
            vv = self.vwap_series(bars)[-1]
            a = self._atr14(bars)
            if ev is not None and vv is not None and a:
                sgn = 1.0 if direction.value == "call" else -1.0
                self.tight_cross = sgn * (ev - vv) / a <= self.config.tight_cross_sep
        self.gap_dn = False
        if self.config.gap_dn_boost_th < 0:
            a = self._atr14(bars)
            if a:
                dbars = [x for x in bars if x.timestamp.date() == bars[-1].timestamp.date()]
                tail = bars[:-len(dbars)] if dbars and len(bars) > len(dbars) else []
                if dbars and tail:
                    gap = (dbars[0].open - tail[-1].close) / a
                    self.gap_dn = gap <= self.config.gap_dn_boost_th
        self.crowd_rush = False
        if self.config.crowd_rush_th > 0 and len(bars) >= 21:
            vols = [b.volume for b in bars[-21:-1]]
            avg20 = sum(vols) / len(vols) if vols else 0.0
            if avg20 > 0:
                density = sum(b.volume for b in bars[-5:]) / (5.0 * avg20)
                self.crowd_rush = density >= self.config.crowd_rush_th
        self.gas_ignite = False
        self.flash_sale = False
        self.monopoly = False
        self.ghost = False
        if self.config.gas_box_th > 0 and self.config.ignite_vol_th > 0 and len(bars) >= 45:
            a = self._atr14(bars)
            if a:
                box = (max(b.high for b in bars[-12:]) - min(b.low for b in bars[-12:])) / a
                prior = bars[-40:-10]
                base_vol = sum(b.volume for b in prior) / 30.0
                recent_vol = sum(b.volume for b in bars[-10:]) / 10.0
                if box <= self.config.gas_box_th and base_vol > 0 and recent_vol / base_vol >= self.config.ignite_vol_th:
                    self.gas_ignite = True
        self.flash_sale = False
        if self.config.flash_th > 0 and len(bars) >= 25:
            avg20 = sum(b.volume for b in bars[-25:-5]) / 20.0
            if avg20 > 0 and max(b.volume for b in bars[-5:]) / avg20 >= self.config.flash_th:
                self.flash_sale = True
        self.monopoly = False
        if self.config.monop_th > 0 and len(bars) >= 6:
            up = sum(1 for b in bars[-6:] if b.close >= b.open)
            if direction.value.lower() == "put":
                up = 6 - up
            if up >= self.config.monop_th:
                self.monopoly = True
        self.ghost = False
        if self.config.ghost_vol_th > 0 and self.config.ghost_rng_th > 0 and len(bars) >= 25:
            avg20 = sum(b.volume for b in bars[-25:-5]) / 20.0
            if avg20 > 0:
                vavg = sum(b.volume for b in bars[-5:]) / (5.0 * avg20)
                rng = (bars[-1].high - bars[-1].low) / self._atr14(bars)
                if vavg <= self.config.ghost_vol_th and rng >= self.config.ghost_rng_th:
                    self.ghost = True
        self.doji_last = False
        if self.config.doji_body_frac > 0 and len(bars) >= 2:
            c = bars[-2]
            full = c.high - c.low
            if full > 0:
                body = abs(c.close - c.open)
                uw = c.high - max(c.open, c.close)
                lw = min(c.open, c.close) - c.low
                self.doji_last = (body <= self.config.doji_body_frac * full
                                  and uw >= 0.25 * full and lw >= 0.25 * full)
        self.csd_checked = False
        self.fresh_csd = False
        if self.config.csd_lookback > 0 and len(bars) >= 3 + self.config.csd_lookback:
            self.csd_checked = True
            c = bars[-2]
            up = c.close > c.open
            for j in range(len(bars) - 3, len(bars) - 3 - self.config.csd_lookback, -1):
                p = bars[j]
                if up != (p.close > p.open):
                    if up and c.close > p.high:
                        self.fresh_csd = True
                    if (not up) and c.close < p.low:
                        self.fresh_csd = True
                    break
        if self.config.min_truth_score > 0:
            score = self.truth_score(bars, direction.value)
            if score is not None and score < self.config.min_truth_score:
                return None
        self.flag_count = sum(
            1 for f in ("flash_sale", "gas_ignite", "crowd_rush", "gap_dn", "bos")
            if getattr(self, f, False)
        )
        if (self.breadth_pos_frac is not None and self.breadth_neg_frac is not None
                and self.breadth_pos_frac > self.breadth_neg_frac):
            self.flag_count += 1
        if self.config.min_flags > 0 and self.flag_count < self.config.min_flags:
            return None
        self._behaviour_flags(bars, direction)
        return direction

    def _atr14(self, bars: List) -> Optional[float]:
        if len(bars) < 15:
            return None
        trs = [
            max(b.high - b.low, abs(b.high - p.close), abs(b.low - p.close))
            for b, p in zip(bars[-14:], bars[-15:-1])
        ]
        return sum(trs) / len(trs)

    def _stoch_rsi_state(self, closes: List) -> tuple:
        n = 14
        if len(closes) < n + n + 1:
            return None, None
        rsis = []
        ag = al = 0.0
        for i in range(1, n + 1):
            d = closes[i] - closes[i - 1]
            ag += max(d, 0.0)
            al += max(-d, 0.0)
        ag, al = ag / n, al / n
        rsis.append(100.0 if al == 0 else 100.0 - 100.0 / (1.0 + ag / al))
        for i in range(n + 1, len(closes)):
            d = closes[i] - closes[i - 1]
            ag = (ag * (n - 1) + max(d, 0.0)) / n
            al = (al * (n - 1) + max(-d, 0.0)) / n
            rsis.append(100.0 if al == 0 else 100.0 - 100.0 / (1.0 + ag / al))
        if len(rsis) < n + 1:
            return None, None
        win = rsis[-n:]
        lo, hi = min(win), max(win)
        k = 50.0 if hi == lo else (rsis[-1] - lo) / (hi - lo) * 100.0
        pwin = rsis[-n - 1:-1]
        lo2, hi2 = min(pwin), max(pwin)
        kprev = 50.0 if hi2 == lo2 else (rsis[-2] - lo2) / (hi2 - lo2) * 100.0
        return k, k - kprev

    def truth_score(self, bars: List, direction: str) -> Optional[int]:
        if len(bars) < 3:
            return None
        b = bars[-1]
        p = bars[-2]
        rng = b.high - b.low
        if rng <= 0:
            rng = 0.0001
        clv = (b.close - b.low) / rng
        if direction == "call":
            checks = (
                clv >= 0.7,
                b.close > b.open,
                (b.close - b.low) <= (b.high - b.close),
                b.volume > p.volume,
                b.close > p.close,
            )
        else:
            checks = (
                clv <= 0.3,
                b.close < b.open,
                (b.high - b.close) <= (b.close - b.low),
                b.volume > p.volume,
                b.close < p.close,
            )
        return sum(checks)

    def _prev_day_value_area(self, bars: List):
        if not bars:
            return None
        today = bars[-1].timestamp.date()
        prev = None
        for b in reversed(bars[:-1]):
            if b.timestamp.date() != today:
                prev = b.timestamp.date()
                break
        if prev is None:
            return None
        dbars = [b for b in bars if b.timestamp.date() == prev]
        if len(dbars) < 12:
            return None
        bins = {}
        for b in [x for x in bars if x.timestamp.date() <= prev][-500:]:
            rng = b.high - b.low
            if rng <= 0:
                key = round(b.close * 4) / 4
                bins[key] = bins.get(key, 0) + b.volume
                continue
            steps = max(1, int(rng / 0.25))
            per = b.volume / steps
            for k in range(steps):
                key = round((b.low + (k + 0.5) * (rng / steps)) * 4) / 4
                bins[key] = bins.get(key, 0) + per
        if not bins:
            return None
        total = sum(bins.values())
        poc = max(bins, key=bins.get)
        acc = bins[poc]
        lo = hi = poc
        keys = sorted(bins)
        while acc < 0.7 * total:
            i = keys.index(lo)
            j = keys.index(hi)
            nxt_lo = keys[i - 1] if i > 0 else None
            nxt_hi = keys[j + 1] if j + 1 < len(keys) else None
            if nxt_lo is None and nxt_hi is None:
                break
            vlo = bins[nxt_lo] if nxt_lo is not None else -1.0
            vhi = bins[nxt_hi] if nxt_hi is not None else -1.0
            if vhi >= vlo:
                hi = nxt_hi
                acc += max(vhi, 0.0)
            else:
                lo = nxt_lo
                acc += max(vlo, 0.0)
        return lo, hi

    def _tpo_time_at_price(self, bars: List, lookback: int) -> Optional[int]:
        seg = bars[-lookback:]
        if len(seg) < 30:
            return None
        lo = min(x.low for x in seg)
        hi = max(x.high for x in seg)
        nbin = int((hi - lo) / 0.25) + 1
        if nbin < 4 or nbin > 400:
            return None
        price = seg[-1].close
        i = int((price - lo) / 0.25)
        if i < 0 or i >= nbin:
            return None
        bin_lo = lo + i * 0.25
        bin_hi = bin_lo + 0.25
        count = 0
        for x in seg:
            if x.low <= bin_hi and x.high >= bin_lo:
                count += 1
        return count

    def _behaviour_flags(self, bars: List, direction: object) -> None:
        self.or_break = False
        self.range_middle = False
        self.aligned_streak = 0
        self.streak_hot = False
        self.secret_agree = False
        self.pd_break = False
        self.poc_near = False
        self.liq_sweep = False
        self.pd_deep = False
        self.htf_sweep = False
        self.lvn_stack = False
        self.stretched = False
        self.fvg15 = False
        self.h4_align = False
        if not bars:
            return
        day = bars[-1].timestamp.date()
        dbars = [b for b in bars if b.timestamp.date() == day]
        if len(dbars) < 7:
            return
        b = bars[-1]
        dhigh = max(x.high for x in dbars)
        dlow = min(x.low for x in dbars)
        rng = dhigh - dlow
        pos_in_range = (b.close - dlow) / rng if rng > 0 else 0.5
        or_high = max(x.high for x in dbars[:6])
        or_low = min(x.low for x in dbars[:6])
        if direction.value == "call" and b.close > or_high:
            self.or_break = True
        elif direction.value == "put" and b.close < or_low:
            self.or_break = True
        self.range_middle = 0.35 <= pos_in_range <= 0.65
        sgn = 1.0 if direction.value == "call" else -1.0
        self.aligned_streak = 0
        for i in range(len(bars) - 1, 0, -1):
            if sgn * (bars[i].close - bars[i - 1].close) > 0:
                self.aligned_streak += 1
            else:
                break
        self.streak_hot = self.aligned_streak >= self.config.streak_th if self.config.streak_th > 0 else False
        self.secret_agree = False
        atr = self._atr14(bars)
        if atr and len(dbars) >= 4:
            sgn2 = 1.0 if direction.value == "call" else -1.0
            if sgn2 * (b.close - dbars[0].open) >= 0.5 * atr:
                self.secret_agree = True
        self.pd_break = False
        prev_high = prev_low = None
        seen = {day}
        for bb in reversed(bars[:-len(dbars)]):
            d2 = bb.timestamp.date()
            if d2 in seen:
                continue
            seen.add(d2)
            d2bars = [x for x in bars if x.timestamp.date() == d2]
            prev_high = max(x.high for x in d2bars)
            prev_low = min(x.low for x in d2bars)
            break
        if prev_high is not None:
            if direction.value == "call" and b.close > prev_high:
                self.pd_break = True
            elif direction.value == "put" and b.close < prev_low:
                self.pd_break = True
        self.pd_deep = False
        if self.config.pd_deep and prev_high is not None:
            if direction.value == "call" and b.close < prev_low:
                self.pd_deep = True
            elif direction.value == "put" and b.close > prev_high:
                self.pd_deep = True
        self.htf_sweep = False
        if self.config.htf_sweep and len(bars) >= 12:
            hours = {}
            for bb in bars:
                hk = bb.timestamp.replace(minute=0, second=0, microsecond=0)
                h = hours.get(hk)
                if h is None:
                    hours[hk] = [bb.high, bb.low, bb.close]
                else:
                    h[0] = max(h[0], bb.high)
                    h[1] = min(h[1], bb.low)
                    h[2] = bb.close
            hkeys = sorted(hours)
            if hkeys and hkeys[-1] == b.timestamp.replace(minute=0, second=0, microsecond=0):
                hkeys = hkeys[:-1]
            if len(hkeys) >= 3:
                h1 = hours[hkeys[-1]]
                h2 = hours[hkeys[-2]]
                if direction.value == "call" and h1[1] < h2[1] and h1[2] > h2[1]:
                    self.htf_sweep = True
                elif direction.value == "put" and h1[0] > h2[0] and h1[2] < h2[0]:
                    self.htf_sweep = True
        self.lvn_stack = False
        if self.config.lvn_stack and atr and len(bars) >= 30:
            lookback = bars[-31:-1]
            step = 0.25 * atr
            buckets = {}
            for bb in lookback:
                i = int(bb.low / step)
                touched = set()
                while i * step < bb.high:
                    touched.add(round(i * step, 6))
                    i += 1
                for t in touched:
                    v, c = buckets.get(t, (0.0, 0))
                    buckets[t] = (v + bb.volume, c + 1)
            if buckets:
                vols = sorted(v for v, c in buckets.values())
                med = vols[len(vols) // 2]
                lvn = [k for k, (v, c) in buckets.items() if c <= 1 and v <= 0.5 * med]
                if direction.value == "call":
                    self.lvn_stack = any(k <= b.close for k in lvn)
                else:
                    self.lvn_stack = any(k >= b.close for k in lvn)
        self.stretched = False
        if atr and self.config.stretch_th > 0 and len(bars) >= 12:
            hours = {}
            for bb in bars:
                hk = bb.timestamp.replace(minute=0, second=0, microsecond=0)
                h = hours.get(hk)
                if h is None:
                    hours[hk] = [bb.close]
                else:
                    h[0] = bb.close
            hkeys = sorted(hours)
            if hkeys and hkeys[-1] == b.timestamp.replace(minute=0, second=0, microsecond=0):
                hkeys = hkeys[:-1]
            closes = [hours[k][0] for k in hkeys[-9:]]
            if len(closes) >= 3:
                ema = closes[0]
                for c in closes[1:]:
                    ema = ema + (2.0 / (len(closes) + 1)) * (c - ema)
                if abs(b.close - ema) / atr >= self.config.stretch_th:
                    self.stretched = True
        self.fvg15 = False
        if self.config.fvg15 and atr and len(bars) >= 16:
            fifteen = {}
            for bb in bars[:-1]:
                fts = bb.timestamp.replace(minute=(bb.timestamp.minute // 15) * 15, second=0, microsecond=0)
                h = fifteen.get(fts)
                if h is None:
                    fifteen[fts] = [bb.open, bb.high, bb.low, bb.close]
                else:
                    h[1] = max(h[1], bb.high)
                    h[2] = min(h[2], bb.low)
                    h[3] = bb.close
            fkeys = sorted(fifteen)
            for i in range(max(0, len(fkeys) - 4), max(0, len(fkeys) - 2)):
                p2 = fifteen[fkeys[i]]
                p0 = fifteen[fkeys[i + 2]]
                if direction.value == "call" and p2[1] < p0[2] and p2[1] - 0.25 * atr <= b.close <= p0[2] + 0.25 * atr:
                    self.fvg15 = True
                if direction.value == "put" and p2[2] > p0[0] and p0[0] - 0.25 * atr <= b.close <= p2[2] + 0.25 * atr:
                    self.fvg15 = True
        self.h4_align = False
        if self.config.h4_align and len(bars) >= 49:
            h4 = {}
            for bb in bars[:-1]:
                hts = bb.timestamp.replace(hour=(bb.timestamp.hour // 4) * 4, minute=0, second=0, microsecond=0)
                h = h4.get(hts)
                if h is None:
                    h4[hts] = [bb.open, bb.close]
                else:
                    h[1] = bb.close
            hkeys = sorted(h4)
            curk = b.timestamp.replace(hour=(b.timestamp.hour // 4) * 4, minute=0, second=0, microsecond=0)
            if hkeys and hkeys[-1] == curk:
                hkeys = hkeys[:-1]
            if hkeys:
                col = 1 if h4[hkeys[-1]][1] > h4[hkeys[-1]][0] else (-1 if h4[hkeys[-1]][1] < h4[hkeys[-1]][0] else 0)
                if (direction.value == "call" and col > 0) or (direction.value == "put" and col < 0):
                    self.h4_align = True
        self.poc_near = False
        if atr and self.config.poc_th > 0 and dbars:
            step = 0.25 * atr
            buckets = {}
            for bb in dbars:
                i0 = int(bb.low / step)
                i = i0
                while i * step < bb.high:
                    key = round(i * step, 6)
                    buckets[key] = buckets.get(key, 0) + bb.volume
                    i += 1
            if buckets:
                max_vol = max(buckets.values())
                poc_price = min(
                    (k for k, v in buckets.items() if v == max_vol),
                    key=lambda k: abs(b.close - k),
                )
                self.poc_near = abs(b.close - poc_price) / atr <= self.config.poc_th
        self.liq_sweep = False
        if atr and self.config.liq_th > 0 and len(bars) >= 20:
            k = 2
            n = len(bars)
            ph, pl = [], []
            for i in range(k, n - 3):
                if bars[i].high == max(bars[j].high for j in range(i - k, i + k + 1)):
                    ph.append(bars[i].high)
                if bars[i].low == min(bars[j].low for j in range(i - k, i + k + 1)):
                    pl.append(bars[i].low)
            tol = self.config.liq_th * atr
            pool = pl if direction.value == "call" else ph
            level = None
            for j in range(len(pool) - 1, 0, -1):
                if abs(pool[j] - pool[j - 1]) <= tol:
                    level = max(pool[j], pool[j - 1]) if direction.value == "call" else min(pool[j], pool[j - 1])
                    break
            if level is not None:
                if direction.value == "call" and b.low < level and b.close < level:
                    self.liq_sweep = True
                elif direction.value == "put" and b.high > level and b.close > level:
                    self.liq_sweep = True

    def should_exit(self, position: Position, bars: List, current_premium: float) -> Optional[str]:
        st = self._exit_state.setdefault(position.contract, {"peak": position.entry_premium, "bars": 0})
        st["bars"] += 1
        st["peak"] = max(st["peak"], current_premium)

        if current_premium <= position.entry_premium * (1 - self.config.stop_loss_pct / 100.0):
            return "stop_loss"
        if self.config.tp_ride_level_pct and current_premium >= position.entry_premium * (1 + self.config.tp_ride_level_pct / 100.0):
            _sm = None
            if bars:
                _ts_last = getattr(bars[-1], "timestamp", None)
                if _ts_last is not None:
                    _day = _ts_last.date()
                    for _b in bars:
                        _bt = getattr(_b, "timestamp", None)
                        if _bt is not None and _bt.date() == _day:
                            _sm = (_ts_last - _bt).total_seconds() / 60.0
                            break
            if self.config.tp_ride_band and _sm is not None \
                    and self.config.tp_ride_band[0] <= _sm <= self.config.tp_ride_band[1]:
                return "take_profit"
        # exp272 bs-TP bridge: per-position override (default None = config.tp_pct, EXACT-safe)
        _tp_pct = getattr(position, "tp_pct_override", None)
        if _tp_pct is None:
            _tp_pct = self.config.tp_pct
        if self.config.tp_pct and current_premium >= position.entry_premium * (1 + _tp_pct / 100.0):
            return "take_profit"
        if self.config.trail_arm_pct and st["peak"] >= position.entry_premium * (1 + self.config.trail_arm_pct / 100.0):
            _th = st["peak"] * (1 - self.config.trail_give_pct / 100.0)
            if self.config.trail_floor_pct:
                _th = max(_th, position.entry_premium * (1 + self.config.trail_floor_pct / 100.0))
            if current_premium <= _th:
                return "trail_exit"
        # exp297i be-lock bridge: per-position override (None = off, EXACT-safe).
        # Peak trigger ke baad entry ke niche pahla tick = exit (round-trip-into-breach counter).
        _be_trig = getattr(position, "be_lock_trigger_pct", None)
        if _be_trig is not None and st["peak"] >= position.entry_premium * (1 + _be_trig / 100.0) \
                and current_premium < position.entry_premium:
            return "be_lock"
        _mh_vix_ok = True
        if self.config.midhold_cut_vix_th and bars:
            _mh_ts = getattr(bars[-1], "timestamp", None)
            if _mh_ts is not None:
                _mh_d = _mh_ts.date() if hasattr(_mh_ts, "date") else _mh_ts
                _mh_pv = self._prev_vix_close(_mh_d)
                _mh_vix_ok = _mh_pv is not None and _mh_pv > self.config.midhold_cut_vix_th
        if (
            self.config.midhold_cut_bars
            and st["bars"] >= self.config.midhold_cut_bars
            and current_premium < position.entry_premium * (1 + self.config.midhold_cut_th_pct / 100.0)
            and _mh_vix_ok
        ):
            return "midhold_cut"
        # exp323: no-progress cut — bar K tak peak < peak_th AND premium < entry = dead trade
        if self.config.midhold_np_bars and st["bars"] >= self.config.midhold_np_bars:
            _np_vix_ok = True
            if self.config.midhold_np_vix_th and bars:
                _np_ts = getattr(bars[-1], "timestamp", None)
                if _np_ts is not None:
                    _np_d = _np_ts.date() if hasattr(_np_ts, "date") else _np_ts
                    _np_pv = self._prev_vix_close(_np_d)
                    _np_vix_ok = _np_pv is not None and _np_pv > self.config.midhold_np_vix_th
            if (
                _np_vix_ok
                and (st.get("peak") or 0.0) < position.entry_premium * (1 + self.config.midhold_np_peak_pct / 100.0)
                and current_premium < position.entry_premium
            ):
                return "noprogress_cut"
        _ts_bars, _ts_gain = self.config.time_stop_bars, self.config.time_stop_min_gain_pct
        if self.config.time_stop_bars_post and bars:
            _ts_last = getattr(bars[-1], "timestamp", None)
            if _ts_last is not None and _ts_last.date() >= datetime.date(2022, 1, 1):
                _ts_bars, _ts_gain = self.config.time_stop_bars_post, self.config.time_stop_min_gain_pct_post
        if (
            _ts_bars
            and st["bars"] >= _ts_bars
            and current_premium < position.entry_premium * (1 + _ts_gain / 100.0)
        ):
            return "time_stop"
        return super().should_exit(position, bars, current_premium)
