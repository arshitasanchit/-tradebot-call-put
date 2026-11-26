from datetime import datetime, timedelta, timezone

from tradebot.indicators import Bar, detect_cross, ema, session_vwap


def make_bar(minute_offset, close, volume=1000, open_=None, high=None, low=None):
    ts = datetime(2026, 1, 5, 9, 30) + timedelta(minutes=minute_offset)
    return Bar(
        timestamp=ts,
        open=open_ if open_ is not None else close,
        high=high if high is not None else close,
        low=low if low is not None else close,
        close=close,
        volume=volume,
    )


def test_ema_basic():
    values = [1.0] * 5 + [5.0] * 5
    out = ema(values, 3)
    assert out[0] is None and out[1] is None
    assert out[2] == 1.0
    assert out[9] > 1.0


def test_vwap_session_reset():
    bars = [make_bar(0, 10), make_bar(3, 20)]
    bars.append(
        Bar(
            timestamp=datetime(2026, 1, 6, 9, 30, tzinfo=timezone.utc),
            open=50,
            high=50,
            low=50,
            close=50,
            volume=1000,
        )
    )
    vwap = session_vwap(bars)
    assert vwap[0] == 10.0
    assert vwap[1] == 15.0
    assert vwap[2] == 50.0


def test_detect_cross_up_and_down():
    e = [10.0, 10.0, 12.0, 8.0]
    v = [11.0, 11.0, 11.0, 11.0]
    assert detect_cross(e, v) == "cross_down"
    assert detect_cross(e[:3], v[:3]) == "cross_up"
    assert detect_cross([12.0, 10.0], [11.0, 11.0]) == "cross_down"
    assert detect_cross([12.0, 13.0], [11.0, 11.0]) is None
    assert detect_cross([None, 10.0], [11.0, 11.0]) is None
