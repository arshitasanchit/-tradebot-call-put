from datetime import datetime, timedelta, timezone

from tradebot.indicators import Bar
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


def test_adx_gate_blocks_weak_trend():
    from tradebot.indicators import Bar

    strat = SmartExitStrategy(SmartExitConfig(trend_adx_min=99.0))
    bars = [
        Bar(timestamp=datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc) + timedelta(minutes=3 * i),
            open=100, high=100.1, low=99.9, close=100, volume=1000)
        for i in range(40)
    ]
    assert strat.entry_signal(bars) is None


def test_macd_gate_blocks_counter_momentum():
    from tradebot.indicators import Bar

    strat = SmartExitStrategy(SmartExitConfig(trend_require_macd=True))
    bars = [
        Bar(timestamp=datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc) + timedelta(minutes=3 * i),
            open=100 - i * 0.5, high=100.5 - i * 0.5, low=99.5 - i * 0.5, close=100 - i * 0.5, volume=1000)
        for i in range(40)
    ]
    assert strat.entry_signal(bars) is None


def test_skip_first_bar_of_new_day():
    from tradebot.indicators import Bar

    strat = SmartExitStrategy(SmartExitConfig(skip_first_bar=True))
    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=3 * i),
            open=100 + i * 0.3, high=100.5 + i * 0.3, low=99.5 + i * 0.3,
            close=100 + i * 0.3, volume=1000)
        for i in range(40)
    ]
    for b in bars[:39]:
        strat.entry_signal([x for x in bars[: bars.index(b) + 1]])
    first_of_next_day = Bar(
        timestamp=base + timedelta(days=1),
        open=111, high=111.5, low=110.5, close=111, volume=1000,
    )
    bars.append(first_of_next_day)
    assert strat.entry_signal(bars) is None


def test_adaptive_sizing_scales_with_adx():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat)
    strat.last_adx = 22.0
    weak = risk.position_size(1.0)
    strat.last_adx = 27.0
    mid = risk.position_size(1.0)
    strat.last_adx = 32.0
    strong = risk.position_size(1.0)
    assert weak < strong
    assert weak == max(1, int(mid * 0.5))
    assert strong == mid * 2


def test_rsi_block_rejects_chase_entries():
    from tradebot.indicators import rsi

    assert rsi([float(i) for i in range(1, 20)]) == 100.0
    assert rsi([float(i) for i in range(20, 1, -1)]) == 0.0
    assert rsi([1.0] * 5) is None

    base = datetime(2024, 1, 2, 9, 30)
    rising = [
        Bar(timestamp=base + timedelta(minutes=3 * i),
            open=100 + i * 0.5, high=100.6 + i * 0.5, low=99.4 + i * 0.5,
            close=100.3 + i * 0.5, volume=1000)
        for i in range(40)
    ]
    strat = SmartExitStrategy(SmartExitConfig(rsi_block_hi=75.0, rsi_block_lo=25.0))
    blocked = 0
    for i in range(15, 40):
        if strat.entry_signal(rising[: i + 1]) is None:
            blocked += 1
    assert blocked == 25
    open_strat = SmartExitStrategy(SmartExitConfig(rsi_block_hi=0.0, rsi_block_lo=0.0))
    open_strat.entry_signal(rising)
    assert open_strat.last_adx is not None


def test_after_loss_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, after_loss_mult=1.5)
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    risk.record_trade_close(-5.0)
    boosted = risk.position_size(1.0)
    risk.record_trade_close(7.0)
    back = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 1.5))
    assert back == normal


def test_consec_loss_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(
        RiskConfig(capital=10000.0), strat, after_loss_mult=1.5,
        consec_loss_mult=1.5, consec_loss_th=2,
    )
    strat.last_adx = 27.0
    normal = risk.position_size(1.0)
    risk.record_trade_close(-5.0)
    after_one = risk.position_size(1.0)
    assert after_one == max(1, int(normal * 1.5))
    risk.record_trade_close(-4.0)
    after_two = risk.position_size(1.0)
    assert after_two == max(1, int(normal * 1.5 * 1.5))
    risk.record_trade_close(7.0)
    assert risk.position_size(1.0) == normal
    risk_off = AdaptiveRiskManager(
        RiskConfig(capital=10000.0), SmartExitStrategy(SmartExitConfig()),
        after_loss_mult=1.5, consec_loss_mult=1.0,
    )
    risk_off.strat_last_adx = None
    risk_off._strategy.last_adx = 27.0
    base_n = risk_off.position_size(1.0)
    risk_off.record_trade_close(-5.0)
    risk_off.record_trade_close(-4.0)
    assert risk_off.position_size(1.0) == max(1, int(base_n * 1.5))


