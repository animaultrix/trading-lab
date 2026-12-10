"""Verify exact-range data with Binance's real public archives."""
from datetime import date

from .data import INTERVALS, load_history
from .workbench import CACHE

if __name__ == "__main__":
    for interval, expected in {"1d": 2, "4h": 12, "1h": 48, "15m": 192, "5m": 576}.items():
        args = ("BTCUSDT", date(2025, 1, 1), date(2025, 1, 3), CACHE)
        bars = load_history(*args, interval=interval)
        assert len(bars) == expected
        assert all(bar.taker_buy_volume is not None for bar in bars)
        assert bars == load_history(*args, offline=True, interval=interval)
        print(interval, len(bars), bars[1].day - bars[0].day == INTERVALS[interval], flush=True)
