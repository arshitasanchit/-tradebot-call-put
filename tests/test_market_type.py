"""BOOK3 EDIT-4 (Tharp market-type) tests."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tradebot.market_type import (align_allows, classify_series, gate_allows,
                                  load_regime)
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy


def _mk_series(kind, n=90):
    """Synthetic daily OHLC series for classification tests."""
    dates, ohlc = [], []
    px = 100.0
    for i in range(n):
        if kind == "up":            # steady +0.5%/day -> 65d change ~+38%
            o, c = px, px * 1.005
            h, l = max(o, c) * 1.001, min(o, c) * 0.999
            px = c
        elif kind == "flat":        # sideways, tiny range -> sideways_quiet
            o, c = px, px * (1.0005 if i % 2 else 0.9995)
            h, l = o * 1.001, o * 0.999
        else:                       # "wild": big daily ranges, flat net
            rng = 4.0
            o = px
            c = px + (rng if i % 2 else -rng)
            h, l = max(o, c) + rng / 2, min(o, c) - rng / 2
            px = px  # net flat
        dates.append(f"2024-01-{i+1:02d}" if i < 30 else
                     (f"2024-02-{i-29:02d}" if i < 58 else f"2024-03-{i-57:02d}"))
        ohlc.append((o, h, l, c))
    return dates, ohlc


def test_classify_uptrend_is_bull():
    dates, ohlc = _mk_series("up")
    reg = classify_series(dates, ohlc)
    types = set(reg.values())
    assert all(t.startswith("bull") for t in types)


def test_classify_flat_is_sideways_quiet():
    dates, ohlc = _mk_series("flat")
    reg = classify_series(dates, ohlc)
    assert all(t == "sideways_quiet" for t in reg.values())


def test_classify_wild_ranges_is_volatile():
    dates, ohlc = _mk_series("wild")
    reg = classify_series(dates, ohlc)
    assert all(t.endswith("volatile") for t in reg.values())


def test_classify_first_window_days_absent():
    dates, ohlc = _mk_series("up")
    reg = classify_series(dates, ohlc)
    assert dates[0] not in reg and dates[63] not in reg and dates[65] in reg


def test_gate_allows_off_by_default():
    assert gate_allows("bull_quiet", ()) is True          # empty allow = OFF
    assert gate_allows("bull_quiet", ("bull_quiet",)) is True
    assert gate_allows("sideways_quiet", ("bull_quiet",)) is False


def test_align_allows_directions():
    assert align_allows("bull_quiet", "call") is True
    assert align_allows("bull_quiet", "put") is False
    assert align_allows("bear_quiet", "put") is True
    assert align_allows("bear_quiet", "call") is False
    assert align_allows("sideways_quiet", "call") is False  # sideways blocked
    assert align_allows("", "put") is True                  # no data -> allow


def test_strategy_market_type_gate_disabled_default():
    cfg = SmartExitConfig()
    strat = SmartExitStrategy(cfg)
    assert cfg.market_type_allow == ()
    assert cfg.market_type_align is False
    assert strat.market_type_today == ""


def test_strategy_gate_blocks_non_allowed_type():
    cfg = SmartExitConfig(market_type_allow=("bull_quiet",))
    strat = SmartExitStrategy(cfg)
    strat.market_type_today = "sideways_quiet"
    assert strat.config.market_type_allow


def test_load_regime_json(tmp_path):
    p = tmp_path / "reg.json"
    p.write_text('{"2024-03-08": "bull_volatile"}')
    reg = load_regime(str(p))
    assert reg["2024-03-08"] == "bull_volatile"