def test_crook_up_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig(trend_adx_min=0.0, trend_require_macd=False,
                                              rsi_block_hi=0.0, rsi_block_lo=0.0,
                                              block_sweep_fades=False))
    from tradebot.confluence import ConfluenceStrategy

    base = ConfluenceStrategy.entry_signal

    def fake_signal(self, bars):
        return Direction.CALL

    ConfluenceStrategy.entry_signal = fake_signal
    try:
        flat = _bars(4, close=100.0)
        assert strat.entry_signal(flat) == Direction.CALL
        assert strat.crook_up is False
        crook_bars = [
            Bar(
                timestamp=datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc) + timedelta(minutes=3 * i),
                open=100.0,
                high=100.5 if i != 2 else 101.5,
                low=100.0 if i != 2 else 99.0,
                close=100.0 if i != 2 else 101.0,
                volume=1000,
            )
            for i in range(4)
        ]
        strat2 = SmartExitStrategy(SmartExitConfig(trend_adx_min=0.0, trend_require_macd=False,
                                                   rsi_block_hi=0.0, rsi_block_lo=0.0,
                                                   block_sweep_fades=False))
        assert strat2.entry_signal(crook_bars) == Direction.CALL
        assert strat2.crook_up is True
    finally:
        ConfluenceStrategy.entry_signal = base

    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat2,
                               crook_up_mult=2.0)
    risk._strategy.last_adx = 27.0
    normal = AdaptiveRiskManager(RiskConfig(capital=10000.0),
                                 SmartExitStrategy(SmartExitConfig()),
                                 crook_up_mult=1.0)
    normal._strategy.last_adx = 27.0
    boosted = risk.position_size(1.0)
    plain = normal.position_size(1.0)
    assert boosted == max(1, int(plain * 2.0))


def test_event_day_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig(event_days=("2026-09-16",)))
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, event_day_mult=1.5)
    strat.last_adx = 27.0
    strat.event_kind = "event_day"
    boosted = risk.position_size(1.0)
    strat.event_kind = "normal"
    normal = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 1.5))


def test_volume_sizing_mults():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat,
                               vol_rising_mult=2.0, vol_dry_mult=0.5)
    strat.last_adx = 27.0
    strat.vol_rising = True
    strat.vol_dry = False
    rising = risk.position_size(1.0)
    strat.vol_rising = False
    strat.vol_dry = True
    dry = risk.position_size(1.0)
    strat.vol_rising = False
    strat.vol_dry = False
    normal = risk.position_size(1.0)
    assert rising == normal * 2
    assert dry == max(1, int(normal * 0.5))


def test_behaviour_sizing_mults():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat,
                               or_break_mult=1.5, range_middle_mult=0.5)
    strat.last_adx = 27.0
    strat.or_break = True
    strat.range_middle = False
    orb = risk.position_size(1.0)
    strat.or_break = False
    strat.range_middle = True
    mid = risk.position_size(1.0)
    strat.or_break = False
    strat.range_middle = False
    normal = risk.position_size(1.0)
    assert orb == max(1, int(normal * 1.5))
    assert mid == max(1, int(normal * 0.5))


def test_trend_r2_and_sweep_block():
    from tradebot.indicators import trend_r2

    assert trend_r2([100.0 + i * 0.5 for i in range(20)]) > 0.99
    assert trend_r2([100, 102, 99, 103, 98, 104, 97, 105, 96, 106] * 2) < 0.05
    assert trend_r2([1.0, 1.0, 1.0]) is None

    base = datetime(2024, 1, 3, 9, 30)
    bars = [
        Bar(timestamp=base + timedelta(minutes=3 * i),
            open=100 - i * 0.1, high=100.5 - i * 0.1, low=99.5 - i * 0.1,
            close=100 - i * 0.1, volume=1000)
        for i in range(30)
    ]
    sweep_bar = Bar(timestamp=base + timedelta(minutes=90),
                    open=97.2, high=101.5, low=96.9, close=97.0, volume=1000)
    bars.append(sweep_bar)
    strat = SmartExitStrategy(SmartExitConfig(block_sweep_fades=True))
    for i in range(len(bars) - 1):
        strat.entry_signal(bars[: i + 1])
    assert strat.entry_signal(bars) is None


def test_bos_sizing_mult():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, bos_mult=1.5)
    strat.last_adx = 27.0
    strat.bos = True
    boosted = risk.position_size(1.0)
    strat.bos = False
    normal = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 1.5))
def test_breadth_strong_sizing_mult():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, breadth_strong_mult=1.25)
    strat.last_adx = 27.0
    strat.breadth_pos_frac = 0.8
    strat.breadth_neg_frac = 0.1
    risk2 = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, breadth_strong_mult=1.0)
    strong = risk.position_size(1.0)
    normal = risk2.position_size(1.0)
    assert strong == max(1, int(normal * 1.25))
    strat.breadth_pos_frac = 0.5
    weak = risk.position_size(1.0)
    assert weak == normal


