import csv
import hashlib
import io
import json
import re
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from math import isfinite
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

DAY = timedelta(days=1)
INTERVALS = {key: timedelta(minutes=minutes) for key, minutes in
             {"1d": 1440, "4h": 240, "1h": 60, "15m": 15, "5m": 5}.items()}
BASE = "https://data.binance.vision/data/spot"


@dataclass(frozen=True)
class Candle:
    day: date | datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    taker_buy_volume: float | None = None

    @property
    def volume_delta(self):
        return None if self.taker_buy_volume is None else 2*self.taker_buy_volume-self.volume


def boundary(day, interval):
    return day if interval == "1d" else datetime.combine(day, datetime.min.time(), timezone.utc)


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        handle.write(content)
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def fetch(url):
    for attempt in range(3):
        try:
            with urlopen(url, timeout=25) as response:
                return response.read()
        except HTTPError as exc:
            if exc.code == 404:
                return None
            if exc.code < 500 or attempt == 2:
                raise
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(2 ** attempt)


def parse_archive(raw, cutoff, interval="1d"):
    seconds = int(INTERVALS[interval].total_seconds())
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        names = archive.namelist()
        if len(names) != 1 or not names[0].endswith(".csv"):
            raise ValueError("Unexpected archive contents")
        for row in csv.reader(io.StringIO(archive.read(names[0]).decode("utf-8-sig"))):
            start, end = int(row[0]), int(row[6])
            scale = 1_000_000 if start >= 10**14 else 1000
            if start % (seconds * scale) or end != start + seconds * scale - 1:
                raise ValueError("Invalid candle timestamps")
            timestamp = datetime.fromtimestamp(start // scale, timezone.utc)
            day = timestamp.date() if interval == "1d" else timestamp
            if day < cutoff:
                yield Candle(day, *map(float, row[1:6]), float(row[9]) if len(row) > 9 else None)


def validate(candles, start, end, interval="1d"):
    step = INTERVALS[interval]
    if not candles or candles[0].day != start or candles[-1].day + step != end:
        raise ValueError(f"Incomplete history for {start} through {end} (exclusive)")
    for i, bar in enumerate(candles):
        if bar.day != start + i * step:
            raise ValueError(f"Missing, duplicate or unordered candle near {bar.day}")
        values = (bar.open, bar.high, bar.low, bar.close, bar.volume)
        if (not all(map(isfinite, values)) or bar.low <= 0 or bar.volume < 0
                or not bar.low <= min(bar.open, bar.close)
                or not max(bar.open, bar.close) <= bar.high):
            raise ValueError(f"Invalid OHLCV on {bar.day}")
        if bar.taker_buy_volume is not None and not 0 <= bar.taker_buy_volume <= bar.volume:
            raise ValueError(f"Invalid taker buy volume on {bar.day}")


def load_history(symbol, start, end, cache, offline=False, interval="1d"):
    from .provenance import ACTIVE
    trace = ACTIVE.get()
    if not re.fullmatch(r"[A-Z0-9]{5,20}", symbol) or start >= end:
        raise ValueError("Invalid symbol or historical range")
    if end > datetime.now(timezone.utc).date():
        raise ValueError("The exclusive end date includes an open or future candle")
    step = INTERVALS[interval]
    left, right = boundary(start, interval), boundary(end, interval)
    if (right-left)/step > 300_000:
        raise ValueError("El intervalo supera 300.000 velas")
    root = cache / symbol if interval == "1d" else cache / symbol / interval

    def read_archive(frequency, stamp):
        name = f"{symbol}-{interval}-{stamp}.zip"
        path = root / frequency / name
        url = f"{BASE}/{frequency}/klines/{symbol}/{interval}/{name}"
        if path.exists():
            raw = path.read_bytes()
        elif offline:
            return [], None
        else:
            raw = fetch(url)
            if raw is None:
                return [], None
            checksum = fetch(url + ".CHECKSUM")
            if not checksum or checksum.decode().split()[0] != hashlib.sha256(raw).hexdigest():
                raise ValueError(f"Checksum verification failed: {url}")
            list(parse_archive(raw, right, interval))
            atomic_write(path, raw)
        return list(parse_archive(raw, right, interval)), {
            "url": url, "sha256": hashlib.sha256(raw).hexdigest()
        }

    months = []
    month = start.replace(day=1)
    while month < end:
        following = (month.replace(day=28) + timedelta(days=4)).replace(day=1)
        stamp = month.strftime("%Y-%m")
        if (start <= month and following <= end) or (root / "monthly" / f"{symbol}-{interval}-{stamp}.zip").exists():
            months.append(stamp)
        month = following
    records, sources = {}, []

    def merge(parts):
        for rows, source in parts:
            if source:
                sources.append(source)
            for bar in rows:
                if left <= bar.day < right:
                    if bar.day in records:
                        raise ValueError(f"Duplicate candle on {bar.day}")
                    records[bar.day] = bar

    with ThreadPoolExecutor(max_workers=8) as pool:
        merge(pool.map(lambda stamp: read_archive("monthly", stamp), months))
        missing = []
        for i in range((end-start).days):
            day = start + i*DAY
            begin = boundary(day, interval)
            if any(begin + j*step not in records for j in range(DAY//step)):
                missing.append(day)
                for j in range(DAY//step):
                    records.pop(begin + j*step, None)
        merge(pool.map(lambda day: read_archive("daily", day.isoformat()), missing))
    candles = [records[day] for day in sorted(records)]
    validate(candles, left, right, interval)
    if trace:
        for source in sources:
            frequency, _, _, _, filename = source["url"].rsplit("/", 5)[-5:]
            sha = trace.object(source["url"], (root / frequency / filename).read_bytes())
            if sha != source["sha256"]:
                raise ValueError(f"Archivo de datos cambiado durante la lectura: {filename}")
        trace.history(symbol,interval,start,end,candles,sources)
    atomic_write(root / f"{start}_{end}.json", json.dumps(sources, indent=2).encode())
    return candles
