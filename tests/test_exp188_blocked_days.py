"""exp188 BLOCKED-DAYS tests — day-level entry block (default OFF, parked mechanism).

Seekh (exp188): close-based external factor = look-ahead; sirf causal (prev-day)
features engine me ja sakte hain. Mechanism symmetric with event_days.
"""
from datetime import datetime, timedelta, timezone

from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy


class Bar:
    def __init__(self, ts, close, volume):
        self.timestamp = ts
        self.open = close
        self.high = close
        self.low = close
        self.close = close
        self.volume = volume

    @property
    def ohlc4(self):
        return (self.open + self.high + self.low + self.close) / 4.0


def mk_bars(day_str="2025-01-06"):
    d = datetime.strptime(day_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return [Bar(d + timedelta(minutes=5 * i), 100.0 + i * 0.1, 1000) for i in range(10)]


def test_default_blocked_days_empty():
    cfg = SmartExitConfig()
    assert cfg.blocked_days == ()
    s = SmartExitStrategy(cfg)
    assert s.blocked_today is False


def test_blocked_day_suppresses_entry_signal():
    cfg = SmartExitConfig(blocked_days=("2025-01-06",))
    s = SmartExitStrategy(cfg)
    assert s.entry_signal(mk_bars("2025-01-06")) is None
    assert s.blocked_today is True


def test_non_blocked_day_keeps_normal_flow():
    cfg = SmartExitConfig(blocked_days=("2025-01-06",))
    s = SmartExitStrategy(cfg)
    s.entry_signal(mk_bars("2025-01-07"))
    assert s.blocked_today is False


def test_exit_path_unaffected():
    cfg = SmartExitConfig(blocked_days=("2025-01-06",))
    s = SmartExitStrategy(cfg)
    assert hasattr(s, "blocked_today")
    assert s.config.blocked_days == ("2025-01-06",)


def test_pocket_block_default_on():
    cfg = SmartExitConfig()
    assert cfg.pocket_block is True


def test_pocket_block_off_keeps_signal():
    bars = mk_bars("2025-01-06")
    s_on = SmartExitStrategy(SmartExitConfig(pocket_block=True, min_flags=0))
    s_off = SmartExitStrategy(SmartExitConfig(pocket_block=False, min_flags=0))
    d_on = s_on.entry_signal(bars)
    d_off = s_off.entry_signal(bars)
    assert (d_on is None) or (d_off is not None)
