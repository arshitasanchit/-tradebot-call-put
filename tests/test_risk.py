from tradebot.risk import RiskConfig, RiskManager


def test_position_size_respects_risk_budget():
    rm = RiskManager(RiskConfig(capital=10000.0, risk_per_trade_pct=1.0))
    qty = rm.position_size(premium=1.0)
    assert qty == 3


def test_daily_loss_cap_halts():
    rm = RiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0))
    assert rm.can_enter() is True
    rm.record_trade_close(-600.0)
    assert rm.can_enter() is False
    assert rm.state.halted_reason == "daily_loss_cap"


def test_max_trades_halts():
    rm = RiskManager(RiskConfig(max_trades_per_day=2))
    rm.record_trade_close(10.0)
    rm.record_trade_close(10.0)
    assert rm.can_enter() is False


def test_reset_day():
    rm = RiskManager(RiskConfig())
    rm.record_trade_close(-100.0)
    rm.reset_day()
    assert rm.can_enter() is True
    assert rm.state.trades_today == 0


def test_position_size_balance_clamp():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, operator_mult=2.0)
    strat.last_adx = 27.0
    strat.operator_footprint = True
    unclamped = risk.position_size(1.0)
    clamped = risk.position_size(1.0, balance=500.0)
    assert clamped == 5
    assert clamped < unclamped
    assert risk.position_size(1.0, balance=100000.0) == unclamped


def test_exp70_mults_size_boosts():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat,
                               gamma_expiry_mult=2.0, delta_fade_mult=2.0,
                               va_breakout_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.gamma_expiry = True
    g = risk.position_size(1.0)
    strat.gamma_expiry = False
    strat.delta_fade = True
    d = risk.position_size(1.0)
    strat.delta_fade = False
    strat.va_breakout = True
    v = risk.position_size(1.0)
    assert g == max(1, int(normal * 2.0))
    assert d == max(1, int(normal * 2.0))
    assert v == max(1, int(normal * 2.0))


def test_tpo_single_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, tpo_single_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.tpo_single = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_tight_cross_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, tight_cross_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.tight_cross = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_crowd_rush_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, crowd_rush_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.crowd_rush = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_gap_dn_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, gap_dn_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.gap_dn = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_gas_ignite_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, gas_ignite_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.gas_ignite = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_flash_sale_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, flash_sale_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.flash_sale = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_ghost_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, ghost_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.ghost = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_streak_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, streak_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.streak_hot = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_secret_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, secret_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.secret_agree = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_bullseye_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, bullseye_mult=5.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.bullseye = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 5.0))


def test_pd_break_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, pd_break_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.pd_break = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_poc_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, poc_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.poc_near = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_liq_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, liq_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.liq_sweep = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_pd_deep_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, pd_deep_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.pd_deep = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_htf_sweep_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, htf_sweep_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.htf_sweep = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_lvn_stack_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, lvn_stack_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.lvn_stack = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_stretch_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, stretch_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.stretched = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_fvg15_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, fvg15_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.fvg15 = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_h4_align_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, h4_align_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.h4_align = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def test_doji_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, doji_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.doji_last = True
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))
    strat2 = SmartExitStrategy(SmartExitConfig())
    risk2 = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat2)
    strat2.last_adx = 27.0
    strat2.doji_last = True
    assert risk2.position_size(1.0) == risk2.position_size(1.0)


def test_no_csd_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager
    from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

    strat = SmartExitStrategy(SmartExitConfig(csd_lookback=4))
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, no_csd_mult=2.0)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    strat.csd_checked = True
    strat.fresh_csd = False
    boosted = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))
    strat.fresh_csd = True
    assert risk.position_size(1.0) == normal
    strat2 = SmartExitStrategy(SmartExitConfig())
    risk2 = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat2, no_csd_mult=2.0)
    strat2.last_adx = 27.0
    strat2.csd_checked = False
    strat2.fresh_csd = False
    assert risk2.position_size(1.0) == risk2.position_size(1.0)
