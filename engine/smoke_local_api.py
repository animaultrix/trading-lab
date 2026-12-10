"""Optional integration check against a running loopback Next.js server."""
import json
import time
import unittest
import uuid
import zipfile
from io import BytesIO
from urllib.request import Request, urlopen

URL = "http://localhost:3000/api/lab"


def get(query="", payload=None):
    kwargs = {} if payload is None else {
        "data": json.dumps(payload).encode(),
        "headers": {"Content-Type": "application/json", "Origin": "http://localhost:3000"},
    }
    with urlopen(Request(URL + query, **kwargs), timeout=15) as result:
        return result.read()


def wait_job(action, config):
    result = json.loads(get(payload={"action": action, "config": config}))
    for _ in range(100):
        state = json.loads(get("?action=job&id=" + result["id"]))
        if state["status"] != "running":
            if state["status"] != "done":
                raise AssertionError(state)
            return state["result"]
        time.sleep(.15)
    raise TimeoutError("Job did not finish")


class LocalIntegration(unittest.TestCase):
    def test_import_backtest_optimize_and_export(self):
        key = json.loads(get(payload={"action": "import", "config": {
            "id": "test_" + uuid.uuid4().hex[:8], "version": "1.0.0", "name": "Integration test",
            "description": "Integration test", "rule": "close_above_sma", "defaults": {"length": 100},
        }}))
        shared = {"start": "2020-01-01", "end": "2026-01-01", "capital": 10000,
                  "costs": {"fee": .0015, "slippage_bps": 5}, "offline": True}
        run = wait_job("backtest", {**shared, "symbol": "BTCUSDT", "strategy": key, "params": {"length": 100}})
        result = json.loads(get(f"?action=file&id={run}&file=backtest.json"))
        self.assertGreater(len(result["trades"]), 0)
        self.assertEqual(len(result["curve"]), len(result["candles"]))
        self.assertEqual(result["config"]["version"], "1.0.0")
        study = wait_job("study", {**shared, "data_start": "2018-05-01", "holdout_start": "2024-01-01",
                                   "folds": ["2022-01-01", "2023-01-01", "2024-01-01"],
                                   "symbols": ["BTCUSDT"], "strategies": {key: {"length": [50, 100, 150]}}})
        with zipfile.ZipFile(BytesIO(get(f"?action=file&id={study}&file=experiment.zip"))) as archive:
            self.assertTrue({"report.html", "ranking.csv", "study.json"} <= set(archive.namelist()))
            self.assertIn(key, archive.read("ranking.csv").decode())


if __name__ == "__main__":
    unittest.main()
