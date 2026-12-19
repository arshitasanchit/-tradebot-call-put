from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from tradebot.strategy import Position


@dataclass
class RiskConfig:
    capital: float = 10000.0
    risk_per_trade_pct: float = 1.0
    daily_loss_cap_pct: float = 5.0
    max_trades_per_day: int = 10
    min_premium: float = 0.10
    stop_loss_pct: float = 27.0
    option_multiplier: int = 100


@dataclass
class RiskState:
    daily_pnl: float = 0.0
    trades_today: int = 0
    halted_reason: Optional[str] = None


class RiskManager:
    def __init__(self, config: RiskConfig):
        self.config = config
        self.state = RiskState()

    def reset_day(self) -> None:
        self.state = RiskState()

    def can_enter(self) -> bool:
        if self.state.halted_reason:
            return False
        if self.state.trades_today >= self.config.max_trades_per_day:
            self.state.halted_reason = "max_trades_per_day"
            return False
        loss_cap = self.config.capital * self.config.daily_loss_cap_pct / 100.0
        if self.state.daily_pnl <= -loss_cap:
            self.state.halted_reason = "daily_loss_cap"
            return False
        return True

    def position_size(self, premium: float, balance: Optional[float] = None) -> int:
        if premium < self.config.min_premium:
            return 0
        risk_budget = self.config.capital * self.config.risk_per_trade_pct / 100.0
        stop_risk = premium * self.config.option_multiplier * self.config.stop_loss_pct / 100.0
        if stop_risk <= 0:
            return 0
        qty = max(1, int(risk_budget / stop_risk))
        if balance is not None and premium > 0:
            affordable = int(balance / (premium * self.config.option_multiplier))
            if qty > affordable:
                qty = max(0, affordable)
        return qty

    def record_trade_close(self, pnl: float) -> None:
        self.state.daily_pnl += pnl
        self.state.trades_today += 1
        loss_cap = self.config.capital * self.config.daily_loss_cap_pct / 100.0
        if self.state.daily_pnl <= -loss_cap:
            self.state.halted_reason = "daily_loss_cap"


