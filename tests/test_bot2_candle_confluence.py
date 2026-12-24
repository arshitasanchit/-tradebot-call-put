import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

from bot2.tradebot.candle_confluence import (
    CandleConfluenceConfig,
    backtest_candle_confluence,
    candle_confluence_series,
    load_bars_csv,
    main,
    render_confluence_svg,
)
from bot2.tradebot.indicators import Bar


def make_config(**changes):
    values = {
        "trend_fast_period": 2,
        "trend_slow_period": 3,
        "momentum_period": 2,
        "volume_lookback": 2,
        "level_lookback": 2,
        "atr_period": 2,
        "min_edge_proxy": 0.1,
        "min_aligned_indicators": 5,
        "forward_bars": 2,
    }
    values.update(changes)
    return CandleConfluenceConfig(**values)


def make_bars(direction=1, count=12):
    bars = []
    price = 100.0
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for index in range(count):
        open_ = price
        close = price + direction
        bars.append(
            Bar(
                timestamp=start + timedelta(minutes=index),
                open=open_,
                high=max(open_, close) + 0.5,
                low=min(open_, close) - 0.5,
                close=close,
                volume=100 + index * 20,
            )
        )
        price = close
    return bars


def write_csv(path, bars, include_volume=True):
    with Path(path).open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["timestamp", "open", "high", "low", "close", "volume"])
        for bar in bars:
            writer.writerow(
                [
                    bar.timestamp.isoformat(),
                    bar.open,
                    bar.high,
                    bar.low,
                    bar.close,
                    bar.volume if include_volume else "",
                ]
            )


