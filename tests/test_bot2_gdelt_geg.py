import gzip
import hashlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from bot2.tradebot.gdelt_geg import (
    GDELT_GEG_MASTER_FILE_LIST_URL,
    download_gdelt_geg_file,
    download_gdelt_geg_master_file_list,
    gdelt_geg_article_from_mapping,
    load_gdelt_geg_articles,
)
from bot2.tradebot.microstructure import news_features


AS_OF = datetime(2016, 7, 17, 14, 45, tzinfo=timezone.utc)


def article(include_score=True):
    value = {
        "date": "2016-07-17T14:45:00Z",
        "url": "https://example.com/nifty-news",
        "lang": "en",
        "polarity": -0.2,
        "magnitude": 4.5,
        "entities": [
            {
                "name": "NIFTY 50",
                "type": "ORGANIZATION",
                "mid": None,
                "wikipediaUrl": None,
                "numMentions": 2,
                "avgSalience": 0.25,
            }
        ],
    }
    if include_score:
        value["score"] = 0.75
    return value


def payload(*items):
    return "".join(json.dumps(item) + "\n" for item in items).encode()


class GdeltGegTests(unittest.TestCase):
    def test_mapping_preserves_article_fields_and_canonical_sentiment(self):
        event = gdelt_geg_article_from_mapping(article())
        self.assertEqual(event["timestamp"], AS_OF)
        self.assertEqual(event["timestamp_basis"], "gdelt_geg_date_seen_utc")
        self.assertEqual(event["source"], "gdelt_geg_gcnlapi")
        self.assertEqual(event["sentiment"], 0.75)
        self.assertEqual(event["sentiment_source"], "gdelt_geg_gcnlapi_score")
        self.assertEqual(event["entities"][0]["numMentions"], 2)
        self.assertEqual(event["magnitude"], 4.5)

    def test_missing_score_does_not_become_neutral_sentiment(self):
        event = gdelt_geg_article_from_mapping(article(include_score=False))
        self.assertNotIn("sentiment", event)
        self.assertEqual(event["sentiment_source"], "unavailable")
        features = news_features([event], AS_OF, allow_lexicon_proxy=True)
        self.assertIsNone(features["average_sentiment"])
        self.assertEqual(features["missing_sentiment_count"], 1)

    def test_invalid_article_fields_fail_closed(self):
        invalid = article()
        invalid["score"] = 1.2
        with self.assertRaises(ValueError):
            gdelt_geg_article_from_mapping(invalid)
        invalid = article()
        invalid.pop("url")
        with self.assertRaises(ValueError):
            gdelt_geg_article_from_mapping(invalid)
        invalid = article()
        invalid["entities"] = {"name": "not-a-list"}
        with self.assertRaises(ValueError):
            gdelt_geg_article_from_mapping(invalid)
        invalid = article()
        invalid["entities"][0]["avgSalience"] = 2
        with self.assertRaises(ValueError):
            gdelt_geg_article_from_mapping(invalid)

    def test_gzip_and_plain_jsonl_loaders_verify_md5(self):
        raw = payload(article(), article(include_score=False))
        compressed = gzip.compress(raw)
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "articles.json.gz"
            source.write_bytes(compressed)
            digest = hashlib.md5(compressed).hexdigest()
            events = load_gdelt_geg_articles(source, digest)
            self.assertEqual(len(events), 2)
            self.assertEqual(events[0]["sentiment"], 0.75)
            with self.assertRaises(ValueError):
                load_gdelt_geg_articles(source, "0" * 32)
            plain = Path(directory) / "articles.jsonl"
            plain.write_bytes(raw)
            self.assertEqual(len(load_gdelt_geg_articles(plain)), 2)
            invalid = Path(directory) / "invalid.jsonl"
            invalid.write_text("not json\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_gdelt_geg_articles(invalid)

    def test_pinned_downloads_verify_bytes_url_and_user_agent(self):
        raw = gzip.compress(payload(article()))
        digest = hashlib.md5(raw).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "article.json.gz"
            with patch(
                "bot2.tradebot.gdelt_geg.urllib.request.urlopen",
                return_value=io.BytesIO(raw),
            ) as urlopen:
                result = download_gdelt_geg_file(
                    "20160717144500", target, expected_md5=digest
                )
            self.assertEqual(result, target)
            self.assertEqual(target.read_bytes(), raw)
            request = urlopen.call_args.args[0]
            self.assertEqual(request.get_header("User-agent"), "Mozilla/5.0")
            self.assertIn("20160717144500.geg-gcnlapi.json.gz", request.full_url)
            with self.assertRaises(ValueError):
                download_gdelt_geg_file(
                    "20160717144500", target, expected_md5="0" * 32
                )
            with self.assertRaises(ValueError):
                download_gdelt_geg_file("bad", target, expected_md5=digest)

            master = Path(directory) / "master.txt"
            master_payload = b"https://example.com/article.json.gz\n"
            with patch(
                "bot2.tradebot.gdelt_geg.urllib.request.urlopen",
                return_value=io.BytesIO(master_payload),
            ) as urlopen:
                download_gdelt_geg_master_file_list(
                    master, expected_md5=hashlib.md5(master_payload).hexdigest()
                )
            self.assertEqual(urlopen.call_args.args[0].full_url, GDELT_GEG_MASTER_FILE_LIST_URL)


if __name__ == "__main__":
    unittest.main()
