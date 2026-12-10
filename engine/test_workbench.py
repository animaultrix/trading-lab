import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .library import import_document, validate_document
from .workbench import main


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.doc = {"id": "test_sma", "version": "1.0.0", "name": "Test",
                    "description": "Test", "rule": "close_above_sma",
                    "defaults": {"length": 50}}

    def test_import_does_not_replace_an_existing_version(self):
        with tempfile.TemporaryDirectory() as path, patch("engine.library.LIBRARY", Path(path)):
            self.assertEqual(import_document(self.doc), "test_sma@1.0.0")
            with self.assertRaises(ValueError):
                import_document(self.doc)

    def test_invalid_strategy_sources(self):
        for doc in [{**self.doc, "id": "../test"}, {**self.doc, "code": "import os"},
                    {**self.doc, "defaults": {"length": 500}}]:
            with self.assertRaises(ValueError):
                validate_document(doc)

    def test_run_id_cannot_be_a_path(self):
        with self.assertRaises(ValueError):
            main("backtest", {"id": "../test"})
