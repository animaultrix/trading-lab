"""JSON command boundary used by the local Next.js workbench."""
import json
import sys
import zipfile
from dataclasses import asdict
from datetime import date, timedelta
from pathlib import Path

from .backtest import Costs, simulate
from .data import DAY, INTERVALS, atomic_write, load_history
from .library import LIBRARY, documents, import_document
from .orders import simulate_orders
from .strategies import (ALIASES, DEFAULTS, LABELS, PLUGINS, PLUGIN_META, advanced_factory,
                         candidates, mayer_series, signals, sma, specs_for, supertrend,
                         validate_strategy_parameter)
from .study import run, write_csv
from .report import table

ENGINE = Path(__file__).parent
RUNS = ENGINE / "runs"
CACHE = ENGINE / "data"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "AVAXUSDT", "ADAUSDT"]


def catalog():
    imported = dict(documents())
    imported.update(PLUGIN_META)
    return [{
        "id": name, "name": label, "version": imported.get(name, {}).get("version", "1.0.0"),
        "description": imported.get(name, {}).get("description", label),
        "metadata": {key: value for key, value in imported.get(name, {}).items()
                     if key in {"warmup", "indicators", "extra_data", "optimization"}},
        "advanced": bool(advanced_factory(name)),
        "requiresShort": bool(PLUGIN_META.get(name, {}).get("requires_short")),
        "source": imported.get(name, {}).get("source"),
        "parameters": [{**spec, "key": key} for key, spec in specs_for(name).items()]
    } for name, label in LABELS.items()]


def pine_references():
    originals = ENGINE.parent / "strategies"
    ports = {meta.get("source") for meta in PLUGIN_META.values()}
    return [{"name": path.name, "status": "Port parcial contrastado con el cuaderno local"
             if path.name == "Mayer_1_Media_Visual_v3.pine" else
             "Port ejecutable · falta contraste TradingView" if path.name in ports else "Referencia · equivalencia pendiente"}
            for path in sorted(originals.iterdir()) if path.is_file() and path.suffix in {".pine", ".txt"}] if originals.exists() else []


def history_args(config):
    symbol = config["symbol"]
    start, end = [date.fromisoformat(config[key]) for key in ("start", "end")]
    if symbol not in SYMBOLS or config.get("interval", "1d") not in INTERVALS:
        raise ValueError("Activo o temporalidad incompatible")
    if config.get("market", "spot") not in {"spot", "short_sim"}:
        raise ValueError("Modelo de ejecución inválido")
    if not 2 <= (end-start).days <= 3653 or start < date(2017, 8, 17):
        raise ValueError("Intervalo fuera del rango admitido")
    return symbol, start, end


