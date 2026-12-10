"""Loopback regression for experiment identity, classification and fixed transfer."""
import csv
import io
import json
import unittest

from .smoke_local_api import get, wait_job


class HistorySmoke(unittest.TestCase):
    def test_exact_results_and_fixed_transfer(self):
        config = dict(start="2022-01-01", end="2026-01-01", capital=10000, interval="1d",
                      costs={"fee": .0015, "slippage_bps": 5}, offline=True, internal=True)
        backtest = wait_job("backtest", dict(config, symbol="BTCUSDT", strategy="mayer",
                                             params=dict(sma=200, ema=40, slope=20, reg=10)))
        study = dict(config, kind="Optimización", data_start="2020-10-01", holdout_start="2025-01-01",
                     folds=["2023-01-01", "2024-01-01", "2025-01-01"], symbols=["BTCUSDT"],
                     strategies={"mayer": {"ema": [25, 40]}})
        optimized = wait_job("study", study)
        ranking = list(csv.DictReader(io.StringIO(get(f"?action=file&id={optimized}&file=ranking.csv").decode())))
        self.assertEqual({row["strategy"] for row in ranking}, {"mayer","hold"})
        fixed = json.loads(next(row["params"] for row in ranking if row["strategy"] == "mayer"))
        validated = wait_job("study", dict(study, kind="Investigación", selection_mode="fixed",
                                          symbols=["BTCUSDT", "ETHUSDT"], strategies={"mayer": {}},
                                          fixed_params={"mayer": fixed}))
        rows = list(csv.DictReader(io.StringIO(get(f"?action=file&id={validated}&file=results.csv").decode())))
        self.assertEqual({row["symbol"] for row in rows}, {"BTCUSDT","ETHUSDT"})
        self.assertEqual({json.dumps(json.loads(row["params"]),sort_keys=True) for row in rows
                          if row["strategy"] == "mayer" and row["stage"] in {"train","walk_oos","final"}},
                         {json.dumps(fixed,sort_keys=True)})
        for id_, kind in [(backtest,"Backtesting"), (optimized,"Optimización"), (validated,"Investigación")]:
            experiment = json.loads(get(f"?action=experiment&id={id_}"))
            self.assertEqual((experiment["id"],experiment["kind"],experiment["internal"]), (id_,kind,True))
        json.loads(get(payload={"action":"rename","id":optimized,"config":{"name":"Mayer · comprobación"}}))
        saved = {entry["id"]:entry for entry in json.loads(get())}
        self.assertEqual(saved[optimized]["name"], "Mayer · comprobación")
        self.assertTrue(get(f"?action=file&id={validated}&file=experiment.zip").startswith(b"PK"))


if __name__ == "__main__":
    unittest.main()
