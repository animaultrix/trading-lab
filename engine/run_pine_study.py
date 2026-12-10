"""Persist the reviewed BTC comparison through the same pipeline as Histórico."""
import json
from pathlib import Path

from .workbench import main

if __name__ == "__main__":
    config = json.loads(Path(__file__).with_name("pine_study.json").read_text())
    print(main("study", {"id":"pine-originales-btc-v1","config":{**config,"offline":True}}))