def backtest(config, out):
    symbol, start, end = history_args(config)
    name = config["strategy"]
    params = config["params"]
    if name not in DEFAULTS or not isinstance(params, dict) or set(params) != set(DEFAULTS[name]):
        raise ValueError("Estrategia o parámetros inválidos")
    for key, value in params.items():
        validate_strategy_parameter(name, key, value)
    costs = Costs(**config["costs"])
    if PLUGIN_META.get(name, {}).get("requires_short") and config.get("market", "spot") != "short_sim":
        raise ValueError("Esta estrategia original requiere el modelo Short simulado")
    interval = config.get("interval", "1d")
    step = INTERVALS[interval]
    data_start = max(date(2017, 8, 17) if symbol == "BTCUSDT" else date(2020, 10, 1),
                     start - timedelta(days=(600*step+DAY-step)//DAY))
    if data_start > start:
        raise ValueError("Fecha anterior al histórico admitido para este activo")
    print("Cargando y validando históricos", flush=True, file=sys.stderr)
    bars = load_history(symbol, data_start, end, CACHE, config.get("offline", True), interval)
    first = (start-data_start)//step
    print("Calculando señales y simulando ejecuciones", flush=True, file=sys.stderr)
    factory = advanced_factory(name)
    closes = [bar.close for bar in bars]
    family = ALIASES.get(name, name)
    overlays = {}
    if family in {"sma", "cross"}:
        for length in {params[k] for k in params if k in {"length", "fast", "slow"}}:
            overlays[f"SMA {length}"] = list(sma(closes, length))
    if family == "donchian":
        for key, attr, aggregate in [("entry", "high", max), ("exit", "low", min)]:
            length = params[key]
            overlays[key] = [None if i < length else aggregate(
                getattr(bar, attr) for bar in bars[i-length:i]) for i in range(len(bars))]
    if family == "supertrend":
        overlays["Supertrend"] = list(supertrend(bars, params["length"], params["factor"], line=True))
    separate = {}
    if family == "mayer":
        separate["Mayer (cierre / SMA)"] = [close / basis if basis else None
                for close, basis in zip(closes, sma(closes, params["sma"]))]
        separate["Mayer evaluado (EMA / regresión)"] = list(mayer_series(closes, params))
    custom_visuals = []
    if name in PLUGINS and hasattr(PLUGINS[name], "visuals"):
        visual_data = PLUGINS[name].visuals(tuple(bars), params.copy())
        if isinstance(visual_data, dict):
            overlays.update(visual_data)
        else:
            for item in visual_data:
                values = item["values"]
                if len(values) != len(bars) or item.get("panel") not in {"price", "separate"}:
                    raise ValueError("Serie visual incompatible")
                custom_visuals.append({key: value for key, value in item.items() if key != "values"} |
                                      {"points": [dict(day=bar.day, value=value)
                                                  for bar, value in zip(bars[first:], values[first:])
                                                  if value is not None]})
    trades, reasons = [], []
    if factory:
        metrics, curve, orders, trades, protection, reasons = simulate_orders(
            bars, factory, params, first, len(bars), config["capital"], costs,
            market=config.get("market", "spot"))
        for offset, label, color in [(1, "Stop Loss", "#fb7185"), (2, "Take Profit", "#34d399")]:
            custom_visuals.append(dict(name=label, panel="price", color=color, style="points",
                                       points=[dict(day=row[0], value=row[offset]) for row in protection
                                               if row[offset] is not None]))
    else:
        metrics, curve, orders = simulate(bars, signals(name, bars, params), first, len(bars),
                                         config["capital"], costs, baseline=name == "hold")
    benchmark, base_curve, _ = simulate(bars, [1]*len(bars), first, len(bars),
                                       config["capital"], costs, baseline=True)
    entry = None
    for day, side, price, quantity in ([] if factory else orders):
        if side == "buy":
            entry = (day, price)
        else:
            trades.append(dict(entry=entry[0], exit=day, entry_price=entry[1], exit_price=price,
                               quantity=quantity, pnl=quantity*(price*(1-costs.fee)-entry[1]*(1+costs.fee))))
            entry = None
    config = {**config, "version": next(row["version"] for row in catalog() if row["id"] == name)}
    def chart_lines(series):
        return [dict(name=label, points=[dict(day=bar.day, value=value)
                     for bar, value in zip(bars[first:], values[first:]) if value is not None])
                for label, values in series.items()]

    data = dict(config=config, metrics=metrics, benchmark=benchmark, orders=orders, trades=trades,
                indicators=chart_lines(overlays)+[s for s in custom_visuals if s["panel"] == "price"],
                oscillators=chart_lines(separate)+[s for s in custom_visuals if s["panel"] == "separate"],
                order_reasons=reasons,
                candles=[asdict(bar) for bar in bars[first:]], curve=[
                    dict(day=day, equity=equity, drawdown=dd, baseline=base[1], baseline_drawdown=base[2])
                    for (day, equity, dd), base in zip(curve, base_curve)])
    write_csv(out / "curves.csv", data["curve"])
    write_csv(out / "results.csv", [dict(series="strategy", **metrics), dict(series="hold", **benchmark)])
    write_csv(out / "trades.csv", trades)
    write_csv(out / "orders.csv", [dict(zip(("day", "side", "price", "quantity"), row),
                                        reason=reasons[i] if reasons else "")
                                     for i, row in enumerate(orders)])
    save_json(out / "study.json", config)
    save_json(out / "backtest.json", data)
    atomic_write(out / "report.html", (
        '<!doctype html><meta charset="utf-8"><title>Trading Lab · Backtest</title>'
        '<style>body{background:#0d1219;color:#e2e8f0;font:15px system-ui;padding:20px}'
        'td,th{padding:8px;text-align:left}.scroll{overflow:auto}</style>'
        '<h1>Trading Lab · Backtest</h1>'
        + table([dict(series="Estrategia", **metrics), dict(series="Buy and Hold", **benchmark)])
        + '<h2>Operaciones cerradas</h2>' + table(trades)
        + '<p>Valoración al cierre y posiciones abiertas sin liquidación forzada.</p>'
    ).encode())


def save_json(path, data):
    atomic_write(path, json.dumps(data, default=str, allow_nan=False, ensure_ascii=False).encode())


def study_config(config):
    names = config["strategies"]
    symbols = config["symbols"]
    if not isinstance(names, dict) or not names or not isinstance(symbols, list) or not symbols or set(symbols)-set(SYMBOLS):
        raise ValueError("Selecciona estrategias y activos admitidos")
    combinations = 0
    for name, grid in names.items():
        if name not in DEFAULTS or name == "hold" or not isinstance(grid, dict):
            raise ValueError("Rejilla incompatible")
        if PLUGIN_META.get(name, {}).get("requires_short") and config.get("market", "spot") != "short_sim":
            raise ValueError(f"{name} requiere el modelo Short simulado")
        count = 1
        for key, values in grid.items():
            if key not in DEFAULTS[name] or not isinstance(values, list) or not 1 <= len(values) <= 100:
                raise ValueError("Parámetro de rejilla inválido")
            for value in values:
                validate_strategy_parameter(name, key, value)
            count *= len(values)
        combinations += count + 1
    if config.get("selection_mode") == "fixed":
        fixed = config.get("fixed_params", {})
        for name, params in fixed.items():
            if name not in names or set(params) != set(DEFAULTS[name]):
                raise ValueError("Configuración fija incompatible")
            for key, value in params.items():
                validate_strategy_parameter(name, key, value)
    if combinations * len(symbols) > 1600 or len(config["folds"]) > 12:
        raise ValueError("Estudio demasiado grande")
    history_args({**config, "symbol": symbols[0], "start": config["data_start"]})
    return {**config, "strategy_versions": {s["id"]: s["version"] for s in catalog()
                                             if s["id"] in names or s["id"] == "hold"}}


def plan(config):
    config = study_config(config)
    start, split, end = [date.fromisoformat(config[key]) for key in ("start", "holdout_start", "end")]
    boundaries = [date.fromisoformat(value) for value in config["folds"]]
    if not start < split < end or len(boundaries) < 2 or boundaries != sorted(set(boundaries)) or not start < boundaries[0] or boundaries[-1] != split:
        raise ValueError("Revisa las fechas de entrenamiento, validación y prueba final")
    folds = len(config["folds"]) - 1
    counts = {name: 1 if config.get("selection_mode") == "fixed" else len(list(candidates(name, grid)))
              for name, grid in config["strategies"].items()}
    counts["hold"] = 1
    backtests = sum(count * (folds + 1) + folds + 3 + len(config.get("stress", []))
                    for count in counts.values()) * len(config["symbols"])
    return {"combinations": counts, "backtests": backtests,
            "mayer_conditional": "mayer" in counts and config.get("selection_mode") != "fixed"}


def study(config, out):
    config = study_config(config)
    config["planned_combinations"] = plan(config)["combinations"]
    run(config, CACHE, out, config.get("offline", True),
        lambda message: print(message, flush=True, file=sys.stderr))


def describe_run(config, out):
    source = dict(
        interval=config.get("interval", "1d"), market=config.get("market", "spot"), source="Binance Spot", timezone="UTC",
        execution="Next open; benchmark enters at first open",
        limitations=["Daily close drawdown", "No intraday liquidity model",
                     "Open positions are valued at the final close"],
    )
    save_json(out / "manifest.json", source)


def datasets():
    output = []
    for symbol in SYMBOLS:
        for interval, step in INTERVALS.items():
            root = CACHE / symbol
            if interval != "1d":
                root = root / interval
            summaries = []
            for path in sorted(root.glob("????-??-??_????-??-??.json")):
                first, last = map(date.fromisoformat, path.stem.split("_"))
                summaries.append(dict(start=first, end=last, candles=(last-first)//step, gaps=0))
            output.append(dict(symbol=symbol, interval=interval, source="Binance Spot",
                               bytes=sum(path.stat().st_size for path in root.glob("*/*.zip")),
                               windows=summaries))
    return output


def package(out):
    pending = out / ".experiment.zip"
    with zipfile.ZipFile(pending, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(out.iterdir()):
            if path.suffix in {".json", ".csv", ".html"}:
                archive.write(path, path.name)
    pending.replace(out / "experiment.zip")


def main(command, payload):
    if command == "catalog":
        return catalog()
    if command == "datasets":
        return datasets()
    if command == "pine_references":
        return pine_references()
    if command == "plan":
        return plan(payload)
    if command == "import":
        return import_document(payload)
    if command == "pine":
        code = payload["code"]
        if not isinstance(code, str) or not 1 <= len(code) <= 100_000:
            raise ValueError("Referencia Pine vacía o demasiado grande")
        import hashlib
        key = hashlib.sha256(code.encode()).hexdigest()[:16]
        atomic_write(LIBRARY / "pine" / f"{key}.pine", code.encode())
        return key
    if command == "download":
        symbol, start, end = history_args(payload)
        print(f"Descargando o verificando {symbol} · {start} a {end} (exclusivo)",
              flush=True, file=sys.stderr)
        return len(load_history(symbol, start, end, CACHE, interval=payload.get("interval", "1d")))
    import re
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", payload["id"]):
        raise ValueError("Identificador de ejecución inválido")
    out = RUNS / payload["id"]
    out.mkdir(parents=True, exist_ok=False)
    (out / ".workbench").touch()
    from .provenance import tracked
    config = payload["config"]
    with tracked(out,config,command,local_strategy_sources(config)) as trace:
        if command == "backtest":
            backtest(config, out)
            trace.simulation(config["strategy"],config["params"],config["symbol"],
                             config["start"],config["end"],"backtest","base",eligible=config["strategy"] != "hold")
            trace.simulation("hold",{},config["symbol"],config["start"],config["end"],"benchmark","base")
        elif command == "study":
            study(config, out)
        else:
            raise ValueError("Acción desconocida")
        describe_run(config, out)
        package(out)
    return out.name


def local_strategy_sources(config):
    names = list(config.get("strategies", {})) or [config.get("strategy")]
    for name in names:
        if name in PLUGINS:
            path = Path(PLUGINS[name].__file__)
            if path.is_relative_to(ENGINE):
                yield path
                approval = path.with_suffix(".json")
                if approval.exists():
                    yield approval
        if name in ALIASES:
            path = LIBRARY / f"{name}.json"
            if path.is_file():
                yield path


if __name__ == "__main__":
    try:
        print(json.dumps(main(sys.argv[1], json.load(sys.stdin)), ensure_ascii=False))
    except (ValueError, KeyError, TypeError, IndexError, OSError) as exc:
        sys.exit(f"Error: {exc}")