def test_volume_at_price_ratio():
    from tradebot.indicators import Bar, volume_at_price_ratio
    from datetime import datetime, timezone

    t = datetime(2026, 1, 5, 14, 30, tzinfo=timezone.utc)
    bars = [Bar(timestamp=t, open=100 + i, high=101 + i, low=99 + i, close=100.5 + i, volume=1000) for i in range(30)]
    ratio = volume_at_price_ratio(bars)
    assert ratio is not None and 0.0 <= ratio <= 1.0
    assert volume_at_price_ratio(bars[:2]) is None


def test_dead_zone_sizing_mult():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig(dead_zone_vap=0.15))
    strat.vap_ratio = 0.10
    strat.vap_dead = True
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, dead_zone_mult=1.5)
    risk2 = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, dead_zone_mult=1.0)
    strat.last_adx = 27.0
    dead = risk.position_size(1.0)
    normal = risk2.position_size(1.0)
    assert dead == max(1, int(normal * 1.5))
    strat.vap_dead = False
    live = risk.position_size(1.0)
    assert live == normal


def test_high_vol_regime_flag():
    from tradebot.indicators import Bar
    from datetime import datetime, timedelta, timezone

    t0 = datetime(2026, 1, 5, 14, 30, tzinfo=timezone.utc)
    quiet = [Bar(timestamp=t0 + timedelta(minutes=3 * i), open=100, high=100.05, low=99.95, close=100, volume=1000) for i in range(30)]
    wild = [Bar(timestamp=t0 + timedelta(minutes=3 * i), open=100, high=102, low=98, close=100, volume=1000) for i in range(30)]
    day2 = [Bar(timestamp=t0 + timedelta(days=1, minutes=3 * i), open=100, high=100.05, low=99.95, close=100, volume=1000) for i in range(30)]
    cfg = SmartExitConfig(high_vol_range_pct=0.011)
    strat = SmartExitStrategy(cfg)
    strat.entry_signal(wild + day2)
    assert strat.high_vol_regime is True
    strat2 = SmartExitStrategy(cfg)
    strat2.entry_signal(quiet + day2)
    assert strat2.high_vol_regime is False


def test_high_vol_sizing_mult():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig(high_vol_range_pct=0.011))
    strat.high_vol_regime = True
    strat.last_adx = 27.0
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, high_vol_mult=1.25)
    risk2 = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, high_vol_mult=1.0)
    assert risk.position_size(1.0) == max(1, int(risk2.position_size(1.0) * 1.25))
    strat.high_vol_regime = False
    assert risk.position_size(1.0) == risk2.position_size(1.0)


def test_round_number_dist():
    from tradebot.indicators import Bar, round_number_dist
    from datetime import datetime, timedelta, timezone

    t0 = datetime(2026, 1, 5, 14, 30, tzinfo=timezone.utc)
    near = [Bar(timestamp=t0 + timedelta(minutes=3 * i), open=100, high=100.4, low=99.6, close=100.2, volume=1000) for i in range(20)]
    d = round_number_dist(near, grid=5.0)
    assert d is not None and abs(d - 0.2 / 0.8) < 1e-6
    far = [Bar(timestamp=t0 + timedelta(minutes=3 * i), open=102, high=102.7, low=101.9, close=102.3, volume=1000) for i in range(20)]
    d2 = round_number_dist(far, grid=5.0)
    assert d2 is not None and d2 > 2.0
    assert round_number_dist(near[:5]) is None


def test_round_near_sizing_mult():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig(round_dist_atr=0.5))
    strat.round_near = True
    strat.last_adx = 27.0
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, round_near_mult=1.25)
    risk2 = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, round_near_mult=1.0)
    assert risk.position_size(1.0) == max(1, int(risk2.position_size(1.0) * 1.25))
    strat.round_near = False
    assert risk.position_size(1.0) == risk2.position_size(1.0)


