import json
import os
import signal
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .provenance import Ledger, identity, tracked
from .research_registry import recover


class ProvenanceTests(unittest.TestCase):
    def test_from_archived_study_identical_outputs(self):
        from .study import run
        from .test_engine import bars
        from datetime import date
        from .provenance import ACTIVE
        config = dict(symbols=["BTCUSDT"],data_start="2024-01-01",start="2024-01-04",
                      holdout_start="2024-01-12",end="2024-01-18",
                      folds=["2024-01-08","2024-01-12"],strategies={"sma":{"length":[2,3]}})
        history = bars([100+i%5 for i in range(17)])
        self.assertEqual(history[0].day,date(2024,1,1))
        def load(symbol, start, end, cache, offline, interval):
            trace = ACTIVE.get()
            if trace:
                trace.history(symbol,interval,start,end,history,[])
            return history
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"TRADING_LAB_LEDGER":tmp}), \
                patch("engine.study.load_history",side_effect=load), \
                patch.dict("engine.strategies.DEFAULTS", {"sma":{"length":2}}):
            base, shadow = Path(tmp)/"baseline",Path(tmp)/"shadow"
            run(config,Path(tmp),base,True)
            with tracked(shadow,config,"study"):
                run(config,Path(tmp),shadow,True)
            for path in base.iterdir():
                self.assertEqual(path.read_bytes(),(shadow/path.name).read_bytes(),path.name)

    def test_hash_and_append_only_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Ledger(tmp)
            self.assertEqual(identity("config", {"b":2,"a":1}), identity("config", {"a":1,"b":2}))
            raw = ledger.put(b"data")
            manifest = ledger.put(json.dumps({"objects":[{"sha256":raw}]}).encode())
            ledger.event("example","completed",{"manifest":manifest})
            self.assertEqual(Ledger(tmp).events("example")[0][0],"completed")
            Ledger(tmp).verify(manifest)
            with sqlite3.connect(ledger.db) as db, self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM events")
            (Path(tmp)/"sha256"/raw).write_bytes(b"modified")
            with self.assertRaises(ValueError):
                ledger.verify(manifest)

    def test_attempts_decisions_and_abort(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"TRADING_LAB_LEDGER":tmp}):
            out = Path(tmp)/"output"
            out.mkdir()
            config = {"strategy":"sma","params":{"length":20}}
            with tracked(out,config,"study") as first:
                for stage in ("train","walk_train","final"):
                    first.simulation("sma",config["params"],"BTCUSDT","2020-01-01","2021-01-01",
                                     stage,"base",eligible=stage != "final")
                first.decision("sma",config["params"],["BTCUSDT"],"2021-01-01","train",2,"common")
            with self.assertRaises(InterruptedError):
                with tracked(out,{**config,"retry_of":first.execution},"study") as retry:
                    self.assertEqual(first.configuration,retry.configuration)
                    self.assertNotEqual(first.execution,retry.execution)
                    signal.raise_signal(signal.SIGTERM)
            self.assertEqual(retry.ledger.events(retry.execution)[-1][0],"aborted")
            with self.assertRaises(ValueError):
                with tracked(out,config,"study") as failed:
                    raise ValueError("fixture")
            self.assertEqual(failed.ledger.events(failed.execution)[-1][0],"failed")
            kinds = [kind for kind,_ in first.ledger.events(first.execution)]
            self.assertEqual((kinds.count("candidate"),kinds.count("simulation"),kinds.count("selection")),(1,3,1))

    def test_recovery_idempotent_and_non_destructive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = root/"engine/runs/old"
            run.mkdir(parents=True)
            config = run/"study.json"
            original = b'{"strategy":"mayer","symbol":"BTCUSDT","start":"2020-01-01","end":"2021-01-01"}'
            config.write_bytes(original)
            ledger = Ledger(root/"registry")
            one = recover(ledger,root)
            two = recover(ledger,root)
            self.assertEqual(one,two)
            self.assertEqual(one["runs"],1)
            self.assertIsNone(one["unrecoverable_trials"])
            self.assertEqual(config.read_bytes(),original)
            with sqlite3.connect(ledger.db) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM events WHERE kind='exposure'").fetchone()[0],1)
