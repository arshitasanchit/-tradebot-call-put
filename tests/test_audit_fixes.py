import threading
import time
import urllib.request
from datetime import datetime, timedelta, timezone

from tradebot.broker.paper import PaperBroker
from tradebot.indicators import Bar, filter_closed_bars
from tradebot.risk import RiskConfig, RiskManager
from tradebot.strategy import Direction, Position, Strategy, StrategyConfig


def bar_in(minutes_ago):
    return Bar(
        timestamp=datetime.now(timezone.utc) - timedelta(minutes=minutes_ago),
        open=100.0, high=100.0, low=100.0, close=100.0, volume=1000,
    )


def test_filter_closed_bars_drops_in_progress_bar():
    bars = [bar_in(10), bar_in(6), bar_in(1)]
    closed = filter_closed_bars(bars, datetime.now(timezone.utc), 3)
    assert len(closed) == 2


def test_ema_breach_only_put_and_call():
    strat = Strategy(StrategyConfig(ema_length=3))
    bars = [
        Bar(timestamp=datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc) + timedelta(minutes=3 * i),
            open=9.0, high=9.0, low=9.0, close=9.0, volume=1000)
        for i in range(5)
    ]
    call_pos = Position(direction=Direction.CALL, entry_time=bars[-1].timestamp, entry_premium=1.0, qty=1)
    assert strat.ema_breach_only(call_pos, bars) is None
    falling = bars + [
        Bar(timestamp=bars[-1].timestamp + timedelta(minutes=3),
            open=8.0, high=8.0, low=8.0, close=8.0, volume=1000)
    ]
    assert strat.ema_breach_only(call_pos, falling) == "ema_breach"
    put_pos = Position(direction=Direction.PUT, entry_time=bars[-1].timestamp, entry_premium=1.0, qty=1)
    assert strat.ema_breach_only(put_pos, falling) is None


def test_risk_multiplier_india():
    rm = RiskManager(RiskConfig(capital=10000.0, risk_per_trade_pct=1.0, option_multiplier=75, stop_loss_pct=27.0))
    assert rm.position_size(100.0) == 1
    rm2 = RiskManager(RiskConfig(capital=100000.0, risk_per_trade_pct=10.0, option_multiplier=75, stop_loss_pct=27.0))
    assert rm2.position_size(100.0) == 4


def test_paper_position_scoping():
    broker = PaperBroker()
    bars = [
        Bar(timestamp=datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc) + timedelta(minutes=3 * i),
            open=10.0, high=10.0, low=10.0, close=10.0, volume=1000)
        for i in range(10)
    ]
    broker.feed_bars(bars)
    contract = broker.pick_contract("SPY", Direction.CALL)
    broker.buy_option(contract, 1, 1.0, direction=Direction.CALL)
    assert broker.open_position(expected_contract=contract) is not None
    assert broker.open_position(expected_contract="OTHER-SYMBOL") is None


def test_api_server_token_auth():
    from tradebot.api_server import ApiServer
    from tradebot.runner import Runner

    class DummyRunner:
        symbol = "SPY"
        broker = type("B", (), {})()
        risk = type("R", (), {"state": type("S", (), {"daily_pnl": 0.0, "trades_today": 0, "halted_reason": None})()})()
        bars = []

    rt = DummyRunner()
    port = 18191
    api = ApiServer(rt, port=port, host="127.0.0.1", token="secret-token")
    api.start()
    time.sleep(0.2)
    try:
        with threading.Lock():
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/status", timeout=3)
                assert False, "should be 401"
            except urllib.error.HTTPError as e:
                assert e.code == 401
        req = urllib.request.Request(f"http://127.0.0.1:{port}/status", headers={"X-Api-Token": "secret-token"})
        import json as j

        assert j.loads(urllib.request.urlopen(req, timeout=3).read())["symbol"] == "SPY"
    finally:
        api.stop()


def test_alpaca_canceled_order_not_filled():
    from tradebot.broker.alpaca import AlpacaBroker

    class FakeResp:
        def __init__(self, payload):
            self.payload = payload

        def raise_for_status(self):
            pass

        def json(self):
            return self.payload

    broker = AlpacaBroker.__new__(AlpacaBroker)
    broker.mode = "paper"
    broker.underlying = "SPY"

    class FakeSession:
        def __init__(self, payloads):
            self.payloads = payloads
            self.calls = 0

        def get(self, *args, **kwargs):
            p = self.payloads[min(self.calls, len(self.payloads) - 1)]
            self.calls += 1
            return FakeResp(p)

    broker.session = FakeSession([{"status": "canceled"}])
    assert broker._wait_fill_price("o1", "SPY260116C00500000") is None
    broker.session = FakeSession([{"status": "rejected"}])
    assert broker._wait_fill_price("o2", "SPY260116C00500000") is None
    broker.session = FakeSession([{"status": "expired"}])
    assert broker._wait_fill_price("o3", "SPY260116C00500000") is None
    broker.session = FakeSession([{"status": "new"}, {"status": "filled", "filled_avg_price": "1.25"}])
    assert broker._wait_fill_price("o4", "SPY260116C00500000") == 1.25


def test_alpaca_buy_sell_return_not_filled_on_failure():
    from tradebot.broker.alpaca import AlpacaBroker

    class FakeResp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"status": "rejected", "id": "x"}

    broker = AlpacaBroker.__new__(AlpacaBroker)
    broker.mode = "paper"
    broker.underlying = "SPY"
    class S:
        def post(self, *a, **k):
            return FakeResp()

        def get(self, *a, **k):
            return FakeResp()

    broker.session = S()
    res = broker.buy_option("SPY260116C00500000", 1, 1.0)
    assert res.filled is False and res.premium == 0.0
    res = broker.sell_option("SPY260116C00500000", 1)
    assert res.filled is False and res.premium == 0.0


def test_persist_state_atomic(tmp_path):
    from tradebot.risk import RiskManager
    from tradebot.runner import Runner

    class DummyBroker:
        pass

    class DummyStrategy:
        pass

    state_path = tmp_path / "state.json"
    runner = Runner(DummyBroker(), DummyStrategy(), RiskManager(RiskConfig()), "SPY", "2026-01-16",
                    state_path=str(state_path))
    runner.current_day = "2026-01-05"
    runner.persist_state()
    import json as _json
    assert _json.loads(state_path.read_text())["current_day"] == "2026-01-05"
    leftovers = [p for p in tmp_path.iterdir() if p.suffix == ".tmp"]
    assert leftovers == []