def test_block_call_after_time():
    from tradebot.indicators import Bar
    from tradebot.strategy import Direction
    from tradebot.confluence import ConfluenceStrategy

    base = datetime(2026, 1, 5, 14, 0, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=3 * i),
            open=100, high=100.1, low=99.9, close=100, volume=1000)
        for i in range(20)
    ]
    early_bars = [Bar(timestamp=datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc) + timedelta(minutes=3 * i),
                      open=100, high=100.1, low=99.9, close=100, volume=1000) for i in range(20)]

    orig = ConfluenceStrategy.entry_signal
    try:
        ConfluenceStrategy.entry_signal = lambda self, bs: Direction.CALL
        strat = SmartExitStrategy(SmartExitConfig(block_call_after=13.5))
        assert strat.entry_signal(bars) is None
        assert strat.entry_signal(early_bars) == Direction.CALL

        ConfluenceStrategy.entry_signal = lambda self, bs: Direction.PUT
        strat2 = SmartExitStrategy(SmartExitConfig(block_call_after=13.5))
        assert strat2.entry_signal(bars) == Direction.PUT

        strat3 = SmartExitStrategy(SmartExitConfig())
        assert strat3.entry_signal(bars) == Direction.PUT
    finally:
        ConfluenceStrategy.entry_signal = orig


def _truth_bars(prev_close, prev_vol, o, h, l, c, vol):
    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    return [
        Bar(timestamp=base, open=100.0, high=100.2, low=99.8, close=prev_close, volume=prev_vol),
        Bar(timestamp=base + timedelta(minutes=3), open=prev_close, high=prev_close + 0.1,
            low=prev_close - 0.1, close=prev_close, volume=prev_vol),
        Bar(timestamp=base + timedelta(minutes=6), open=o, high=h, low=l, close=c, volume=vol),
    ]


def _with_fake_signal(direction):
    from contextlib import contextmanager

    @contextmanager
    def patched():
        from tradebot.confluence import ConfluenceStrategy

        base = ConfluenceStrategy.entry_signal
        ConfluenceStrategy.entry_signal = lambda self, bars: direction
        try:
            yield
        finally:
            ConfluenceStrategy.entry_signal = base
    return patched()


def test_truth_score_counts_transparency_checks():
    strat = SmartExitStrategy(SmartExitConfig())
    opaque = _truth_bars(101.0, 1000, 100.5, 100.6, 99.9, 100.0, 900)
    assert strat.truth_score(opaque, "call") == 1
    clear = _truth_bars(100.0, 1000, 100.0, 101.0, 99.95, 100.9, 1200)
    assert strat.truth_score(clear, "call") == 4
    assert strat.truth_score(_bars(2), "call") is None


def test_min_truth_score_blocks_opaque_entries():
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(min_truth_score=3))
        opaque = _truth_bars(101.0, 1000, 100.5, 100.6, 99.9, 100.0, 900)
        assert strat.entry_signal(opaque) is None
        clear = _truth_bars(100.0, 1000, 100.0, 101.0, 99.95, 100.9, 1200)
        assert strat.entry_signal(clear) == Direction.CALL
        assert strat.entry_signal(_bars(2)) == Direction.CALL


def test_min_truth_score_put_direction():
    with _with_fake_signal(Direction.PUT):
        strat = SmartExitStrategy(SmartExitConfig(min_truth_score=3))
        opaque = _truth_bars(99.0, 1000, 99.5, 100.1, 99.4, 100.0, 900)
        assert strat.entry_signal(opaque) is None
        clear = _truth_bars(100.0, 1000, 100.0, 100.05, 99.0, 99.1, 1200)
        assert strat.entry_signal(clear) == Direction.PUT


def test_truth_filter_disabled_by_default():
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig())
        opaque = _truth_bars(101.0, 1000, 100.5, 100.6, 99.9, 100.0, 900)
        assert strat.entry_signal(opaque) == Direction.CALL


def test_operator_footprint_flag_detected():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)

    def sig_bars(vol, close):
        bars = list(_bars(20, close=100.0))
        bars[17] = Bar(timestamp=base + timedelta(minutes=3 * 17), open=100.0, high=102.2,
                       low=99.8, close=close, volume=vol)
        return bars

    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig())
        strat.entry_signal(sig_bars(5000, 102.0))
        assert strat.operator_footprint is True
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2.entry_signal(sig_bars(5000, 100.05))
        assert strat2.operator_footprint is False
        strat3 = SmartExitStrategy(SmartExitConfig())
        strat3.entry_signal(sig_bars(1000, 102.0))
        assert strat3.operator_footprint is True


def test_operator_footprint_sizing_boost():
    from tradebot.risk import AdaptiveRiskManager, RiskConfig

    strat = SmartExitStrategy(SmartExitConfig())
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0), strat, operator_mult=2.0)
    strat.last_adx = 27.0
    strat.operator_footprint = True
    boosted = risk.position_size(1.0)
    strat.operator_footprint = False
    normal = risk.position_size(1.0)
    assert boosted == max(1, int(normal * 2.0))


