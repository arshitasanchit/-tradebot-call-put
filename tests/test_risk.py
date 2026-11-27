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
