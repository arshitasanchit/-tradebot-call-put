"""exp174 ENTRY-WATER killer tests — toxic entry block (voldead + gap-dip)."""
from datetime import datetime, timedelta, timezone

from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy


class Bar:
    def __init__(self, ts, close, volume, high=None, low=None, open_=None):
        self.timestamp = ts
        self.open = open_ if open_ is not None else close
        self.high = high if high is not None else close
        self.low = low if low is not None else close
        self.close = close
        self.volume = volume


def mk_bars(today_vol, today_close=99.0, prev_close=100.0):
    prev_day = datetime(2025, 1, 5, 20, 0, tzinfo=timezone.utc)
    today = datetime(2025, 1, 6, 14, 0, tzinfo=timezone.utc)
    bars = []
    for i in range(5):
        bars.append(Bar(prev_day + timedelta(minutes=5 * i), prev_close, 1000))
    for i in range(10):
        bars.append(Bar(today + timedelta(minutes=5 * i), today_close, today_vol))
    return bars


def mk_strat(vol_zone=(0.8, 1.0), gap_zone=(-0.5, -0.2)):
    cfg = SmartExitConfig(entry_vol_dead_zone=vol_zone, entry_gap_dip_zone=gap_zone)
    return SmartExitStrategy(cfg)


def test_toxic_block_true_when_voldead_and_gapdip():
    s = mk_strat()
    bars = mk_bars(today_vol=900, today_close=99.55, prev_close=100.0)
    assert 0.8 <= 900 / 1000 < 1.0
    assert -0.5 <= (99.55 / 100.0 - 1) * 100 < -0.2
    assert s._entry_toxic_block(bars) is True


def test_no_block_when_volume_outside_dead_zone():
    s = mk_strat()
    bars = mk_bars(today_vol=2000, today_close=99.55, prev_close=100.0)
    assert s._entry_toxic_block(bars) is False


def test_no_block_when_gap_outside_dip_zone():
    s = mk_strat()
    bars = mk_bars(today_vol=900, today_close=100.2, prev_close=100.0)
    assert s._entry_toxic_block(bars) is False


def test_no_block_when_zones_disabled():
    s = mk_strat(vol_zone=(), gap_zone=())
    bars = mk_bars(today_vol=900, today_close=99.55, prev_close=100.0)
    assert s.config.entry_vol_dead_zone == ()
    assert s._entry_toxic_block(bars) is False


def test_default_config_gate_off():
    cfg = SmartExitConfig()
    assert cfg.entry_vol_dead_zone == () and cfg.entry_gap_dip_zone == ()