def _two_day_bars(last_close=101.0, last_ts_day=6):
    from tradebot.indicators import Bar

    bars = []
    for d, day in ((0, 5), (1, last_ts_day)):
        for i in range(14):
            bars.append(Bar(
                timestamp=datetime(2026, 1, day, 9, 30, tzinfo=timezone.utc) + timedelta(minutes=3 * i),
                open=100.0, high=100.3, low=99.7, close=100.0, volume=1000,
            ))
    bars[-1] = Bar(
        timestamp=bars[-1].timestamp, open=100.0, high=last_close + 0.2,
        low=99.9, close=last_close, volume=1000,
    )
    return bars


def test_gamma_expiry_flag():
    from tradebot.indicators import Bar

    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(gamma_expiry_weekdays=(4,)))
        b = _bars(4, close=100.0)
        friday = b[:-1] + [Bar(timestamp=datetime(2026, 1, 9, 10, 0, tzinfo=timezone.utc),
                               open=100.0, high=100.0, low=100.0, close=100.0, volume=1000)]
        strat.entry_signal(friday)
        assert strat.gamma_expiry is True
        monday = b[:-1] + [Bar(timestamp=datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc),
                               open=100.0, high=100.0, low=100.0, close=100.0, volume=1000)]
        strat.entry_signal(monday)
        assert strat.gamma_expiry is False


def test_delta_fade_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig())
        weak = list(_bars(7, close=100.0))
        weak[-6:] = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=100.2, high=100.3,
                low=99.5, close=99.6, volume=1000)
            for i in range(6)
        ]
        strat.entry_signal(weak)
        assert strat.delta_fade is True
        strong = list(_bars(7, close=100.0))
        strong[-6:] = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=99.7, high=100.5,
                low=99.6, close=100.4, volume=1000)
            for i in range(6)
        ]
        strat.entry_signal(strong)
        assert strat.delta_fade is False


def test_va_breakout_flag():
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig())
        strat.entry_signal(_two_day_bars(last_close=101.0))
        assert strat.va_breakout is True
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2.entry_signal(_two_day_bars(last_close=100.0))
        assert strat2.va_breakout is False


def test_tpo_single_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig())
        thick = list(_bars(40, close=100.0))
        strat.entry_signal(thick)
        assert strat.tpo_single is False
        thin = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0, high=100.1,
                low=99.9, close=100.0, volume=1000)
            for i in range(40)
        ]
        thin.append(Bar(timestamp=base + timedelta(minutes=3 * 40), open=100.0,
                        high=110.0, low=100.0, close=105.0, volume=1000))
        strat.entry_signal(thin)
        assert strat.tpo_single is True


def test_tight_cross_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(tight_cross_sep=0.092))
        flat = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0, high=100.3,
                low=99.7, close=100.0, volume=1000)
            for i in range(40)
        ]
        strat.entry_signal(flat)
        assert strat.tight_cross is True
        ext = flat[:-1] + [
            Bar(timestamp=base + timedelta(minutes=3 * 40), open=100.0, high=110.0,
                low=100.0, close=105.0, volume=1000)
        ]
        strat.entry_signal(ext)
        assert strat.tight_cross is False


def test_crowd_rush_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(crowd_rush_th=1.386))
        calm = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0, high=100.3,
                low=99.7, close=100.0, volume=1000)
            for i in range(21)
        ]
        strat.entry_signal(calm)
        assert strat.crowd_rush is False
        rush = calm[:-5] + [
            Bar(timestamp=base + timedelta(minutes=3 * (16 + j)), open=100.0, high=100.3,
                low=99.7, close=100.0, volume=3000)
            for j in range(5)
        ]
        strat.entry_signal(rush)
        assert strat.crowd_rush is True


def test_gap_dn_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(gap_dn_boost_th=-4.567))
        day1 = [
            Bar(timestamp=datetime(2026, 1, 2, 9, 30, tzinfo=timezone.utc) + timedelta(minutes=3 * i),
                open=100.0, high=100.3, low=99.7, close=100.0, volume=1000)
            for i in range(21)
        ]
        flat_day2 = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0, high=100.3,
                low=99.7, close=100.0, volume=1000)
            for i in range(21)
        ]
        strat.entry_signal(day1 + flat_day2)
        assert strat.gap_dn is False
        gapdn_day2 = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=95.0, high=95.3,
                low=94.7, close=95.0, volume=1000)
            for i in range(21)
        ]
        strat.entry_signal(day1 + gapdn_day2)
        assert strat.gap_dn is True


def test_gas_ignite_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(gas_box_th=3.434, ignite_vol_th=1.235))
        calm = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0, high=100.3,
                low=99.7, close=100.0, volume=1000)
            for i in range(45)
        ]
        strat.entry_signal(calm)
        assert strat.gas_ignite is False
        ignited = calm[:-10] + [
            Bar(timestamp=base + timedelta(minutes=3 * (35 + j)), open=100.0, high=100.3,
                low=99.7, close=100.0, volume=3000)
            for j in range(10)
        ]
        strat.entry_signal(ignited)
        assert strat.gas_ignite is True


