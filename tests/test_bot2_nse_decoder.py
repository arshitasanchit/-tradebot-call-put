import gzip
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from bot2.tradebot.microstructure import order_flow_features
from bot2.tradebot.nse_decoder import (
    NSE_SPEC_V1_15,
    NSE_SPEC_V1_19,
    decode_nse_fao_file,
    decode_nse_fao_record,
)


AS_OF = datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc)
EPOCH = datetime(1980, 1, 1, tzinfo=timezone.utc)
JIFFIES = str(int((AS_OF - EPOCH).total_seconds() * 65536)).rjust(14, "0")


def make_record(length, values):
    data = bytearray(b" " * length)
    for offset, field_length, value in values:
        encoded = str(value).encode("ascii")
        if len(encoded) > field_length:
            raise ValueError((offset, field_length, value))
        data[offset:offset + field_length] = encoded.ljust(field_length, b" ")
    return bytes(data)


def full_order(length=112):
    values = [
        (0, 2, "RM"),
        (2, 4, "FAOb"),
        (6, 16, "0000000000000001"),
        (22, 14, JIFFIES),
        (36, 1, "B"),
        (37, 1, "1"),
        (38, 10, "NIFTY".rjust(10, "b")),
        (48, 6, "OPTIDX"),
        (54, 9, "28JAN2026"),
        (63, 8, "00010150"),
        (71, 2, "CE"),
        (73, 8, "00000050"),
        (81, 8, "00000100"),
        (89, 8, "00010000"),
        (97, 8, "00000000"),
        (105, 1, "N"),
        (106, 1, "N"),
        (107, 1, "N"),
        (108, 1, "*"),
        (109, 1, "1"),
        (110, 1, "1"),
    ]
    if length == 112:
        values.append((111, 1, "Y"))
    return make_record(length, values)


def trim_order():
    values = [
        (0, 2, "RM"),
        (2, 4, "FAOb"),
        (6, 16, "0000000000000002"),
        (22, 14, JIFFIES),
        (36, 1, "S"),
        (37, 1, "3"),
        (38, 10, "NIFTY".rjust(10, "b")),
        (48, 6, "OPTIDX"),
        (54, 9, "28JAN2026"),
        (63, 8, "00010150"),
        (71, 2, "CE"),
        (73, 8, "00000002"),
        (81, 8, "00010000"),
        (89, 1, "*"),
        (90, 1, "Y"),
    ]
    return make_record(91, values)


def full_trade(length=124):
    trade_id_length = 17 if length == 124 else 16
    values = [
        (0, 2, "RM"),
        (2, 4, "FAOb"),
        (6, trade_id_length, "1".rjust(trade_id_length, "0")),
    ]
    offset = 6 + trade_id_length
    fields = [
        (14, JIFFIES),
        (10, "NIFTY".rjust(10, "b")),
        (6, "OPTIDX"),
        (9, "28JAN2026"),
        (8, "00010150"),
        (2, "CE"),
        (8, "00012345"),
        (8, "00000100"),
        (16, "0000000000000010"),
        (1, "1"),
        (1, "1"),
        (16, "0000000000000020"),
        (1, "1"),
        (1, "1"),
    ]
    for field_length, value in fields:
        values.append((offset, field_length, value))
        offset += field_length
    return make_record(length, values)


def trim_trade():
    values = [
        (0, 2, "RM"),
        (2, 4, "FAOb"),
    ]
    offset = 6
    fields = [
        (14, JIFFIES),
        (10, "NIFTY".rjust(10, "b")),
        (6, "OPTIDX"),
        (9, "28JAN2026"),
        (8, "00010150"),
        (2, "CE"),
        (8, "00012345"),
        (8, "00000002"),
        (16, "0000000000000010"),
        (16, "0000000000000020"),
    ]
    for field_length, value in fields:
        values.append((offset, field_length, value))
        offset += field_length
    return make_record(103, values)


