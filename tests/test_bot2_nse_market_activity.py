import hashlib
import io
import tempfile
import unittest
import zipfile
from datetime import date
from pathlib import Path
from unittest.mock import patch

from bot2.tradebot.contract_master import ContractLotSizeMaster
from bot2.tradebot.nse_market_activity import (
    build_contract_lot_size_master,
    download_nse_market_activity,
    market_activity_url,
    parse_nse_market_activity_options,
)


HEADER = "INSTRUMENT,SYMBOL,EXP_DATE,STR_PRICE,OPT_TYPE,OPEN_PRICE,HI_PRICE,LO_PRICE,CLOSE_PRICE,OPEN_INT*,TRD_QTY,NO_OF_CONT,NO_OF_TRADE,NOTION_VAL,PR_VAL\n"
ROWS = (
    "OPTIDX,NIFTY,30/04/2015,00007000.00,CE,1,1,1,1,0,83075,3323,1,1,1\n"
    "OPTIDX,NIFTY,30/04/2015,00007000.00,PE,1,1,1,1,0,32550,1302,1,1,1\n"
    "OPTSTK,RELIANCE,30/04/2015,00000840.00,CE,1,1,1,1,0,4340,434,1,1,1\n"
    "OPTIDX,NIFTY,30/04/2015,00007100.00,CE,1,1,1,1,0,0,0,0,0,0\n"
    "* - OPEN_INT as available in the trading system at the end of trading hours.\n"
)


def make_zip(directory, rows=ROWS):
    path = Path(directory) / "fo01042015.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("op01042015.csv", HEADER + rows)
    return path


def contract(symbol="NIFTY", instrument="OPTIDX", strike=7000, option_type="CE"):
    return {
        "symbol": symbol,
        "instrument": instrument,
        "expiry": "2015-04-30",
        "strike": strike,
        "option_type": option_type,
    }


class NseMarketActivityTests(unittest.TestCase):
    def test_exact_lot_sizes_and_daily_master(self):
        with tempfile.TemporaryDirectory() as directory:
            path = make_zip(directory)
            rows = parse_nse_market_activity_options(path, date(2015, 4, 1))
            self.assertEqual(len(rows), 3)
            master = ContractLotSizeMaster(rows)
            self.assertEqual(master.details(contract(), date(2015, 4, 1))["lot_size"], 25)
            self.assertEqual(
                master.details(contract(symbol="RELIANCE", instrument="OPTSTK", strike=840), date(2015, 4, 1))["lot_size"],
                10,
            )
            with self.assertRaises(ValueError):
                master.details(contract(), date(2015, 4, 2))

    def test_build_master_and_source_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            path = make_zip(directory)
            master = build_contract_lot_size_master(path, "2015-04-01")
            details = master.details(contract(), date(2015, 4, 1))
            self.assertEqual(details["lot_size"], 25)
            self.assertEqual(details["lot_size_source"], market_activity_url(date(2015, 4, 1)))

    def test_hash_and_non_integer_lot_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = make_zip(directory)
            with self.assertRaises(ValueError):
                parse_nse_market_activity_options(path, date(2015, 4, 1), expected_sha256="0" * 64)
            bad = make_zip(directory, ROWS.replace("83075,3323", "83074,3323"))
            with self.assertRaises(ValueError):
                parse_nse_market_activity_options(bad, date(2015, 4, 1))

    def test_downloader_verifies_bytes_and_user_agent(self):
        with tempfile.TemporaryDirectory() as directory:
            source = make_zip(directory)
            payload = source.read_bytes()
            digest = hashlib.sha256(payload).hexdigest()
            target = Path(directory) / "downloaded.zip"
            with patch(
                "bot2.tradebot.nse_market_activity.urllib.request.urlopen",
                return_value=io.BytesIO(payload),
            ) as urlopen:
                result = download_nse_market_activity(
                    date(2015, 4, 1), target, expected_sha256=digest
                )
            self.assertEqual(result, target)
            self.assertEqual(target.read_bytes(), payload)
            request = urlopen.call_args.args[0]
            self.assertEqual(request.get_header("User-agent"), "Mozilla/5.0")
            self.assertEqual(request.full_url, market_activity_url(date(2015, 4, 1)))


if __name__ == "__main__":
    unittest.main()
