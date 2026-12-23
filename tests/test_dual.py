import math
from datetime import datetime, timedelta, timezone

import pytest

from tradebot.broker.base import Broker, OrderResult, Quote
from tradebot.broker.dual import DualBroker
from tradebot.broker.paper import PaperBroker
from tradebot.risk import RiskConfig, RiskManager
from tradebot.runner import Runner
from tradebot.strategy import Direction, Position, Strategy, StrategyConfig


class FakeLiveBroker(Broker):
    def __init__(self):
        self.symbol = "SPY"
        self.position = None
        self.counter = 0
        self.bars = []

    def is_market_open(self):
        return True

    def get_bars(self, symbol, timeframe, limit):
        return self.bars[-limit:]

    def get_option_premium(self, contract):
        if self.position and self.position.contract == contract:
            return Quote(premium=1.0)
        return Quote(premium=1.0)

    def pick_contract(self, symbol, direction):
        self.counter += 1
        return f"LIVE-{symbol}-C{self.counter}" if direction == Direction.CALL else f"LIVE-{symbol}-P{self.counter}"

    def buy_option(self, contract, qty, premium, direction=None):
        self.position = Position(
            direction=direction or Direction.CALL,
            entry_time=self.bars[-1].timestamp if self.bars else None,
            entry_premium=premium,
            qty=qty,
            contract=contract,
        )
        return OrderResult(filled=True, qty=qty, premium=premium, contract=contract)

    def sell_option(self, contract, qty):
        self.position = None
        return OrderResult(filled=True, qty=qty, premium=1.0, contract=contract)

    def open_position(self, expected_contract=None):
        return self.position


def make_runner(primary, mirrors):
    return Runner(
        DualBroker(primary=primary, mirrors=mirrors),
        Strategy(StrategyConfig()),
        RiskManager(RiskConfig(max_trades_per_day=50)),
        "SPY",
        "2026-01-16",
        poll_seconds=1,
        state_path=None,
    )


def osc_bars(count):
    ts0 = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    bars = []
    for i in range(count):
        price = 100.0 + 3.0 * math.sin(i / 5.0)
        bars.append(
            type(
                "B",
                (),
                {
                    "timestamp": ts0 + timedelta(minutes=3 * i),
                    "open": price,
                    "high": price,
                    "low": price,
                    "close": price,
                    "volume": 1000,
                    "ohlc4": price,
                },
            )()
        )
    return bars


def test_dual_enters_both_primary_and_mirror():
    bars = osc_bars(80)
    primary = FakeLiveBroker()
    mirror = PaperBroker(underlying="SPY")
    runner = make_runner(primary, [mirror])
    for n in range(15, 81):
        primary.bars = bars[:n]
        mirror.feed_bars(bars[:n])
        runner.step()
    assert primary.counter >= 1
    traded_paper = mirror.balance != 10000.0 or mirror.position is not None
    assert traded_paper


def test_validate_live_mode_requires_confirmation():
    import os

    from run import validate_live_mode

    validate_live_mode({"alpaca": {"mode": "paper"}})
    old = os.environ.pop("TRADEBOT_CONFIRM_LIVE", None)
    with pytest.raises(RuntimeError):
        validate_live_mode({"alpaca": {"mode": "live"}})
    os.environ["TRADEBOT_CONFIRM_LIVE"] = "yes"
    validate_live_mode({"alpaca": {"mode": "live"}})
    os.environ["TRADEBOT_CONFIRM_LIVE"] = "no"
    with pytest.raises(RuntimeError):
        validate_live_mode({"alpaca": {"mode": "live"}})
    if old is None:
        os.environ.pop("TRADEBOT_CONFIRM_LIVE", None)
    else:
        os.environ["TRADEBOT_CONFIRM_LIVE"] = old
