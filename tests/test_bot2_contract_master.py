import unittest
from datetime import date, datetime, timezone

from bot2.tradebot.contract_master import ContractLotSizeMaster
from bot2.tradebot.microstructure import order_flow_features
from bot2.tradebot.microstructure_adapters import (
    order_events_from_nse_fao,
    order_flow_from_nse_fao_trades,
)


AS_OF = datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc)
EPOCH = datetime(1980, 1, 1, tzinfo=timezone.utc)
JIFFIES = str(int((AS_OF - EPOCH).total_seconds() * 65536))


def contract():
    return {
        "symbol": "bbbbbbTEST",
        "instrument": "OPTSTK",
        "expiry": "28JAN2026",
        "strike": 101.5,
        "option_type": "CE",
    }


def master_rows():
    base = {
        "symbol": "TEST",
        "instrument": "OPTSTK",
        "expiry": "28JAN2026",
        "strike": 101.5,
        "option_type": "CE",
    }
    return [
        {
            **base,
            "lot_size": 10,
            "effective_from": "2026-01-01",
            "effective_to": "2026-01-31",
            "source": "synthetic-test-jan",
        },
        {
            **base,
            "lot_size": 20,
            "effective_from": "2026-02-01",
            "source": "synthetic-test-feb",
        },
    ]


def trade():
    return {
        "Trade Time (Jiffies)": JIFFIES,
        "Trade Price": "0000012345",
        "Strike Price": "00010150",
        "Trade Quantity": "00000002",
        "Symbol": "bbbbbbTEST",
        "Instrument": "OPTSTK",
        "Expiry Date": "28JAN2026",
        "Option Type": "CE",
        "Trade Number": "123",
    }


def order():
    return {
        "Order Number": "0000000000000001",
        "Transaction Time (Jiffies)": JIFFIES,
        "Buy / Sell Indicator": "B",
        "Activity Type": "1",
        "Symbol": "bbbbbbTEST",
        "Instrument": "OPTSTK",
        "Expiry Date": "28JAN2026",
        "Option Type": "CE",
        "Strike Price": "00010150",
        "Volume Original Order Qty": "00000002",
        "Volume Disclosed": "00000001",
        "Limit Price": "0000010000",
    }


class ContractLotSizeMasterTests(unittest.TestCase):
    def setUp(self):
        self.master = ContractLotSizeMaster(master_rows())

    def test_dated_lookup_and_quantity_conversion(self):
        january = self.master.details(contract(), date(2026, 1, 15))
        february = self.master.details(contract(), date(2026, 2, 15))
        self.assertEqual(january["lot_size"], 10)
        self.assertEqual(february["lot_size"], 20)
        self.assertEqual(
            self.master.details(trade(), date(2026, 1, 15))["lot_size"], 10
        )
        converted = self.master.convert_quantity(
            contract(), 2, date(2026, 1, 15), "lots"
        )
        self.assertEqual(converted["quantity"], 20)
        self.assertEqual(converted["quantity_unit"], "shares")
        self.assertEqual(converted["lot_size"], 10)
        shares = self.master.convert_quantity(contract(), 2, quantity_unit="shares")
        self.assertEqual(shares["quantity"], 2)
        self.assertEqual(shares["quantity_unit"], "shares")
        self.assertIsNone(shares["lot_size"])

    def test_trade_adapter_converts_paise_strike_and_lots(self):
        adapted = order_flow_from_nse_fao_trades(
            [trade()],
            timezone.utc,
            "lots",
            contract_master=self.master,
            trade_date=date(2026, 1, 15),
        )[0]
        self.assertEqual(adapted["quantity"], 20)
        self.assertEqual(adapted["quantity_unit"], "shares")
        self.assertEqual(adapted["strike"], 101.5)
        self.assertEqual(adapted["lot_size"], 10)
        self.assertEqual(adapted["lot_size_source"], "synthetic-test-jan")
        self.assertEqual(adapted["lot_size_trade_date"], "2026-01-15")
        self.assertNotIn("aggressor_side", adapted)

    def test_order_adapter_converts_disclosed_quantity(self):
        adapted = order_events_from_nse_fao(
            [order()],
            timezone.utc,
            "lots",
            contract_master=self.master,
            trade_date=date(2026, 1, 15),
        )[0]
        self.assertEqual(adapted["quantity"], 20)
        self.assertEqual(adapted["disclosed_quantity"], 10)
        self.assertEqual(adapted["quantity_unit"], "shares")
        self.assertNotIn("bids", adapted)
        self.assertNotIn("asks", adapted)

    def test_record_trade_date_and_fail_closed_lookup(self):
        row = trade()
        row["trade_date"] = "2026-01-15"
        adapted = order_flow_from_nse_fao_trades(
            [row], timezone.utc, "lots", contract_master=self.master
        )[0]
        self.assertEqual(adapted["quantity"], 20)
        with self.assertRaises(ValueError):
            order_flow_from_nse_fao_trades([trade()], timezone.utc, "lots")
        with self.assertRaises(ValueError):
            self.master.details(contract())
        with self.assertRaises(ValueError):
            self.master.details(contract(), date(2025, 12, 31))
        with self.assertRaises(ValueError):
            self.master.details(contract(), AS_OF)
        overlapping = master_rows()
        overlapping.append(
            {
                **overlapping[0],
                "effective_to": None,
                "lot_size": 30,
            }
        )
        with self.assertRaises(ValueError):
            ContractLotSizeMaster(overlapping).details(contract(), date(2026, 1, 15))

    def test_order_flow_rejects_unconverted_lots(self):
        row = {
            "timestamp": AS_OF,
            "quantity": 2,
            "quantity_unit": "lots",
            "aggressor_side": "buy",
        }
        with self.assertRaises(ValueError):
            order_flow_features([row], AS_OF)
        row["lot_size"] = 10
        features = order_flow_features([row], AS_OF)
        self.assertEqual(features["buy_volume"], 20)
        self.assertEqual(features["cumulative_delta_volume"], 20)

    def test_invalid_master_rows_are_rejected(self):
        for changes in (
            {"lot_size": 0},
            {"lot_size": 1.5},
            {"effective_from": None},
            {"effective_to": "2025-01-01"},
            {"strike": -1},
        ):
            row = master_rows()[0]
            row.update(changes)
            with self.subTest(changes=changes):
                with self.assertRaises(ValueError):
                    ContractLotSizeMaster([row])


if __name__ == "__main__":
    unittest.main()
