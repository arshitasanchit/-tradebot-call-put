import unittest
from datetime import datetime, timedelta, timezone

from bot2.tradebot.microstructure import (
    MicrostructureConfig,
    MicrostructureEntryFilter,
    news_features,
    order_book_features,
    order_flow_features,
    ohlcv_pressure_proxy,
)


AS_OF = datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc)


def make_bar(timestamp=AS_OF, close=105.0, volume=1000):
    return {
        "timestamp": timestamp,
        "open": close,
        "high": close + 5,
        "low": close - 5,
        "close": close,
        "volume": volume,
    }


class MicrostructureTests(unittest.TestCase):
    def test_order_book_features(self):
        snapshot = {
            "bids": [{"price": 100, "quantity": 150}, {"price": 99, "quantity": 50}],
            "asks": [{"price": 101, "quantity": 50}, {"price": 102, "quantity": 100}],
        }
        features = order_book_features(snapshot, levels=1)
        self.assertAlmostEqual(features["bid_ask_imbalance"], 0.5)
        self.assertAlmostEqual(features["spread_bps"], 1 / 100.5 * 10000)
        self.assertAlmostEqual(features["microprice"], 100.75)

    def test_order_book_rejects_crossed_market(self):
        with self.assertRaises(ValueError):
            order_book_features({"bids": [(102, 1)], "asks": [(101, 1)]})

    def test_order_book_sorts_unsorted_levels(self):
        snapshot = {
            "bids": [(99, 50), (100, 150)],
            "asks": [(102, 100), (101, 50)],
        }
        features = order_book_features(snapshot, levels=1)
        self.assertEqual(features["microprice"], 100.75)
        self.assertEqual(features["bid_ask_imbalance"], 0.5)

    def test_order_flow_uses_explicit_side_and_excludes_future(self):
        trades = [
            {"timestamp": AS_OF - timedelta(minutes=30), "quantity": 100, "aggressor_side": "buy"},
            {"timestamp": AS_OF - timedelta(minutes=15), "quantity": 40, "aggressor_side": "sell"},
            {"timestamp": AS_OF + timedelta(minutes=1), "quantity": 1000, "aggressor_side": "buy"},
        ]
        features = order_flow_features(trades, AS_OF, lookback_minutes=60)
        self.assertEqual(features["trade_count"], 2)
        self.assertEqual(features["buy_volume"], 100)
        self.assertEqual(features["sell_volume"], 40)
        self.assertAlmostEqual(features["order_flow_imbalance"], 60 / 140)
        self.assertEqual(features["cumulative_delta_volume"], 60)

    def test_order_flow_requires_initiation_data(self):
        with self.assertRaises(ValueError):
            order_flow_features(
                [{"timestamp": AS_OF, "quantity": 10}],
                AS_OF,
            )

    def test_news_uses_provided_sentiment_and_excludes_future(self):
        items = [
            {"timestamp": AS_OF - timedelta(minutes=10), "sentiment": 0.8},
            {"timestamp": AS_OF + timedelta(minutes=1), "sentiment": -1.0},
        ]
        features = news_features(items, AS_OF)
        self.assertEqual(features["event_count"], 1)
        self.assertEqual(features["average_sentiment"], 0.8)
        self.assertEqual(features["sentiment_source"], "provided")

    def test_news_missing_score_fails_closed_unless_proxy_enabled(self):
        items = [{"timestamp": AS_OF, "title": "Nifty rallies on strong growth"}]
        genuine = news_features(items, AS_OF)
        self.assertIsNone(genuine["average_sentiment"])
        self.assertEqual(genuine["missing_sentiment_count"], 1)
        proxy = news_features(items, AS_OF, allow_lexicon_proxy=True)
        self.assertGreater(proxy["average_sentiment"], 0)
        self.assertEqual(proxy["sentiment_source"], "lexicon_proxy")

    def test_ohlcv_proxy_is_separate_and_volume_weighted(self):
        bars = [
            make_bar(AS_OF - timedelta(minutes=1), close=110, volume=100),
            make_bar(AS_OF, close=100, volume=100),
        ]
        features = ohlcv_pressure_proxy(bars)
        self.assertEqual(features["bar_count"], 2)
        self.assertAlmostEqual(features["pressure_proxy"], 0.0)
        self.assertEqual(features["relative_volume"], 1.0)

    def test_filter_default_is_disabled(self):
        self.assertTrue(MicrostructureEntryFilter()("call", []))

    def test_filter_fails_closed_when_genuine_data_is_missing(self):
        filter_ = MicrostructureEntryFilter(MicrostructureConfig(min_book_imbalance=0.1))
        self.assertFalse(filter_("call", [make_bar()]))

    def test_filter_uses_genuine_order_book_provider(self):
        snapshot = {"bids": [(100, 150)], "asks": [(101, 50)]}
        filter_ = MicrostructureEntryFilter(
            MicrostructureConfig(min_book_imbalance=0.1),
            order_book_provider=lambda as_of: snapshot,
        )
        self.assertTrue(filter_("call", [make_bar()]))
        self.assertFalse(filter_("put", [make_bar()]))

    def test_filter_explicitly_enables_lexicon_proxy(self):
        items = [{"timestamp": AS_OF, "title": "Nifty rallies on strong growth"}]
        genuine = MicrostructureEntryFilter(
            MicrostructureConfig(min_news_sentiment=0.1),
            news_provider=lambda as_of: items,
        )
        self.assertFalse(genuine("call", [make_bar()]))
        proxy = MicrostructureEntryFilter(
            MicrostructureConfig(
                min_news_sentiment=0.1,
                allow_lexicon_news_proxy=True,
            ),
            news_provider=lambda as_of: items,
        )
        self.assertTrue(proxy("call", [make_bar()]))


if __name__ == "__main__":
    unittest.main()
