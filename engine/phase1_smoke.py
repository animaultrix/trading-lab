"""Verify the workbench with cached data and disposable output."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

from . import workbench
from .provenance import Ledger


if __name__ == "__main__":
    config = dict(strategy="sma",params={"length":50},capital=10000,symbol="BTCUSDT",
                  start="2024-01-01",end="2024-02-01",offline=True,costs={})
    report_id = "phase1-smoke-" + uuid4().hex[:8]
    with TemporaryDirectory() as folder, patch.object(workbench,"RUNS",Path(folder)):
        workbench.main("backtest", {"id":report_id,"config":config})
        ledger = Ledger()
        import sqlite3
        with sqlite3.connect(ledger.db) as db:
            row = db.execute("SELECT execution FROM events WHERE kind='completed' "
                             "AND json_extract(payload,'$.report_id')=?", (report_id,)).fetchone()
        events = ledger.events(row[0])
        sha = events[-1][1]["manifest"]
        manifest = ledger.verify(sha)
        assert manifest["report_id"] == report_id
        assert any(item["name"].endswith("/normalized.json") for item in manifest["objects"])
        print("execution",row[0],"verified_manifest",sha)
