import unittest
from datetime import datetime, timezone
from pathlib import Path

from bot2.tradebot.gdelt_v2 import (
    GDELT_V2_EVENT_FIELDS,
    gdelt_v2_event_from_row,
    load_gdelt_v2_events,
)
from bot2.tradebot.microstructure import news_features


AS_OF = datetime(2026, 12, 23, 19, 15, tzinfo=timezone.utc)
SAMPLE = (
    Path(__file__).resolve().parents[1]
    / "bot2/harness/data/gdeltv2/20261223191500.export.CSV.zip"
)
SAMPLE_MD5 = "90c7937c5ce8321f1fb0006ea16992d0"


def make_row():
    row = [""] * 61
    row[0] = "123"
    row[1] = "20261223"
    row[34] = "-25.5"
    row[59] = "20261223191500"
    row[60] = "https://example.com/news"
    return row


class GdeltV2Tests(unittest.TestCase):
    def test_row_has_all_columns_and_scaled_tone(self):
        event = gdelt_v2_event_from_row(make_row())
        self.assertEqual(event["timestamp"], AS_OF)
        self.assertEqual(event["timestamp_basis"], "gdelt_v2_dateadded_utc")
        self.assertEqual(event["sentiment"], -0.255)
        self.assertEqual(event["sentiment_source"], "gdelt_v2_avg_tone_scaled")
        self.assertEqual(event["url"], "https://example.com/news")
        for name in GDELT_V2_EVENT_FIELDS:
            self.assertIn(name, event)

    def test_wrong_field_count_is_rejected(self):
        with self.assertRaises(ValueError):
            gdelt_v2_event_from_row([""] * 58)

    def test_empty_text_does_not_become_neutral_lexicon_sentiment(self):
        event = gdelt_v2_event_from_row(make_row())
        event.pop("sentiment")
        features = news_features([event], AS_OF, allow_lexicon_proxy=True)
        self.assertIsNone(features["average_sentiment"])
        self.assertEqual(features["missing_sentiment_count"], 1)

    def test_real_gdelt_v2_sample_and_md5(self):
        events = load_gdelt_v2_events(SAMPLE, expected_md5=SAMPLE_MD5)
        self.assertEqual(len(events), 1136)
        first = events[0]
        self.assertEqual(first["global_event_id"], "1339444141")
        self.assertEqual(first["timestamp"], AS_OF)
        self.assertEqual(first["avg_tone"], -0.98280098280098)
        self.assertEqual(first["actor2_geo_country_code"], "BH")
        self.assertEqual(first["action_geo_country_code"], "BH")
        self.assertEqual(first["dateadded"], "20261223191500")
        with self.assertRaises(ValueError):
            load_gdelt_v2_events(SAMPLE, expected_md5="00000000000000000000000000000000")


if __name__ == "__main__":
    unittest.main()
