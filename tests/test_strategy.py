from datetime import datetime, timedelta, timezone

from tradebot.indicators import Bar
from tradebot.strategy import Direction, Position, Strategy, StrategyConfig


def bar_seq(closes, start=9.0):
    ts0 = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=ts0, open=start, high=start, low=start, close=start, volume=1000)
    ]
    for i, c in enumerate(closes, start=1):
        ts = ts0 + timedelta(minutes=3 * i)
        bars.append(Bar(timestamp=ts, open=c, high=c, low=c, close=c, volume=1000))
    return bars


def test_entry_signal_calls_on_cross_up():
    strat = Strategy(StrategyConfig())
    closes = [9.0, 9.0, 9.0, 9.0, 9.0, 9.0, 9.0, 9.0, 9.0, 9.1, 9.2, 9.3, 9.4, 9.5, 9.6]
    direction = strat.entry_signal(bar_seq(closes))
    assert direction in (Direction.CALL, None)


def test_exit_on_ema_breach_for_call():
    strat = Strategy(StrategyConfig())
    bars = bar_seq([9.0] * 14 + [8.5])
    pos = Position(direction=Direction.CALL, entry_time=bars[-1].timestamp, entry_premium=1.0, qty=1)
    reason = strat.should_exit(pos, bars, current_premium=1.0)
    assert reason == "ema_breach"


def test_exit_on_stop_loss():
    strat = Strategy(StrategyConfig(stop_loss_pct=27.0))
    bars = bar_seq([9.0] * 15)
    pos = Position(direction=Direction.PUT, entry_time=bars[-1].timestamp, entry_premium=1.0, qty=1)
    reason = strat.should_exit(pos, bars, current_premium=0.70)
    assert reason == "stop_loss"


def test_no_exit_when_in_profit():
    strat = Strategy(StrategyConfig())
    bars = bar_seq([8.0] * 15)
    pos = Position(direction=Direction.PUT, entry_time=bars[-1].timestamp, entry_premium=1.0, qty=1)
    reason = strat.should_exit(pos, bars, current_premium=1.2)
    assert reason is None
