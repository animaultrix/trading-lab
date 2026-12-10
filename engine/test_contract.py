import csv
import io
import unittest
import zipfile
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from hashlib import sha256
from datetime import date, datetime, timedelta, timezone

from .backtest import Costs
from .data import Candle, parse_archive, validate
from .examples.sma_incremental import create
from .library import parameter_specs, trusted_modules, validate_value
from .orders import Order, simulate_orders


class ContractTests(unittest.TestCase):
    def bars(self):
        day = date(2025, 1, 1)
        return [Candle(day+timedelta(days=i), 100, high, low, close, 10)
                for i, (high, low, close) in enumerate([(100,100,100), (120,75,101), (110,90,100), (110,90,100)])]

    def test_stop_wins_ambiguous_bar_and_applies_fees(self):
        bars = self.bars()
        factory = lambda _: lambda bar, state: Order("long", stop=80, target=110) if bar == bars[0] else None
        metrics, _, orders, trades, _, reasons = simulate_orders(
            bars, factory, {}, 0, len(bars), 1000, Costs(fee=.01, slippage_bps=0, reserve=0))
        self.assertEqual(reasons, ["entry", "stop"])
        self.assertEqual(orders[0][0], bars[1].day)
        self.assertEqual(trades[0]["exit_price"], 80)
        self.assertAlmostEqual(metrics["return"], .8*.99/1.01-1)

    def test_short_requires_opt_in_and_supports_partial_close(self):
        bars = self.bars()
        def factory(_):
            def callback(bar, state):
                if bar == bars[0]:
                    return Order("short", fraction=.5)
                if bar == bars[1]:
                    self.assertEqual(state.side, -1)
                    return Order("close", fraction=.5)
                if bar == bars[2]:
                    self.assertAlmostEqual(state.quantity, 2.5)
                    return Order("reverse", fraction=.5)
            return callback
        costs = Costs(fee=0, slippage_bps=0, reserve=0)
        with self.assertRaises(ValueError):
            simulate_orders(bars, factory, {}, 0, 4, 1000, costs)
        metrics, _, _, trades, _, reasons = simulate_orders(bars, factory, {}, 0, 4, 1000, costs, market="short_sim")
        self.assertEqual([x["quantity"] for x in trades], [2.5, 2.5])
        self.assertTrue(metrics["open_position"])
        self.assertEqual(reasons, ["entry", "close", "reverse", "entry"])

    def test_trailing_and_cancel_apply_prospectively(self):
        bars = self.bars()
        def factory(_):
            def callback(bar, state):
                if not state.side and bar == bars[0]:
                    return Order("long", trailing=.05)
                if bar == bars[1]:
                    return Order("cancel")
            return callback
        metrics, _, _, _, _, reasons = simulate_orders(bars, factory, {}, 0, 4, 1000, Costs())
        self.assertEqual(reasons, ["entry"])
        self.assertTrue(metrics["open_position"])

    def test_target_at_open_precedes_intrabar_stop(self):
        bars = self.bars()
        bars[2] = Candle(bars[2].day, 120, 130, 70, 100, 10)
        factory = lambda _: lambda bar, state: Order("long", stop=80, target=110) if bar == bars[1] else None
        _, _, orders, _, _, reasons = simulate_orders(bars, factory, {}, 0, 4, 1000, Costs(slippage_bps=0))
        # A target already crossed at entry is known before the intrabar low.
        self.assertEqual(reasons, ["entry", "target"])
        self.assertEqual(orders[-1][2], 110)
        def established(_):
            return lambda bar, state: Order("long", stop=70, target=125) if bar == bars[0] else (
                Order("protect", stop=85, target=110) if bar == bars[1] else None)
        _, _, orders, _, _, reasons = simulate_orders(bars, established, {}, 0, 4, 1000, Costs(slippage_bps=0))
        self.assertEqual(reasons, ["entry", "target"])
        self.assertEqual(orders[-1][2], 110)

    def test_authorized_advanced_module_preserves_version_and_hash(self):
        import json
        original = Path(__file__).parent / "examples" / "delta_protected.py"
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "delta_protected@1.0.0.py"
            source.write_bytes(original.read_bytes())
            source.with_suffix(".json").write_text(json.dumps({"sha256": sha256(source.read_bytes()).hexdigest()}))
            with patch("engine.library.TRUSTED", root), patch.dict("os.environ", {"TRADING_LAB_TRUSTED_PYTHON": "1"}):
                key, meta, module = next(trusted_modules())
                self.assertEqual(key, "delta_protected@1.0.0")
                self.assertTrue(meta["defaults"]["use_target"])
                self.assertTrue(callable(module.create_advanced))
                source.write_text("# changed")
                with self.assertRaises(ValueError):
                    list(trusted_modules())

    def test_arbitrary_schema_and_strict_types(self):
        specs = parameter_specs({}, {
            "my_window": {"type":"integer", "default":20, "min":5, "step":5},
            "ratio": {"type":"decimal", "default":.2, "min":.1, "step":.1},
            "enabled": {"type":"boolean", "default":True, "optimization":[True,False]},
            "method": {"type":"choice", "default":"signal", "options":["signal","target"]},
        })
        for key, value in [("my_window",21), ("enabled",1), ("method","bad"), ("ratio",.15)]:
            with self.assertRaises(ValueError):
                validate_value(key, value, specs[key])
        validate_value("ratio", .3, specs["ratio"])

    def test_incremental_independent_runs_and_causal_prefix(self):
        bars = self.bars()
        one = create({"window":2})
        two = create({"window":2})
        self.assertEqual([one(bar) for bar in bars][:3], [two(bar) for bar in bars[:3]])

    def test_five_minute_archive_taker_volume_and_cutoff(self):
        output = io.StringIO()
        start = datetime(2025,1,1,tzinfo=timezone.utc)
        for i in range(3):
            stamp = (int(start.timestamp()) + 300*i)*1_000_000
            csv.writer(output).writerow([stamp, 10, 11, 9, 10, 50, stamp+300_000_000-1, 0, 0, 35])
        raw = io.BytesIO()
        with zipfile.ZipFile(raw, "w") as archive:
            archive.writestr("bars.csv", output.getvalue())
        cutoff = start+timedelta(minutes=10)
        bars = list(parse_archive(raw.getvalue(), cutoff, "5m"))
        validate(bars, start, cutoff, "5m")
        self.assertEqual([bar.volume_delta for bar in bars], [20,20])