class NseDecoderTests(unittest.TestCase):
    def test_full_order_decodes_official_columns(self):
        event = decode_nse_fao_record(
            full_order(), "orders", timezone.utc, spec_version=NSE_SPEC_V1_15
        )
        self.assertEqual(event["timestamp"], AS_OF)
        self.assertEqual(event["order_id"], "0000000000000001")
        self.assertEqual(event["order_side"], "buy")
        self.assertEqual(event["activity_type"], "1")
        self.assertEqual(event["symbol"], "NIFTY")
        self.assertEqual(event["strike"], 101.5)
        self.assertEqual(event["quantity"], 100)
        self.assertEqual(event["disclosed_quantity"], 50)
        self.assertEqual(event["price"], 100.0)
        self.assertEqual(event["quantity_unit"], "shares")
        self.assertEqual(event["limit_price_indicator"], "Y")

    def test_old_full_and_trim_order_layouts(self):
        old = decode_nse_fao_record(
            full_order(111), "orders", timezone.utc, spec_version=NSE_SPEC_V1_15
        )
        self.assertEqual(old["record_length"], 111)
        self.assertNotIn("limit_price_indicator", old)
        trim = decode_nse_fao_record(
            trim_order(), "orders", timezone.utc, spec_version=NSE_SPEC_V1_19
        )
        self.assertEqual(trim["quantity_unit"], "lots")
        self.assertEqual(trim["quantity"], 2)
        self.assertEqual(trim["order_side"], "sell")
        self.assertEqual(trim["activity_type"], "3")
        self.assertEqual(trim["spread_price_indicator"], "Y")

    def test_full_trade_versions_do_not_invent_aggressor_side(self):
        for length in (123, 124):
            for spec_version, expected_unit in (
                (NSE_SPEC_V1_15, "shares"),
                (NSE_SPEC_V1_19, "lots"),
            ):
                trade = decode_nse_fao_record(
                    full_trade(length),
                    "trades",
                    timezone.utc,
                    spec_version=spec_version,
                )
                self.assertEqual(trade["timestamp"], AS_OF)
                self.assertEqual(trade["price"], 123.45)
                self.assertEqual(trade["strike"], 101.5)
                self.assertEqual(trade["quantity"], 100)
                self.assertEqual(trade["quantity_unit"], expected_unit)
                self.assertEqual(trade["spec_version"], spec_version)
                self.assertEqual(trade["buy_order_number"], "0000000000000010")
                self.assertEqual(trade["sell_order_number"], "0000000000000020")
                self.assertNotIn("aggressor_side", trade)
                with self.assertRaises(ValueError):
                    order_flow_features([trade], AS_OF)

    def test_trim_trade_uses_lots(self):
        trade = decode_nse_fao_record(
            trim_trade(), "trades", timezone.utc, spec_version=NSE_SPEC_V1_19
        )
        self.assertEqual(trade["quantity_unit"], "lots")
        self.assertEqual(trade["quantity"], 2)
        self.assertEqual(trade["price"], 123.45)
        self.assertNotIn("trade_id", trade)

    def test_current_full_layout_uses_lots_and_pre_open(self):
        event = decode_nse_fao_record(
            full_order(), "orders", timezone.utc, spec_version=NSE_SPEC_V1_19
        )
        self.assertEqual(event["quantity_unit"], "lots")
        self.assertEqual(event["layout_variant"], "full")
        pre_open = b"PO" + full_order()[2:]
        event = decode_nse_fao_record(
            pre_open, "orders", timezone.utc, spec_version=NSE_SPEC_V1_19
        )
        self.assertEqual(event["record_indicator"], "PO")
        with self.assertRaises(ValueError):
            decode_nse_fao_record(
                pre_open, "orders", timezone.utc, spec_version=NSE_SPEC_V1_15
            )
        with self.assertRaises(ValueError):
            decode_nse_fao_record(
                trim_order(), "orders", timezone.utc, spec_version=NSE_SPEC_V1_15
            )

    def test_gzip_file_and_invalid_input(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "FAO_Orders_TEST.DAT.gz"
            with gzip.open(path, "wb") as handle:
                handle.write(full_order() + b"\n")
            events = list(
                decode_nse_fao_file(
                    path, "orders", timezone.utc, spec_version=NSE_SPEC_V1_15
                )
            )
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]["order_id"], "0000000000000001")
        with self.assertRaises(ValueError):
            decode_nse_fao_record(
                b"bad", "orders", timezone.utc, spec_version=NSE_SPEC_V1_15
            )
        with self.assertRaises(ValueError):
            decode_nse_fao_record(
                full_order(), "orders", None, spec_version=NSE_SPEC_V1_15
            )
        with self.assertRaises(TypeError):
            decode_nse_fao_record(full_order(), "orders", timezone.utc)


if __name__ == "__main__":
    unittest.main()
