"""Administrative commands for the additive Phase 1 ledger."""
import argparse
import csv
import json
import re
from pathlib import Path

from .provenance import Ledger, ROOT, identity, strategy_key


def recover(ledger, project=ROOT):
    summary = {"runs":0,"simulation_rows":0,"candidate_observations":0,"notebook_cells":0,
               "notebook_reported_backtests":{}, "unrecoverable_trials":None, "complete":False}
    unique = set()

    def record(execution, kind, payload):
        ledger.event(execution,kind,payload,key=identity("legacy-v1",[execution,kind,payload]))

    def observed(execution, symbol, interval, start, end, why):
        if start and end and start < end:
            record(execution,"exposure",dict(family="mayer",symbol=symbol,interval=interval,
                                            start=start,end=end,state="OBSERVED",reason=why))

    notebook = project / "references/pruebas.ipynb"
    if notebook.is_file():
        raw = notebook.read_bytes()
        sha = ledger.put(raw)
        key = "legacy-notebook-" + sha
        record(key,"legacy_artifact",dict(path="references/pruebas.ipynb",sha256=sha))
        for i,cell in enumerate(json.loads(raw)["cells"]):
            if cell.get("cell_type") != "code":
                continue
            summary["notebook_cells"] += 1
            executed = any(o.get("output_type") in {"stream","display_data","execute_result"}
                           for o in cell.get("outputs",[]))
            record(key,"notebook_cell",dict(index=i,status="output_saved" if executed else "unconfirmed",
                                          count=cell.get("execution_count"),exact_trials=None))
            for output in cell.get("outputs",[]):
                match = re.search(r"Backtests realizados:\s*(\d+)", "".join(output.get("text",[])))
                if match:
                    summary["notebook_reported_backtests"][str(i)] = int(match[1])
                    record(key,"notebook_total",dict(index=i,reported_backtests=int(match[1]),
                                                     independent_trials=None))
        cells = json.loads(raw)["cells"]
        evidence = "".join(text for output in cells[9].get("outputs",[])
                           for text in output.get("text",[])) if len(cells) > 9 else ""
        timeline = "".join(text for output in cells[1].get("outputs",[])
                           for text in output.get("text",[])) if len(cells) > 1 else ""
        date_match = re.search(r"a (\d{4}-\d{2}-\d{2})",timeline)
        if date_match:
            from datetime import date, timedelta
            end = (date.fromisoformat(date_match[1])+timedelta(days=1)).isoformat()
            for symbol in ("BTCUSDT","ETHUSDT","BNBUSDT","SOLUSDT","AVAXUSDT","ADAUSDT"):
                if f"Procesando: {symbol}" in evidence and "Backtests realizados: 72" in evidence:
                    observed(key,symbol,"1d","2023-01-01",end,
                             "Celda 9 ejecutada, ventana explícita 2023-Actual con FIN compartido; el inicio efectivo de la otra ventana queda sin inferir")

    for config_path in sorted((project / "engine/runs").glob("*/study.json")):
        config = json.loads(config_path.read_bytes())
        name = config_path.parent.name
        if config.get("strategy") != "mayer" and "mayer" not in config.get("strategies", {}):
            continue
        key = "legacy-" + identity("legacy-run-v1",[name,config])
        summary["runs"] += 1
        record(key,"legacy_run",dict(report_id=name,config=config,exact_prior_attempts=None))
        for path in sorted(config_path.parent.iterdir()):
            if path.is_file() and path.suffix in {".json",".csv",".zip",".html"}:
                record(key,"legacy_artifact",dict(path=str(path.relative_to(project)),sha256=ledger.put(path.read_bytes())))
        results = config_path.with_name("results.csv")
        candidates = set()
        if results.is_file():
            with results.open(newline="",encoding="utf-8") as file:
                for i,row in enumerate(csv.DictReader(file)):
                    if row.get("strategy") != "mayer" or not row.get("params"):
                        continue
                    params = json.loads(row["params"])
                    candidate = identity("candidate-v1",[strategy_key("mayer"),params])
                    record(key,"legacy_simulation",dict(row=i,candidate=candidate,**row))
                    summary["simulation_rows"] += 1
                    candidates.add(candidate)
                    observed(key,row.get("symbol"),config.get("interval","1d"),row.get("start"),row.get("end"),"Fila Mayer recuperada")
        if config.get("strategy") == "mayer":
            candidates.add(identity("candidate-v1",[strategy_key("mayer"),config.get("params",{})]))
            observed(key,config.get("symbol"),config.get("interval","1d"),config.get("start"),config.get("end"),
                     "Backtest Mayer guardado")
        summary["candidate_observations"] += len(candidates)
        unique.update(candidates)
        for candidate in sorted(candidates):
            record(key,"legacy_candidate",dict(candidate=candidate))
        reference = config_path.with_name("mayer_reference.json")
        if reference.is_file():
            for row in json.loads(reference.read_bytes()) or []:
                observed(key,"BTCUSDT","1d",row.get("start"),"2026-12-08","Reproducción del cuaderno con fin exclusivo fijo en check_mayer")
    record("legacy-mayer","uncertainty",dict(family="mayer",unrecoverable_trials=None,
           completeness="unknown",reason="No hay inventario completo de ensayos externos, abortados o sin salida guardada"))
    summary["unique_saved_configurations"] = len(unique)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path)
    subs = parser.add_subparsers(dest="action",required=True)
    subs.add_parser("recover")
    verify = subs.add_parser("verify")
    verify.add_argument("sha")
    events = subs.add_parser("events")
    events.add_argument("execution")
    runs = subs.add_parser("runs")
    runs.add_argument("--limit", type=int, default=20)
    record = subs.add_parser("exposure")
    for key in ("execution","family","symbol","interval","start","end","state","reason"):
        record.add_argument(key)
    record.add_argument("--decision")
    args = vars(parser.parse_args())
    ledger = Ledger(args.pop("registry"))
    action = args.pop("action")
    if action == "recover":
        result = recover(ledger)
    elif action == "verify":
        result = ledger.verify(args["sha"])
    elif action == "events":
        result = ledger.events(args["execution"])
    elif action == "runs":
        import sqlite3
        with sqlite3.connect(ledger.db) as db:
            result = [dict(execution=execution,status=kind,at=stamp,**json.loads(payload))
                      for execution,kind,stamp,payload in db.execute(
                          "SELECT execution,kind,at_utc,payload FROM events "
                          "WHERE kind IN ('completed','aborted','failed') ORDER BY seq DESC LIMIT ?",
                          (max(0,args["limit"]),))]
    else:
        ledger.exposure(**args)
        result = {"recorded":True}
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