class AdaptiveRiskManager(RiskManager):
    def __init__(self, config: RiskConfig, strategy, adx_lo_th: float = 25.0, adx_hi_th: float = 30.0, lo_mult: float = 0.5, hi_mult: float = 2.0, after_loss_mult: float = 1.0, event_day_mult: float = 1.0, vol_rising_mult: float = 1.0, vol_dry_mult: float = 1.0, or_break_mult: float = 1.0, range_middle_mult: float = 1.0, chop_mult: float = 1.0, bos_mult: float = 1.0, breadth_strong_mult: float = 1.0, dead_zone_mult: float = 1.0, high_vol_mult: float = 1.0, round_near_mult: float = 1.0, consec_loss_mult: float = 1.0, consec_loss_th: int = 2, crook_up_mult: float = 1.0, operator_mult: float = 1.0, gamma_expiry_mult: float = 1.0, delta_fade_mult: float = 1.0, va_breakout_mult: float = 1.0, tpo_single_mult: float = 1.0, tight_cross_mult: float = 1.0, crowd_rush_mult: float = 1.0, gap_dn_mult: float = 1.0, gas_ignite_mult: float = 1.0, flash_sale_mult: float = 1.0, monopoly_mult: float = 1.0, ghost_mult: float = 1.0, streak_mult: float = 1.0, secret_mult: float = 1.0, bullseye_mult: float = 1.0, pd_break_mult: float = 1.0, poc_mult: float = 1.0, liq_mult: float = 1.0, pd_deep_mult: float = 1.0, htf_sweep_mult: float = 1.0, lvn_stack_mult: float = 1.0, stretch_mult: float = 1.0, fvg15_mult: float = 1.0, h4_align_mult: float = 1.0, doji_mult: float = 1.0, no_csd_mult: float = 1.0, planned_risk_cap_pct: float = 0.0,
                 drawdown_size_dd_th_pct: float = 0.0, drawdown_size_mult: float = 0.5):
        super().__init__(config)
        self._strategy = strategy
        self.adx_lo_th = adx_lo_th
        self.adx_hi_th = adx_hi_th
        self.lo_mult = lo_mult
        self.hi_mult = hi_mult
        self.after_loss_mult = after_loss_mult
        self.event_day_mult = event_day_mult
        self.vol_rising_mult = vol_rising_mult
        self.vol_dry_mult = vol_dry_mult
        self.or_break_mult = or_break_mult
        self.range_middle_mult = range_middle_mult
        self.chop_mult = chop_mult
        self.bos_mult = bos_mult
        self.breadth_strong_mult = breadth_strong_mult
        self.dead_zone_mult = dead_zone_mult
        self.high_vol_mult = high_vol_mult
        self.round_near_mult = round_near_mult
        self.consec_loss_mult = consec_loss_mult
        self.consec_loss_th = consec_loss_th
        self.crook_up_mult = crook_up_mult
        self.operator_mult = operator_mult
        self.gamma_expiry_mult = gamma_expiry_mult
        self.delta_fade_mult = delta_fade_mult
        self.va_breakout_mult = va_breakout_mult
        self.tpo_single_mult = tpo_single_mult
        self.tight_cross_mult = tight_cross_mult
        self.crowd_rush_mult = crowd_rush_mult
        self.gap_dn_mult = gap_dn_mult
        self.gas_ignite_mult = gas_ignite_mult
        self.flash_sale_mult = flash_sale_mult
        self.monopoly_mult = monopoly_mult
        self.ghost_mult = ghost_mult
        self.streak_mult = streak_mult
        self.secret_mult = secret_mult
        self.bullseye_mult = bullseye_mult
        self.doji_mult = doji_mult
        self.no_csd_mult = no_csd_mult
        # BOOK EDIT-2 (Trading in the Zone p87-90 risk pre-definition): planned-risk
        # cap — qty capped so planned risk per trade <= cap% of balance. 0.0 = disabled.
        self.planned_risk_cap_pct = planned_risk_cap_pct
        # BOOK2 EDIT-3 (Market Wizards ch7 "reduce size in drawdown" — PTJ/Seykota/
        # Schwartz): jab balance equity-peak se >= dd_th% niche ho, size ko mult se
        # scale karo. dd_th_pct 0.0 = disabled.
        self.drawdown_size_dd_th_pct = drawdown_size_dd_th_pct
        self.drawdown_size_mult = drawdown_size_mult
        self._equity_peak = None
        self.pd_break_mult = pd_break_mult
        self.poc_mult = poc_mult
        self.liq_mult = liq_mult
        self.pd_deep_mult = pd_deep_mult
        self.htf_sweep_mult = htf_sweep_mult
        self.lvn_stack_mult = lvn_stack_mult
        self.stretch_mult = stretch_mult
        self.fvg15_mult = fvg15_mult
        self.h4_align_mult = h4_align_mult
        self._last_trade_loss = False
        self._consec_losses = 0

    def record_trade_close(self, pnl: float) -> None:
        super().record_trade_close(pnl)
        self._last_trade_loss = pnl <= 0
        self._consec_losses = self._consec_losses + 1 if pnl <= 0 else 0

    def position_size(self, premium: float, balance: Optional[float] = None) -> int:
        base = super().position_size(premium)
        adx_value = getattr(self._strategy, "last_adx", None)
        if adx_value is None or adx_value < self.adx_lo_th:
            base = max(1, int(base * self.lo_mult))
        elif adx_value >= self.adx_hi_th:
            base = max(1, int(base * self.hi_mult))
        if self.after_loss_mult != 1.0 and self._last_trade_loss:
            base = max(1, int(base * self.after_loss_mult))
        if self.consec_loss_mult != 1.0 and self._consec_losses >= self.consec_loss_th:
            base = max(1, int(base * self.consec_loss_mult))
        if self.event_day_mult != 1.0 and getattr(self._strategy, "event_kind", "normal") == "event_day":
            base = max(1, int(base * self.event_day_mult))
        if self.vol_rising_mult != 1.0 and getattr(self._strategy, "vol_rising", False):
            base = max(1, int(base * self.vol_rising_mult))
        if self.vol_dry_mult != 1.0 and getattr(self._strategy, "vol_dry", False):
            base = max(1, int(base * self.vol_dry_mult))
        if self.or_break_mult != 1.0 and getattr(self._strategy, "or_break", False):
            base = max(1, int(base * self.or_break_mult))
        if self.range_middle_mult != 1.0 and getattr(self._strategy, "range_middle", False):
            base = max(1, int(base * self.range_middle_mult))
        if self.chop_mult != 1.0 and getattr(self._strategy, "chop", False):
            base = max(1, int(base * self.chop_mult))
        if self.bos_mult != 1.0 and getattr(self._strategy, "bos", False):
            base = max(1, int(base * self.bos_mult))
        if self.breadth_strong_mult != 1.0 and getattr(self._strategy, "breadth_strong", False):
            base = max(1, int(base * self.breadth_strong_mult))
        if self.dead_zone_mult != 1.0 and getattr(self._strategy, "vap_dead", False):
            base = max(1, int(base * self.dead_zone_mult))
        if self.high_vol_mult != 1.0 and getattr(self._strategy, "high_vol_regime", False):
            base = max(1, int(base * self.high_vol_mult))
        if self.round_near_mult != 1.0 and getattr(self._strategy, "round_near", False):
            base = max(1, int(base * self.round_near_mult))
        if self.crook_up_mult != 1.0 and getattr(self._strategy, "crook_up", False):
            base = max(1, int(base * self.crook_up_mult))
        if self.operator_mult != 1.0 and getattr(self._strategy, "operator_footprint", False):
            base = max(1, int(base * self.operator_mult))
        if self.gamma_expiry_mult != 1.0 and getattr(self._strategy, "gamma_expiry", False):
            base = max(1, int(base * self.gamma_expiry_mult))
        if self.delta_fade_mult != 1.0 and getattr(self._strategy, "delta_fade", False):
            base = max(1, int(base * self.delta_fade_mult))
        if self.va_breakout_mult != 1.0 and getattr(self._strategy, "va_breakout", False):
            base = max(1, int(base * self.va_breakout_mult))
        if self.tpo_single_mult != 1.0 and getattr(self._strategy, "tpo_single", False):
            base = max(1, int(base * self.tpo_single_mult))
        if self.tight_cross_mult != 1.0 and getattr(self._strategy, "tight_cross", False):
            base = max(1, int(base * self.tight_cross_mult))
        if self.crowd_rush_mult != 1.0 and getattr(self._strategy, "crowd_rush", False):
            base = max(1, int(base * self.crowd_rush_mult))
        if self.gap_dn_mult != 1.0 and getattr(self._strategy, "gap_dn", False):
            base = max(1, int(base * self.gap_dn_mult))
        if self.gas_ignite_mult != 1.0 and getattr(self._strategy, "gas_ignite", False):
            base = max(1, int(base * self.gas_ignite_mult))
        if self.flash_sale_mult != 1.0 and getattr(self._strategy, "flash_sale", False):
            base = max(1, int(base * self.flash_sale_mult))
        if self.monopoly_mult != 1.0 and getattr(self._strategy, "monopoly", False):
            base = max(1, int(base * self.monopoly_mult))
        if self.ghost_mult != 1.0 and getattr(self._strategy, "ghost", False):
            base = max(1, int(base * self.ghost_mult))
        if self.streak_mult != 1.0 and getattr(self._strategy, "streak_hot", False):
            base = max(1, int(base * self.streak_mult))
        if self.secret_mult != 1.0 and getattr(self._strategy, "secret_agree", False):
            base = max(1, int(base * self.secret_mult))
        if self.bullseye_mult != 1.0 and getattr(self._strategy, "bullseye", False):
            base = max(1, int(base * self.bullseye_mult))
        if self.doji_mult != 1.0 and getattr(self._strategy, "doji_last", False):
            base = max(1, int(base * self.doji_mult))
        if self.no_csd_mult != 1.0 and getattr(self._strategy, "csd_checked", False) \
                and not getattr(self._strategy, "fresh_csd", False):
            base = max(1, int(base * self.no_csd_mult))
        if self.pd_break_mult != 1.0 and getattr(self._strategy, "pd_break", False):
            base = max(1, int(base * self.pd_break_mult))
        if self.poc_mult != 1.0 and getattr(self._strategy, "poc_near", False):
            base = max(1, int(base * self.poc_mult))
        if self.liq_mult != 1.0 and getattr(self._strategy, "liq_sweep", False):
            base = max(1, int(base * self.liq_mult))
        if self.pd_deep_mult != 1.0 and getattr(self._strategy, "pd_deep", False):
            base = max(1, int(base * self.pd_deep_mult))
        if self.htf_sweep_mult != 1.0 and getattr(self._strategy, "htf_sweep", False):
            base = max(1, int(base * self.htf_sweep_mult))
        if self.lvn_stack_mult != 1.0 and getattr(self._strategy, "lvn_stack", False):
            base = max(1, int(base * self.lvn_stack_mult))
        if self.stretch_mult != 1.0 and getattr(self._strategy, "stretched", False):
            base = max(1, int(base * self.stretch_mult))
        if self.fvg15_mult != 1.0 and getattr(self._strategy, "fvg15", False):
            base = max(1, int(base * self.fvg15_mult))
        if self.h4_align_mult != 1.0 and getattr(self._strategy, "h4_align", False):
            base = max(1, int(base * self.h4_align_mult))
        # BOOK2 EDIT-3 drawdown size-reduction (equity-peak tracking)
        if self.drawdown_size_dd_th_pct > 0 and balance is not None:
            if self._equity_peak is None or balance > self._equity_peak:
                self._equity_peak = balance
            if self._equity_peak and self._equity_peak > 0:
                dd_pct = (self._equity_peak - balance) / self._equity_peak * 100.0
                if dd_pct >= self.drawdown_size_dd_th_pct:
                    base = max(1, int(base * self.drawdown_size_mult))
        # BOOK EDIT-2 planned-risk cap (applies AFTER all boosts, BEFORE affordability)
        if self.planned_risk_cap_pct > 0:
            cap_balance = balance if balance is not None else self.config.capital
            risk_per_qty = premium * self.config.option_multiplier * self.config.stop_loss_pct / 100.0
            if risk_per_qty > 0:
                max_qty = int(self.planned_risk_cap_pct / 100.0 * cap_balance / risk_per_qty)
                base = min(base, max(0, max_qty))
        return self._affordability(base, premium, balance)

    def _affordability(self, qty: int, premium: float, balance: Optional[float]) -> int:
        if balance is None or premium <= 0:
            return qty
        affordable = int(balance / (premium * self.config.option_multiplier))
        if qty > affordable:
            return max(0, affordable)
        return qty