class CandleConfluenceTests(unittest.TestCase):
    def test_green_and_red_confluence_are_symmetric_and_labelled_proxy(self):
        config = make_config()
        green = candle_confluence_series(make_bars(1), config)[-1]
        red = candle_confluence_series(make_bars(-1), config)[-1]
        self.assertEqual(green["overpower"], "green")
        self.assertEqual(red["overpower"], "red")
        self.assertTrue(green["all_indicators_aligned"])
        self.assertTrue(red["all_indicators_aligned"])
        self.assertEqual(green["aligned_count"], 5)
        self.assertEqual(red["aligned_count"], 5)
        self.assertGreater(green["edge_proxy"], 0)
        self.assertLess(red["edge_proxy"], 0)
        self.assertFalse(green["order_flow_genuine"])
        self.assertEqual(green["edge_status"], "unverified_proxy")

    def test_series_is_causal_and_warmup_fails_closed(self):
        bars = make_bars()
        full = candle_confluence_series(bars, make_config())
        prefix = candle_confluence_series(bars[:6], make_config())
        self.assertEqual(full[:6], prefix)
        self.assertEqual(full[0]["status"], "not_ready")
        self.assertIsNone(full[0]["signal"])
        self.assertIsNone(full[0]["edge_proxy"])

    def test_backtest_uses_next_open_forward_exit_and_cost(self):
        bars = make_bars()
        config = make_config(cost_bps_per_side=1)
        result = backtest_candle_confluence(bars, config)
        self.assertGreater(result["trades"], 0)
        first = result["trade_records"][0]
        self.assertEqual(first["signal_index"], 2)
        self.assertEqual(first["entry_index"], 3)
        self.assertEqual(first["exit_index"], 4)
        self.assertEqual(first["entry_price"], bars[3].open)
        self.assertEqual(first["exit_price"], bars[4].close)
        expected_gross = (bars[4].close - bars[3].open) / bars[3].open * 100
        self.assertAlmostEqual(first["gross_return_pct"], expected_gross)
        self.assertAlmostEqual(first["net_return_pct"], expected_gross - 0.02)
        self.assertEqual(first["round_trip_cost_bps"], 2)
        self.assertEqual(result["return_basis"], "underlying_price_proxy_not_option_pnl")
        self.assertEqual(result["return_aggregation"], "sum_of_per_trade_net_returns_not_compounded")
        self.assertEqual(len(result["cumulative_return_curve"]), result["trades"] + 1)
        for previous, current in zip(result["trade_records"], result["trade_records"][1:]):
            self.assertGreaterEqual(current["signal_index"], previous["exit_index"])

    def test_win_rate_component_is_sixth_causal_component(self):
        for direction in (1, -1):
            bars = make_bars(direction, count=90)
            config = make_config(
                win_rate_component=True,
                win_rate_lookback=20,
                min_aligned_indicators=6,
            )
            full = candle_confluence_series(bars, config)
            prefix = candle_confluence_series(bars[:6], config)
            self.assertEqual(full[:6], prefix)
            latest = full[-1]
            self.assertEqual(latest["status"], "ready")
            self.assertIn("win_rate", latest["components"])
            self.assertEqual(latest["win_rate_samples"], 20)
            self.assertGreater(latest["win_rate_pct"], 90)
            self.assertTrue(latest["win_rate_active"])
            self.assertEqual(latest["aligned_count"], 6)
            self.assertEqual(latest["win_rate_basis"], "prior_closed_forward_baseline_trades")
            self.assertGreater(latest["win_rate_score"] * direction, 0)

    def test_win_rate_component_requires_history_and_strict_threshold(self):
        short_bars = make_bars(count=40)
        short_config = make_config(
            win_rate_component=True,
            win_rate_lookback=100,
            min_aligned_indicators=6,
        )
        short_records = candle_confluence_series(short_bars, short_config)
        self.assertTrue(any(record["reason"] == "win_rate_warmup" for record in short_records))
        self.assertTrue(all(record["signal"] is None for record in short_records))

        bars = make_bars(count=90)
        config = make_config(
            win_rate_component=True,
            win_rate_lookback=20,
            win_rate_threshold_pct=100,
            min_aligned_indicators=6,
        )
        records = candle_confluence_series(bars, config)
        ready = [record for record in records if record["status"] == "ready"]
        self.assertTrue(ready)
        self.assertTrue(all(not record["win_rate_active"] for record in ready))
        self.assertEqual(backtest_candle_confluence(bars, config)["trades"], 0)

    def test_external_win_rate_values_are_causal_and_length_checked(self):
        bars = make_bars(count=90)
        config = make_config(
            win_rate_component=True,
            win_rate_lookback=20,
            min_aligned_indicators=6,
        )
        values = [None] * len(bars)
        for index in range(20, len(bars)):
            values[index] = {"win_rate_pct": 100, "samples": 20}
        records = candle_confluence_series(bars, config, values)
        self.assertEqual(records[19]["reason"], "win_rate_warmup")
        self.assertEqual(records[20]["win_rate_pct"], 100)
        self.assertTrue(records[20]["win_rate_active"])
        with self.assertRaises(ValueError):
            candle_confluence_series(bars, config, values[:-1])

    def test_break_even_price_and_exit_are_directional(self):
        for direction in (1, -1):
            bars = make_bars(direction)
            config = make_config(
                cost_bps_per_side=1,
                break_even_exit=True,
            )
            result = backtest_candle_confluence(bars, config)
            first = result["trade_records"][0]
            self.assertEqual(first["exit_reason"], "break_even")
            self.assertEqual(first["exit_index"], first["entry_index"])
            self.assertAlmostEqual(first["exit_price"], first["break_even_price"])
            self.assertAlmostEqual(first["net_return_pct"], 0, places=7)
            self.assertGreater(result["break_even_exits"], 0)
            self.assertGreater(result["break_even_trades"], 0)

    def test_zero_cost_break_even_does_not_exit_on_entry_bar(self):
        config = make_config(
            cost_bps_per_side=0,
            break_even_exit=True,
        )
        first = backtest_candle_confluence(make_bars(), config)["trade_records"][0]
        self.assertEqual(first["break_even_price"], first["entry_price"])
        self.assertNotEqual(first["exit_index"], first["entry_index"])

    def test_invalid_bars_and_missing_volume_fail_closed(self):
        bars = make_bars()
        invalid = Bar(
            timestamp=bars[0].timestamp,
            open=100,
            high=90,
            low=110,
            close=100,
            volume=100,
        )
        with self.assertRaises(ValueError):
            candle_confluence_series([invalid], make_config())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bars.csv"
            write_csv(path, bars, include_volume=False)
            with self.assertRaises(ValueError):
                load_bars_csv(path)
            path.write_text("timestamp,open,high,low,close,volume\n")
            with self.assertRaises(ValueError):
                load_bars_csv(path)

    def test_svg_and_standalone_cli_write_json_and_transparent_overlay(self):
        bars = make_bars(count=200)
        records = candle_confluence_series(bars, make_config())
        svg = render_confluence_svg(records)
        self.assertIn("<svg", svg)
        self.assertIn("fill-opacity", svg)
        self.assertIn("not genuine order flow", svg)
        self.assertIn("#9ca3af", svg)
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "bars.csv"
            json_path = Path(directory) / "result.json"
            svg_path = Path(directory) / "result.svg"
            write_csv(csv_path, bars)
            with redirect_stdout(io.StringIO()):
                main(
                    [
                        "--csv",
                        str(csv_path),
                        "--output",
                        str(json_path),
                        "--svg",
                        str(svg_path),
                        "--forward-bars",
                        "2",
                        "--min-edge-proxy",
                        "0.1",
                        "--cost-bps-per-side",
                        "1",
                        "--win-rate-component",
                        "--win-rate-lookback",
                        "20",
                        "--break-even-exit",
                        "--min-aligned-indicators",
                        "6",
                    ]
                )
            payload = json.loads(json_path.read_text())
            self.assertEqual(payload["metadata"]["data_basis"], "OHLCV_proxy")
            self.assertFalse(payload["metadata"]["order_flow_genuine"])
            self.assertEqual(payload["backtest"]["forward_bars"], 2)
            self.assertEqual(payload["backtest"]["round_trip_cost_bps"], 2)
            self.assertTrue(payload["backtest"]["win_rate_component_enabled"])
            self.assertEqual(payload["backtest"]["win_rate_lookback"], 20)
            self.assertEqual(payload["backtest"]["win_rate_threshold_pct"], 90)
            self.assertTrue(payload["backtest"]["break_even_exit_enabled"])
            self.assertGreater(payload["backtest"]["break_even_exits"], 0)
            self.assertIsNotNone(payload["candles"][-1]["win_rate_score"])
            self.assertIn("fill-opacity", svg_path.read_text())


if __name__ == "__main__":
    unittest.main()
