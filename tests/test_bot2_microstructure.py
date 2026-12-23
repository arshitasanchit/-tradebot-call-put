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
from bot2.tradebot.microstructure_adapters import (
    news_from_gdelt,
    nse_jiffies_to_datetime,
    order_book_from_upstox,
    order_events_from_nse_fao,
    order_flow_from_nse_fao_trades,
    order_flow_from_upstox_order_history,
    parse_timestamp,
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
        snapshot = {"timestamp": AS_OF, "bids": [(100, 150)], "asks": [(101, 50)]}
        filter_ = MicrostructureEntryFilter(
            MicrostructureConfig(min_book_imbalance=0.1),
            order_book_provider=lambda as_of: snapshot,
        )
        self.assertTrue(filter_("call", [make_bar()]))
        self.assertFalse(filter_("put", [make_bar()]))

    def test_filter_rejects_missing_or_future_book_timestamp(self):
        snapshot = {"bids": [(100, 150)], "asks": [(101, 50)]}
        missing = MicrostructureEntryFilter(
            MicrostructureConfig(min_book_imbalance=0.1),
            order_book_provider=lambda as_of: snapshot,
        )
        self.assertFalse(missing("call", [make_bar()]))
        future = MicrostructureEntryFilter(
            MicrostructureConfig(min_book_imbalance=0.1),
            order_book_provider=lambda as_of: {
                **snapshot,
                "timestamp": AS_OF + timedelta(minutes=1),
            },
        )
        self.assertFalse(future("call", [make_bar()]))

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


class MicrostructureAdapterTests(unittest.TestCase):
    def test_upstox_market_level_and_epoch_milliseconds(self):
        feed = {
            "currentTs": "1740727891739",
            "feeds": {
                "NSE_FO|1": {
                    "fullFeed": {
                        "marketFF": {
                            "marketLevel": {
                                "bidAskQuote": [
                                    {"bidQ": "50", "bidP": 99, "askQ": "60", "askP": 102},
                                    {"bidQ": "150", "bidP": 100, "askQ": "50", "askP": 101},
                                ]
                            }
                        }
                    }
                }
            },
        }
        snapshot = order_book_from_upstox(feed)
        self.assertEqual(
            snapshot["timestamp"],
            datetime.fromtimestamp(1740727891.739, timezone.utc),
        )
        self.assertEqual([level["price"] for level in snapshot["bids"]], [100, 99])
        self.assertEqual([level["price"] for level in snapshot["asks"]], [101, 102])
        self.assertEqual(order_book_features(snapshot, levels=2)["levels"], 2)

    def test_upstox_first_depth_fallback_and_missing_side(self):
        snapshot = order_book_from_upstox(
            {
                "currentTs": 1740729566039,
                "firstDepth": {"bidQ": "75", "bidP": 225.4, "askQ": "150", "askP": 225.7},
            }
        )
        self.assertEqual(snapshot["bids"][0]["quantity"], 75)
        self.assertEqual(snapshot["asks"][0]["price"], 225.7)
        with self.assertRaises(ValueError):
            order_book_from_upstox(
                {"currentTs": 1740729566039, "firstDepth": {"bidP": 225.4, "bidQ": "75"}}
            )

    def test_upstox_rejects_malformed_or_crossed_depth(self):
        with self.assertRaises(ValueError):
            order_book_from_upstox(
                {
                    "currentTs": 1740729566039,
                    "marketLevel": {"bidAskQuote": [None]},
                }
            )
        with self.assertRaises(ValueError):
            order_book_from_upstox(
                {
                    "currentTs": 1740729566039,
                    "firstDepth": {"bidP": 102, "bidQ": 1, "askP": 101, "askQ": 1},
                }
            )

    def test_upstox_user_order_side_is_not_market_initiation(self):
        adapted = order_flow_from_upstox_order_history(
            [
                {
                    "exchange_timestamp": "03-Aug-2017 15:03:42",
                    "quantity": "75",
                    "average_price": 225.7,
                    "transaction_type": "BUY",
                    "trade_id": "t1",
                    "exchange_order_id": "o1",
                }
            ]
        )
        self.assertEqual(
            adapted[0]["timestamp"],
            datetime(2017, 8, 3, 9, 33, 42, tzinfo=timezone.utc),
        )
        self.assertEqual(adapted[0]["order_side"], "BUY")
        self.assertNotIn("aggressor_side", adapted[0])
        with self.assertRaises(ValueError):
            order_flow_features(adapted, adapted[0]["timestamp"])

    def test_upstox_explicit_initiation_is_preserved(self):
        adapted = order_flow_from_upstox_order_history(
            [
                {
                    "exchange_timestamp": "03-Aug-2017 15:03:42",
                    "quantity": 75,
                    "transaction_type": "BUY",
                    "aggressor_side": "sell",
                }
            ]
        )
        features = order_flow_features(adapted, adapted[0]["timestamp"])
        self.assertEqual(features["sell_volume"], 75)
        self.assertEqual(features["buy_volume"], 0)

    def test_gdelt_seendate_tone_scaling_and_future_exclusion(self):
        items = news_from_gdelt(
            [
                {
                    "seendate": "20260105100000",
                    "title": "Nifty rallies",
                    "url": "https://example.com/news",
                    "tone": "50",
                },
                {"seendate": "20260105100100", "title": "future", "tone": "-100"},
            ]
        )
        self.assertEqual(items[0]["timestamp"], AS_OF)
        self.assertEqual(items[0]["sentiment"], 0.5)
        self.assertEqual(items[0]["sentiment_source"], "gdelt_tone_scaled")
        features = news_features(items, AS_OF)
        self.assertEqual(features["event_count"], 1)
        self.assertEqual(features["average_sentiment"], 0.5)
        self.assertEqual(features["sentiment_source"], "gdelt_tone_scaled")

    def test_gdelt_missing_or_invalid_sentiment_fails_closed(self):
        items = news_from_gdelt([{"seendate": "20260105100000", "title": "no score"}])
        features = news_features(items, AS_OF)
        self.assertIsNone(features["average_sentiment"])
        self.assertEqual(features["missing_sentiment_count"], 1)
        with self.assertRaises(ValueError):
            news_from_gdelt([{"seendate": "20260105100000", "tone": 101}])
        canonical = news_from_gdelt([{"timestamp": AS_OF, "sentiment": 0.2}])
        self.assertEqual(canonical[0]["timestamp_basis"], "provided_timestamp")

    def test_nse_jiffies_and_trade_columns_do_not_invent_side(self):
        epoch = datetime(1980, 1, 1, tzinfo=timezone.utc)
        jiffies = str(int((AS_OF - epoch).total_seconds() * 65536))
        self.assertEqual(nse_jiffies_to_datetime(jiffies, timezone.utc), AS_OF)
        adapted = order_flow_from_nse_fao_trades(
            [
                {
                    "Trade Time (Jiffies)": jiffies,
                    "Trade Price": "0000012345",
                    "Strike Price": "00010150",
                    "Trade Quantity": "00000100",
                    "Symbol": "bbbbbbbNIFTY",
                    "Instrument": "OPTIDX",
                    "Expiry Date": "28JAN2026",
                    "Option Type": "CE",
                    "Trade Number": "123",
                    "Buy Order Number": "buy-order",
                    "Sell Order Number": "sell-order",
                }
            ],
            timezone.utc,
            "shares",
        )
        self.assertEqual(adapted[0]["price"], 123.45)
        self.assertEqual(adapted[0]["strike"], 101.5)
        self.assertEqual(adapted[0]["quantity"], 100)
        self.assertEqual(adapted[0]["quantity_unit"], "shares")
        self.assertEqual(adapted[0]["buy_order_number"], "buy-order")
        self.assertEqual(adapted[0]["sell_order_number"], "sell-order")
        self.assertNotIn("aggressor_side", adapted[0])
        with self.assertRaises(ValueError):
            order_flow_features(adapted, AS_OF)

    def test_nse_order_events_are_replay_input_not_snapshots(self):
        epoch = datetime(1980, 1, 1, tzinfo=timezone.utc)
        jiffies = str(int((AS_OF - epoch).total_seconds() * 65536))
        order = {
            "Order Number": "0000000000000001",
            "Transaction Time (Jiffies)": jiffies,
            "Buy / Sell Indicator": "B",
            "Activity Type": "1",
            "Symbol": "bbbbbbbNIFTY",
            "Instrument": "OPTIDX",
            "Expiry Date": "28JAN2026",
            "Strike Price": "00010150",
            "Option Type": "CE",
            "Volume Disclosed": "00000050",
            "Volume Original Order Qty": "00000100",
            "Limit Price": "0000010000",
            "MKT Flag": "N",
        }
        adapted = order_events_from_nse_fao([order], timezone.utc, "shares")
        self.assertEqual(adapted[0]["order_side"], "buy")
        self.assertEqual(adapted[0]["activity_type"], "1")
        self.assertEqual(adapted[0]["price"], 100.0)
        self.assertEqual(adapted[0]["strike"], 101.5)
        self.assertEqual(adapted[0]["disclosed_quantity"], 50)
        self.assertNotIn("bids", adapted[0])
        self.assertNotIn("asks", adapted[0])
        with self.assertRaises(ValueError):
            order_events_from_nse_fao([order], None, "shares")
        with self.assertRaises(ValueError):
            order_events_from_nse_fao([order], timezone.utc, "contracts")

    def test_timestamp_parser_accepts_epoch_seconds_and_gdelt_compact(self):
        self.assertEqual(
            parse_timestamp("1740727891"),
            datetime.fromtimestamp(1740727891, timezone.utc),
        )
        self.assertEqual(parse_timestamp("20260105100000"), AS_OF)


if __name__ == "__main__":
    unittest.main()
