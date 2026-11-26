from datetime import datetime, timedelta, timezone

from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.strategy import Direction, Position


def _pos(premium=1.0):
    return Position(
        direction=Direction.CALL,
        entry_time=datetime(2026, 1, 5, tzinfo=timezone.utc),
        entry_premium=premium,
        qty=1,
        contract="X-1",
    )


def _bars(n=3, close=100.0):
    from tradebot.indicators import Bar

    return [
        Bar(
            timestamp=datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc) + timedelta(minutes=3 * i),
            open=close, high=close, low=close, close=close, volume=1000,
        )
        for i in range(n)
    ]


def test_take_profit_triggers():
    strat = SmartExitStrategy(SmartExitConfig())
    assert strat.should_exit(_pos(), _bars(), 1.11) == "take_profit"
    assert strat.should_exit(_pos(), _bars(), 1.05) is None


def test_stop_loss_before_tp():
    strat = SmartExitStrategy(SmartExitConfig())
    assert strat.should_exit(_pos(), _bars(), 0.70) == "stop_loss"


def test_time_stop_after_max_bars():
    strat = SmartExitStrategy(SmartExitConfig(time_stop_bars=3, time_stop_min_gain_pct=2.0))
    pos = _pos()
    assert strat.should_exit(pos, _bars(), 1.0) is None
    assert strat.should_exit(pos, _bars(), 1.0) is None
    assert strat.should_exit(pos, _bars(), 1.0) == "time_stop"


def test_trailing_exit():
    strat = SmartExitStrategy(SmartExitConfig(trail_arm_pct=8.0, trail_give_pct=4.0, tp_pct=0.0))
    pos = _pos()
    assert strat.should_exit(pos, _bars(), 1.10) is None
    assert strat.should_exit(pos, _bars(), 1.12) is None
    assert strat.should_exit(pos, _bars(), 1.07) == "trail_exit"
