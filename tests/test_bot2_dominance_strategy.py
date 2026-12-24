import csv
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from bot2.tradebot.dominance_strategy import (
    BaselineTrade,
    DominanceConfig,
    backtest_dominance,
    load_bars_csv,
    main,
    make_baseline_trades,
    sessions_from_bars,
)
from bot2.tradebot.indicators import Bar


def make_bar(minute, open_, close, high=None, low=None, volume=100):
    return Bar(
        timestamp=datetime(2026, 1, 1, 9, 15, tzinfo=timezone.utc) + timedelta(minutes=minute),
        open=open_,
        high=max(open_, close) + (0.5 if high is None else high),
        low=min(open_, close) - (0.5 if low is None else low),
        close=close,
        volume=volume,
    )


def history(direction, wins, count=100):
    return [
        BaselineTrade(
            signal_index=index,
            entry_index=index + 1,
            exit_index=index + 1,
            direction=direction,
            entry_price=100.0,
            exit_price=101.0 if (index < wins) == (direction == "long") else 99.0,
            pnl=1.0 if index < wins else -1.0,
        )
        for index in range(count)
    ]


def write_csv(path, bars):
    with Path(path).open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["timestamp", "open", "high", "low", "close", "volume"])
        for bar in bars:
            writer.writerow(
                [bar.timestamp.isoformat(), bar.open, bar.high, bar.low, bar.close, bar.volume]
            )


class DominanceStrategyTests(unittest.TestCase):
    def test_fixed_threshold_next_open_and_target_exit(self):
        bars = [make_bar(0, 100, 101), make_bar(1, 100, 106, high=2, low=2)]
        result = backtest_dominance(
            [bars],
            DominanceConfig(lookback=100, threshold_pct=51, target_rupees=5),
            initial_long=history("long", 100),
            initial_short=history("short", 0),
        )
        self.assertEqual(result["overall"]["trades"], 1)
        trade = result["trade_records"][0]
        self.assertEqual(trade["direction"], "long")
        self.assertEqual(trade["signal_index"], 0)
        self.assertEqual(trade["entry_index"], 1)
        self.assertEqual(trade["exit_index"], 1)
        self.assertEqual(trade["entry_price"], 100)
        self.assertEqual(trade["exit_price"], 106)
        self.assertEqual(trade["reason"], "target")
        self.assertEqual(trade["net_pnl_rupees"], 6)
        self.assertFalse(trade["order_flow_genuine"])
        self.assertEqual(result["metadata"]["return_basis"], "underlying_futures_price_proxy_rupees_per_unit_not_option_pnl")

    def test_eod_fallback_and_short_direction(self):
        bars = [make_bar(0, 100, 99), make_bar(1, 100, 94, high=2, low=2)]
        result = backtest_dominance(
            [bars],
            DominanceConfig(lookback=100, threshold_pct=51, target_rupees=1000),
            initial_long=history("long", 0),
            initial_short=history("short", 100),
        )
        trade = result["trade_records"][0]
        self.assertEqual(trade["direction"], "short")
        self.assertEqual(trade["reason"], "eod")
        self.assertEqual(trade["net_pnl_rupees"], 6)
        self.assertEqual(result["overall"]["target_exits"], 0)
        self.assertEqual(result["overall"]["eod_exits"], 1)

    def test_tie_and_below_threshold_fail_closed(self):
        bars = [make_bar(0, 100, 101), make_bar(1, 100, 106)]
        for long_wins, short_wins in ((50, 50), (50, 0)):
            result = backtest_dominance(
                [bars],
                DominanceConfig(lookback=100, threshold_pct=51),
                initial_long=history("long", long_wins),
                initial_short=history("short", short_wins),
            )
            self.assertEqual(result["overall"]["trades"], 0)
            self.assertTrue(all(record["signal"] is None for record in result["records"]))

    def test_history_is_causal_across_sessions(self):
        first = [make_bar(0, 100, 101), make_bar(1, 101, 102), make_bar(2, 102, 103)]
        second = [make_bar(0, 103, 102), make_bar(1, 102, 101), make_bar(2, 101, 100)]
        config = DominanceConfig(lookback=2, threshold_pct=51)
        initial_long = history("long", 2, count=2)
        initial_short = history("short", 0, count=2)
        full = backtest_dominance(
            [first, second], config, initial_long=initial_long, initial_short=initial_short
        )
        prefix = backtest_dominance(
            [first], config, initial_long=initial_long, initial_short=initial_short
        )
        self.assertEqual(full["records"][:3], prefix["records"])
        self.assertTrue(all(trade["entry_index"] < len(first) for trade in full["trade_records"] if trade["session_index"] == 0))
        self.assertTrue(all(trade["exit_index"] < len(second) for trade in full["trade_records"] if trade["session_index"] == 1))

    def test_baseline_uses_candle_color_and_no_overlap(self):
        bars = [make_bar(index, 100 + index, 101 + index if index % 2 == 0 else 99 + index) for index in range(8)]
        trades = make_baseline_trades(bars)
        self.assertTrue(trades)
        self.assertEqual(trades[0].direction, "long")
        self.assertEqual(trades[0].entry_index, 1)
        self.assertEqual(trades[0].exit_index, 1)
        for previous, current in zip(trades, trades[1:]):
            self.assertGreaterEqual(current["signal_index"] if isinstance(current, dict) else current.signal_index, previous.exit_index)

    def test_sessions_filter_and_csv_roundtrip(self):
        bars = [
            make_bar(0, 100, 101),
            make_bar(1, 101, 102),
            Bar(
                timestamp=datetime(2026, 1, 1, 16, 0, tzinfo=timezone.utc),
                open=102,
                high=103,
                low=101,
                close=102,
                volume=100,
            ),
        ]
        sessions = sessions_from_bars(bars, "UTC", "09:15", "15:30")
        self.assertEqual(len(sessions), 1)
        self.assertEqual(len(sessions[0]), 2)
        without_records = backtest_dominance(sessions, include_records=False)
        self.assertNotIn("records", without_records)
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "bars.csv"
            output = Path(directory) / "result.json"
            write_csv(source, bars[:2])
            self.assertEqual(len(load_bars_csv(source)), 2)
            import sys
            old_argv = sys.argv
            try:
                sys.argv = ["dominance_strategy", "--csv", str(source), "--output", str(output), "--lookback", "1", "--timezone", "UTC"]
                main()
            finally:
                sys.argv = old_argv
            payload = json.loads(output.read_text())
            self.assertEqual(payload["processed_sessions"], 1)
            self.assertIn("overall", payload)

    def test_invalid_config_and_bars_are_rejected(self):
        with self.assertRaises(ValueError):
            DominanceConfig(lookback=0)
        with self.assertRaises(ValueError):
            DominanceConfig(target_rupees=0)
        with self.assertRaises(ValueError):
            backtest_dominance([[make_bar(0, 100, 101), make_bar(0, 101, 102)]])


if __name__ == "__main__":
    unittest.main()