def test_flash_sale_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(flash_th=1.986))
        calm = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0, high=100.3,
                low=99.7, close=100.0, volume=1000)
            for i in range(25)
        ]
        strat.entry_signal(calm)
        assert strat.flash_sale is False
        flash = calm[:-1] + [
            Bar(timestamp=base + timedelta(minutes=3 * 24), open=100.0, high=100.3,
                low=99.7, close=100.0, volume=4000)
        ]
        strat.entry_signal(flash)
        assert strat.flash_sale is True


def test_monopoly_flag_directional_closes():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    with _with_fake_signal(Direction.PUT):
        strat = SmartExitStrategy(SmartExitConfig(monop_th=4.0))
        down = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=100.6, high=100.8,
                low=100.0, close=100.1, volume=1000)
            for i in range(6)
        ]
        strat.entry_signal(down)
        assert strat.monopoly is True
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(monop_th=4.0))
        strat.entry_signal(down)
        assert strat.monopoly is False


def test_ghost_flag_dry_volume_range():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(ghost_vol_th=0.8, ghost_rng_th=1.2))
        busy = [
            Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0, high=100.3,
                low=99.7, close=100.0, volume=1000)
            for i in range(25)
        ]
        strat.entry_signal(busy)
        assert strat.ghost is False
        ghost = busy[:-5] + [
            Bar(timestamp=base + timedelta(minutes=3 * (20 + j)), open=99.4, high=101.6,
                low=99.2, close=101.4, volume=200)
            for j in range(5)
        ]
        strat.entry_signal(ghost)
        assert strat.ghost is True


def test_flag_count_and_min_flags_block():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0, high=100.3,
            low=99.7, close=100.0, volume=1000)
        for i in range(30)
    ]
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(min_flags=1))
        strat.breadth_pos_frac = 0.6
        strat.breadth_neg_frac = 0.3
        strat.entry_signal(bars)
        assert strat.flag_count >= 1
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(min_flags=1))
        strat.breadth_pos_frac = None
        strat.breadth_neg_frac = None
        assert strat.entry_signal(bars) is None
        assert strat.flag_count == 0


def test_aligned_streak_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0 + i, high=100.5 + i,
            low=99.8 + i, close=100.3 + i, volume=1000)
        for i in range(10)
    ]
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(streak_th=4))
        strat._behaviour_flags(bars, Direction.CALL)
        assert strat.aligned_streak >= 4
        assert strat.streak_hot is True
        strat2 = SmartExitStrategy(SmartExitConfig(streak_th=0))
        strat2._behaviour_flags(bars, Direction.CALL)
        assert strat2.streak_hot is False


def test_secret_agree_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0 + 2 * i,
            high=101.0 + 2 * i, low=99.5 + 2 * i, close=100.8 + 2 * i, volume=1000)
        for i in range(18)
    ]
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig())
        strat._behaviour_flags(bars, Direction.CALL)
        assert strat.secret_agree is True
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2._behaviour_flags(bars, Direction.PUT)
        assert strat2.secret_agree is False


def test_bullseye_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=3 * i), open=105.0, high=105.3,
            low=104.7, close=105.0, volume=1000)
        for i in range(20)
    ]
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(round_dist_atr=0.5, bullseye_th=0.3))
        strat.entry_signal(bars)
        assert strat.bullseye is True
        assert strat.round_near is True
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(round_dist_atr=0.5))
        strat.entry_signal(bars)
        assert strat.bullseye is False


def test_pd_break_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    day1 = [
        Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0 + i * 0.5,
            high=100.8 + i * 0.5, low=99.6 + i * 0.5, close=100.4 + i * 0.5, volume=1000)
        for i in range(10)
    ]
    day2_start = base + timedelta(days=1)
    day2 = [
        Bar(timestamp=day2_start + timedelta(minutes=3 * i), open=110.0 + i,
            high=111.0 + i, low=109.5 + i, close=110.5 + i, volume=1000)
        for i in range(10)
    ]
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig())
        strat._behaviour_flags(day1 + day2, Direction.CALL)
        assert strat.pd_break is True
    with _with_fake_signal(Direction.PUT):
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2._behaviour_flags(day1 + day2, Direction.PUT)
        assert strat2.pd_break is False


def test_poc_near_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=3 * i), open=105.0, high=105.4,
            low=104.6, close=105.0, volume=10000)
        for i in range(20)
    ]
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(poc_th=0.5))
        strat._behaviour_flags(bars, Direction.CALL)
        assert strat.poc_near is True


