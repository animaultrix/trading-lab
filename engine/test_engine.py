import csv
import io
import unittest
import zipfile
from datetime import date, timedelta

from .backtest import Costs, simulate
from .data import Candle, parse_archive, validate
from .strategies import DEFAULTS, signals


def bars(prices):
    return [Candle(date(2024, 1, 1) + timedelta(days=i), p, p, p, p, 1)
            for i, p in enumerate(prices)]


class EngineTests(unittest.TestCase):
    def test_next_open_and_no_fill_outside_window(self):
        data = bars([100, 200, 100, 300])
        metrics, curve, orders = simulate(
            data, [1, -1, 1, 1], 0, 3, 1000, Costs(fee=0, slippage_bps=0))
        self.assertEqual([(o[0], o[1], o[2]) for o in orders],
                         [(data[1].day, "buy", 200), (data[2].day, "sell", 100)])
        self.assertAlmostEqual(curve[-1][1], 505)
        self.assertAlmostEqual(metrics["drawdown"], .495)
        self.assertEqual(metrics["trades"], 1)

    def test_costs_and_high_water_mark(self):
        data = bars([100, 200, 150])
        metrics, curve, _ = simulate(
            data, [1, 1, 1], 0, 3, 1000, Costs(fee=.01, slippage_bps=0),
            baseline=True)
        self.assertLess(curve[0][1], 1000)
        self.assertAlmostEqual(metrics["drawdown"], 1 - curve[2][1] / curve[1][1])
        self.assertEqual(metrics["trades"], 0)
        self.assertTrue(metrics["open_position"])

    def test_indicators_preserve_prefix(self):
        data = bars([100 + (i % 41) - (i % 13) for i in range(500)])
        for name, params in DEFAULTS.items():
            from .strategies import advanced_factory
            if advanced_factory(name):
                continue  # Position-aware contracts have separate execution tests.
            with self.subTest(name=name):
                full = signals(name, data, params)
                self.assertEqual(full[:400], signals(name, data[:400], params))
                self.assertIsNotNone(full[399])

    def test_donchian_excludes_current_bar(self):
        self.assertEqual(signals("donchian", bars([100, 110, 120, 90]),
                                 {"entry": 2, "exit": 2}), [None, None, 1, -1])

    def test_validation_detects_gaps_and_invalid_prices(self):
        data = bars([100, 110, 120])
        validate(data, data[0].day, date(2024, 1, 4))
        with self.assertRaises(ValueError):
            validate(data[::2], data[0].day, date(2024, 1, 4))
        invalid = [Candle(data[0].day, 10, 9, 8, 10, 1)]
        with self.assertRaises(ValueError):
            validate(invalid, data[0].day, date(2024, 1, 2))

    def test_archive_normalizes_timestamps_and_excludes_cutoff(self):
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        for seconds, scale in [(1735603200, 1000), (1735689600, 1000000)]:
            writer.writerow([seconds * scale, 10, 12, 8, 11, 0,
                             (seconds + 86400) * scale - 1])
        archive_bytes = io.BytesIO()
        with zipfile.ZipFile(archive_bytes, "w") as archive:
            archive.writestr("data.csv", buffer.getvalue())
        raw = archive_bytes.getvalue()
        self.assertEqual([x.day for x in parse_archive(raw, date(2025, 1, 2))],
                         [date(2024, 12, 31), date(2025, 1, 1)])
        self.assertEqual(len(list(parse_archive(raw, date(2025, 1, 1)))), 1)
