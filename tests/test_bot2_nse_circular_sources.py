import json
import re
import unittest
from pathlib import Path


CATALOG = (
    Path(__file__).resolve().parents[1]
    / "bot2/harness/data/nse_fao/lot_size_circular_sources.json"
)


class NseCircularSourceTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(CATALOG.read_text(encoding="utf-8"))
        self.sources = {source["id"]: source for source in self.data["sources"]}

    def test_catalog_contains_five_pinned_official_records(self):
        self.assertEqual(
            set(self.sources),
            {"FAOP56233", "FAOP61415", "FAOP64625", "FAOP67372", "FAOP70616"},
        )
        self.assertFalse(self.data["raw_files_committed"])
        for source in self.sources.values():
            self.assertGreater(source["size_bytes"], 0)
            self.assertRegex(source["sha256"], re.compile(r"^[0-9a-f]{64}$"))
            self.assertTrue(source["url"].startswith("https://nsearchives.nseindia.com/"))
            self.assertTrue(source["transition_note"])
            symbols = set()
            for row in source["lot_sizes"]:
                self.assertNotIn(row["symbol"], symbols)
                symbols.add(row["symbol"])
                self.assertIsInstance(row["present_lot_size"], int)
                self.assertIsInstance(row["revised_lot_size"], int)
                self.assertGreater(row["present_lot_size"], 0)
                self.assertGreater(row["revised_lot_size"], 0)

    def test_verified_index_revisions_are_preserved(self):
        def lots(circular_id):
            return {
                row["symbol"]: (row["present_lot_size"], row["revised_lot_size"])
                for row in self.sources[circular_id]["lot_sizes"]
            }

        self.assertEqual(lots("FAOP56233")["BANKNIFTY"], (25, 15))
        self.assertEqual(lots("FAOP61415")["NIFTY"], (50, 25))
        self.assertEqual(lots("FAOP64625")["NIFTY"], (25, 75))
        self.assertEqual(lots("FAOP64625")["BANKNIFTY"], (15, 30))
        self.assertEqual(lots("FAOP67372")["BANKNIFTY"], (30, 35))
        self.assertEqual(lots("FAOP70616")["NIFTY"], (75, 65))
        self.assertEqual(lots("FAOP70616")["BANKNIFTY"], (35, 30))

    def test_catalog_does_not_claim_complete_contract_history(self):
        self.assertIn("not a complete contract-level", self.data["coverage_note"])
        self.assertIn("Do not apply", self.data["usage"])
        for source in self.sources.values():
            self.assertTrue(source["effective_scope"])


if __name__ == "__main__":
    unittest.main()