def test_liq_sweep_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=3 * i), open=105.0, high=105.4,
            low=104.6, close=105.0, volume=10000)
        for i in range(19)
    ]
    bars.append(Bar(timestamp=base + timedelta(minutes=3 * 19), open=104.5,
                    high=105.4, low=104.2, close=104.4, volume=10000))
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(liq_th=0.15))
        strat._behaviour_flags(bars, Direction.CALL)
        assert strat.liq_sweep is True
        strat2 = SmartExitStrategy(SmartExitConfig(liq_th=0.0))
        strat2._behaviour_flags(bars, Direction.CALL)
        assert strat2.liq_sweep is False


def test_pd_deep_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    day1 = [
        Bar(timestamp=base + timedelta(minutes=3 * i), open=100.0 + i * 0.5,
            high=100.8 + i * 0.5, low=99.6 + i * 0.5, close=100.4 + i * 0.5, volume=1000)
        for i in range(10)
    ]
    day2_start = base + timedelta(days=1)
    day2 = [
        Bar(timestamp=day2_start + timedelta(minutes=3 * i), open=98.0 - i,
            high=99.0 - i, low=97.5 - i, close=98.5 - i, volume=1000)
        for i in range(10)
    ]
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(pd_deep=True))
        strat._behaviour_flags(day1 + day2, Direction.CALL)
        assert strat.pd_deep is True
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2._behaviour_flags(day1 + day2, Direction.CALL)
        assert strat2.pd_deep is False


def test_htf_sweep_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 0, tzinfo=timezone.utc)

    def hb(hour, minute, high, low, close):
        return Bar(timestamp=base + timedelta(hours=hour, minutes=minute),
                   open=close + 0.1, high=high, low=low, close=close, volume=1000)

    bars = []
    bars += [hb(0, m, 101.0, 99.0, 100.0) for m in (0, 15, 30, 45)]
    bars += [hb(1, m, 102.0, 100.0, 101.5) for m in (0, 15, 30, 45)]
    bars += [hb(2, m, 101.8, 99.5, 101.0) for m in (0, 15, 30, 45)]
    bars += [hb(3, m, 101.0, 98.5, 100.5) for m in (0, 15, 30, 45)]
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(htf_sweep=True))
        strat._behaviour_flags(bars, Direction.CALL)
        assert strat.htf_sweep is True
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2._behaviour_flags(bars, Direction.CALL)
        assert strat2.htf_sweep is False


def test_lvn_stack_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=3 * i), open=105.0, high=105.4,
            low=104.6, close=105.0, volume=10000)
        for i in range(29)
    ]
    bars[25] = Bar(timestamp=base + timedelta(minutes=3 * 25), open=104.8,
                   high=105.0, low=104.2, close=104.9, volume=50)
    bars.append(Bar(timestamp=base + timedelta(minutes=3 * 29), open=104.8,
                    high=105.0, low=104.2, close=104.9, volume=50))
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(lvn_stack=True))
        strat._behaviour_flags(bars, Direction.CALL)
        assert strat.lvn_stack is True
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2._behaviour_flags(bars, Direction.CALL)
        assert strat2.lvn_stack is False


def test_stretched_flag():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 0, tzinfo=timezone.utc)
    bars = []
    for h in range(3):
        bars += [
            Bar(timestamp=base + timedelta(hours=h, minutes=m), open=100.0,
                high=100.4, low=99.6, close=100.0, volume=1000)
            for m in (0, 15, 30, 45)
        ]
    bars += [
        Bar(timestamp=base + timedelta(hours=3, minutes=m), open=105.0,
            high=105.4, low=104.6, close=105.0, volume=1000)
        for m in (0, 15, 30, 45)
    ]
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(stretch_th=2.0))
        strat._behaviour_flags(bars, Direction.CALL)
        assert strat.stretched is True
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2._behaviour_flags(bars, Direction.CALL)
        assert strat2.stretched is False


def test_fvg15_flag():
    base = datetime(2026, 1, 5, 9, 0, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=5 * i), open=100.0, high=100.4,
            low=99.6, close=100.0, volume=1000)
        for i in range(12)
    ]
    bars += [
        Bar(timestamp=base + timedelta(minutes=60 + 5 * j), open=98.8, high=99.0,
            low=98.6, close=98.8, volume=1000)
        for j in range(3)
    ]
    bars += [
        Bar(timestamp=base + timedelta(minutes=75 + 5 * j), open=101.2, high=101.4,
            low=101.0, close=101.2, volume=1000)
        for j in range(3)
    ]
    bars.append(Bar(timestamp=base + timedelta(minutes=95), open=100.8, high=101.1,
                    low=100.7, close=100.9, volume=1000))
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(fvg15=True))
        strat._behaviour_flags(bars, Direction.CALL)
        assert strat.fvg15 is True
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2._behaviour_flags(bars, Direction.CALL)
        assert strat2.fvg15 is False


