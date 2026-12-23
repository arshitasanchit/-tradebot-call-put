import csv
import math
import random

from tradebot.backtest import load_bars_csv, run_backtest
from tradebot.risk import RiskConfig


def _make_csv(tmp_path, days=3, bars_per_day=60):
    random.seed(3)
    from datetime import datetime, timedelta, timezone

    t = datetime(2026, 3, 2, 13, 30, tzinfo=timezone.utc)
    price = 450.0
    rows = [["timestamp", "open", "high", "low", "close", "volume"]]
    for day in range(days):
        for i in range(bars_per_day):
            drift = 0.4 * math.sin(i / 5.0) + random.uniform(-0.2, 0.2)
            price = max(1.0, price + drift)
            rows.append([t.isoformat(), price, price + 0.2, price - 0.2, price, 1000])
            t += timedelta(minutes=3)
        t += timedelta(hours=15)
    path = tmp_path / "bars.csv"
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows(rows)
    return path


def test_load_bars_csv(tmp_path):
    path = _make_csv(tmp_path)
    bars = load_bars_csv(str(path))
    assert len(bars) == 3 * 60
    assert bars[0].close == float(rows_close(bars, 0))


def rows_close(bars, i):
    return bars[i].close


def test_backtest_runs_and_reports(tmp_path):
    path = _make_csv(tmp_path)
    bars = load_bars_csv(str(path))
    result = run_backtest(
        bars,
        risk_config=RiskConfig(capital=10000.0),
        balance=10000.0,
    )
    assert result.bars == len(bars)
    assert result.trades > 0
    assert result.wins + result.losses == result.trades
    assert len(result.equity_curve) == result.trades + 1
    assert abs(result.total_pnl - (result.final_balance - 10000.0)) < 1e-6


def test_backtest_daily_risk_reset(tmp_path):
    path = _make_csv(tmp_path, days=4)
    bars = load_bars_csv(str(path))
    result = run_backtest(
        bars,
        risk_config=RiskConfig(capital=10000.0, max_trades_per_day=2),
        balance=10000.0,
    )
    assert result.trades <= 2 * 4
