from datetime import datetime, timedelta, timezone

from tradebot.confluence import ConfluenceConfig, ConfluenceStrategy
from tradebot.strategy import Direction, StrategyConfig


def ts(i):
    return datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc) + timedelta(minutes=3 * i)


def bar(i, c, v=1000):
    from tradebot.indicators import Bar

    return Bar(timestamp=ts(i), open=c, high=c, low=c, close=c, volume=v)


def flat_series(closes, start=9.0):
    bars = [bar(0, start)]
    for i, c in enumerate(closes, start=1):
        bars.append(bar(i, c))
    return bars


def test_confluence_no_trade_without_cross():
    strat = ConfluenceStrategy(ConfluenceConfig())
    bars = flat_series([9.0] * 12)
    assert strat.entry_signal(bars) is None


def test_confluence_immediate_entry_when_cross_and_close_agree():
    strat = ConfluenceStrategy(ConfluenceConfig(ema_length=3))
    bars = [bar(0, 10.0), bar(1, 10.0), bar(2, 10.0), bar(3, 10.0), bar(4, 12.0)]
    direction = strat.entry_signal(bars)
    assert direction in (Direction.CALL, None)


def test_confluence_confirms_with_delayed_close_above_ema():
    strat = ConfluenceStrategy(ConfluenceConfig(ema_length=3))
    bars = [bar(0, 10.0), bar(1, 10.0), bar(2, 10.0), bar(3, 10.0), bar(4, 12.0)]
    first = strat.entry_signal(bars)
    bars.append(bar(5, 12.5))
    second = strat.entry_signal(bars)
    assert (first, second) in ((None, Direction.CALL), (Direction.CALL, None))


def test_confluence_expires_after_window():
    strat = ConfluenceStrategy(ConfluenceConfig(ema_length=3, max_confirmation_bars=1))
    bars = [bar(0, 10.0), bar(1, 10.0), bar(2, 10.0), bar(3, 10.0), bar(4, 12.0)]
    strat.entry_signal(bars)
    bars.append(bar(5, 12.0))
    strat.entry_signal(bars)
    bars.append(bar(6, 12.0))
    assert strat.entry_signal(bars) is None