def test_h4_align_flag():
    base = datetime(2026, 1, 5, 0, 0, tzinfo=timezone.utc)
    bars = [
        Bar(timestamp=base + timedelta(minutes=5 * i), open=100.0, high=100.6,
            low=99.8, close=100.5, volume=1000)
        for i in range(48)
    ]
    bars.append(Bar(timestamp=base + timedelta(hours=4), open=100.5, high=100.9,
                    low=100.1, close=100.5, volume=1000))
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(h4_align=True))
        strat._behaviour_flags(bars, Direction.CALL)
        assert strat.h4_align is True
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2._behaviour_flags(bars, Direction.CALL)
        assert strat2.h4_align is False


def test_session_block_gate():
    with _with_fake_signal(Direction.CALL):
        strat = SmartExitStrategy(SmartExitConfig(session_block=((10.0, 11.0),)))
        assert strat.entry_signal(_bars(20)) is None
        strat2 = SmartExitStrategy(SmartExitConfig(session_block=((11.0, 12.0),)))
        assert strat2.entry_signal(_bars(20)) == Direction.CALL
        strat3 = SmartExitStrategy(SmartExitConfig())
        assert strat3.entry_signal(_bars(20)) == Direction.CALL


def test_stoch_rsi_block():
    from tradebot.indicators import Bar

    base = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)
    rise = [100.0, 99.1, 98.2, 97.3, 97.6, 97.9, 97.0, 96.1, 95.2, 94.3,
            94.6, 93.7, 94.0, 93.1, 93.4, 93.7, 92.8, 91.9, 92.2, 91.3,
            90.4, 89.5, 88.6, 87.7, 86.8, 87.1, 87.4, 87.7, 86.8, 87.1]
    fall = [100.0, 99.7, 100.6, 100.3, 101.2, 102.1, 103.0, 103.9, 104.8,
            105.7, 105.4, 105.1, 106.0, 105.7, 105.4, 105.1, 106.0, 105.7,
            105.4, 106.3, 106.0, 105.7, 105.4, 105.1, 104.8, 104.5, 104.2,
            105.1, 104.8, 104.5]

    def mk(closes):
        return [Bar(timestamp=base + timedelta(minutes=3 * i), open=c, high=c + 0.2,
                    low=c - 0.2, close=c, volume=1000) for i, c in enumerate(closes)]

    with _with_fake_signal(Direction.PUT):
        strat = SmartExitStrategy(SmartExitConfig(stoch_rsi_block=True))
        assert strat.entry_signal(mk(fall)) is None
        assert strat.entry_signal(mk(rise)) == Direction.PUT
        strat2 = SmartExitStrategy(SmartExitConfig())
        assert strat2.entry_signal(mk(fall)) == Direction.PUT


def test_doji_last_flag():
    with _with_fake_signal(Direction.CALL):
        bars = _bars(20)
        d = bars[-2]
        bars[-2] = Bar(timestamp=d.timestamp, open=100.0, high=101.0,
                       low=99.0, close=100.0, volume=1000)
        strat = SmartExitStrategy(SmartExitConfig(doji_body_frac=0.25))
        assert strat.entry_signal(bars) == Direction.CALL
        assert strat.doji_last is True
        strat2 = SmartExitStrategy(SmartExitConfig())
        strat2.entry_signal(bars)
        assert strat2.doji_last is False
        bars3 = _bars(20)
        strat3 = SmartExitStrategy(SmartExitConfig(doji_body_frac=0.25))
        strat3.entry_signal(bars3)
        assert strat3.doji_last is False


def test_csd_flag():
    with _with_fake_signal(Direction.CALL):
        bars = _bars(20)
        c = bars[-2]
        bars[-2] = Bar(timestamp=c.timestamp, open=100.0, high=100.1,
                       low=99.9, close=100.0, volume=1000)
        opp = bars[-3]
        bars[-3] = Bar(timestamp=opp.timestamp, open=100.05, high=100.06,
                       low=99.95, close=99.98, volume=1000)
        strat = SmartExitStrategy(SmartExitConfig(csd_lookback=4))
        strat.entry_signal(bars)
        assert strat.csd_checked is True and strat.fresh_csd is False
        up_c = bars[-2]
        bars[-2] = Bar(timestamp=up_c.timestamp, open=99.97, high=100.4,
                       low=99.9, close=100.2, volume=1000)
        strat2 = SmartExitStrategy(SmartExitConfig(csd_lookback=4))
        strat2.entry_signal(bars)
        assert strat2.fresh_csd is True
        strat3 = SmartExitStrategy(SmartExitConfig())
        strat3.entry_signal(bars)
        assert strat3.csd_checked is False and strat3.fresh_csd is False
