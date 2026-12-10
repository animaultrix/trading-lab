import csv
import io
import json
from bisect import bisect_left
from dataclasses import replace
from datetime import date
from statistics import median

from .backtest import Costs, simulate
from .data import INTERVALS, atomic_write, load_history
from .orders import simulate_orders
from .strategies import DEFAULTS, advanced_factory, candidates, signals


def check_mayer(bars):
    """Reproduce stored local notebook results under its own fill settings."""
    days = [bar.day for bar in bars]
    signal = signals("mayer", bars, DEFAULTS["mayer"])
    details = []
    for first, target, trades, first_order in [
        ("2018-06-01", 1748.94, 26, ("2018-07-19", 7381.89, 1.33910)),
        ("2023-01-01", 260.62, 12, ("2023-01-02", 16617.18, 0.59489)),
    ]:
        start = bisect_left(days, date.fromisoformat(first))
        end = bisect_left(days, date(2026, 12, 8))
        metrics, _, orders = simulate(
            bars, signal, start, end, 10000,
            Costs(slippage_bps=0, tick_slippage=.01, quantity_step=.00001, size_at_signal=True))
        order = orders[0] if orders else (None, None, 0, 0)
        passed = (days[start].isoformat() == first and days[end-1] == date(2026, 12, 7)
                  and abs(metrics["return"] * 100 - target) < .02
                  and metrics["trades"] == trades and str(order[0]) == first_order[0]
                  and abs(order[2] - first_order[1]) < 1e-8 and abs(order[3] - first_order[2]) < 1e-8)
        details.append(dict(start=first, expected_return=target, expected_trades=trades,
                            first_order=[str(order[0]), order[2], order[3]], passed=passed, **metrics))
    return details


def score(metrics, min_trades):
    value = metrics["calmar"]
    return value if value is not None and metrics["trades"] >= min_trades else float("-inf")


def write_csv(path, rows):
    if rows:
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
        atomic_write(path, buffer.getvalue().encode("utf-8"))


def run(config, cache, out, offline, progress=lambda message: None):
    from .provenance import ACTIVE
    trace = ACTIVE.get()
    data_start, start, split, end = map(date.fromisoformat,
        (config[key] for key in ("data_start", "start", "holdout_start", "end")))
    if not data_start < start < split < end:
        raise ValueError("Dates must be strictly chronological")
    symbols = config["symbols"]
    if not symbols or len(set(symbols)) != len(symbols):
        raise ValueError("Expected distinct symbols")
    interval = config.get("interval", "1d")
    step = INTERVALS[interval]
    if config.get("market", "spot") not in {"spot", "short_sim"}:
        raise ValueError("Modelo de ejecución inválido")
    bars = {symbol: load_history(symbol, data_start, end, cache, offline, interval) for symbol in symbols}
    progress("Históricos validados")
    capital, costs = config.get("capital", 10000), Costs(**config.get("costs", {}))
    min_trades = config.get("min_trades", 3)
    folds = [date.fromisoformat(d) for d in config["folds"]]
    if (len(folds) < 2 or folds != sorted(set(folds)) or not start < folds[0]
            or folds[-1] != split):
        raise ValueError("Walk-forward boundaries must end at holdout_start")
    grids = config["strategies"]
    verification = None
    if "mayer" in grids:
        # Reference data is used for fixed reproduction, never parameter selection.
        reference = load_history("BTCUSDT", date(2017, 8, 17), date(2026, 12, 8), cache, offline)
        verification = check_mayer(reference)
        if trace:
            for first in ("2018-06-01", "2023-01-01"):
                trace.simulation("mayer",DEFAULTS["mayer"],"BTCUSDT",first,"2026-12-08",
                                 "reference","notebook")
        if not all(row["passed"] for row in verification):
            print("Mayer: notebook reproduction differs. Parameter search disabled.")
    rows, curves, ranking = [], [], []
    selections = {}

    signal_cache = {}

    def evaluate(symbol, name, params, left, right, stage, scenario, execution, save_curve=False):
        stop, first = (right-data_start)//step, (left-data_start)//step
        data = bars[symbol][:stop]
        factory = advanced_factory(name)
        if factory:
            metrics, curve, *_ = simulate_orders(
                data, factory, params, first, stop, capital, execution, market=config.get("market", "spot"))
        else:
            key = symbol, name, tuple(sorted(params.items())), stop
            if key not in signal_cache:
                if len(signal_cache) >= 16:
                    signal_cache.pop(next(iter(signal_cache)))
                signal_cache[key] = signals(name, data, params)
            metrics, curve, _ = simulate(
                data, signal_cache[key], first, stop, capital, execution, baseline=name == "hold")
        label = json.dumps(params, sort_keys=True)
        if trace:
            trace.simulation(name,params,symbol,left,right,stage,scenario,
                             eligible=name != "hold" and stage in {"walk_train","train"})
        rows.append(dict(symbol=symbol, strategy=name, params=label, start=left, end=right,
                         stage=stage, scenario=scenario, **metrics))
        if save_curve:
            curves.extend(dict(symbol=symbol, strategy=name, day=d, equity=e, drawdown=dd)
                          for d, e, dd in curve)
        return metrics

    def select(name, options, right, stage, scope):
        values = []
        for params in options:
            metrics = [evaluate(symbol, name, params, start, right, stage, "base", costs)
                       for symbol in scope]
            values.append(score(metrics[0], min_trades) if len(metrics) == 1 else
                          median(score(m, min_trades) for m in metrics))
        index = max(range(len(values)), key=values.__getitem__)
        if trace:
            trace.decision(name,options[index],scope,right,stage,len(options),mode)
        return options[index], values[index], values

    strategies = {"hold": {}, **grids}
    mode = config.get("selection_mode", "common")
    fixed = config.get("fixed_params", {})
    if mode not in {"common", "independent", "fixed"}:
        raise ValueError("Modalidad de selección inválida")
    for name, grid in strategies.items():
        progress(f"Entrenamiento y walk-forward · {name}")
        original = DEFAULTS[name]
        allowed = name != "mayer" or all(row["passed"] for row in verification)
        options = [fixed.get(name, original)] if mode == "fixed" else list(candidates(name, grid if allowed else {}))
        if not allowed and options != [original]:
            raise ValueError("La configuración de Mayer requiere reproducir la referencia")
        for symbol in symbols:
            evaluate(symbol, name, original, start, split, "original_train", "base", costs)
        scopes = [[symbol] for symbol in symbols] if mode == "independent" and name != "hold" else [symbols]
        for scope in scopes:
            for left, right in zip(folds, folds[1:]):
                chosen, _, _ = select(name, options, left, "walk_train", scope)
                for symbol in scope:
                    evaluate(symbol, name, chosen, left, right, "walk_oos", "base", costs)
            chosen, train_score, values = select(name, options, split, "train", scope)
            neighbors = [v for p, v in zip(options, values) if p != chosen and
                         sum(p[k] != chosen[k] for k in chosen) == 1]
            stable = bool(neighbors and train_score > 0 and median(neighbors) >= .7 * train_score)
            selections[name, tuple(scope)] = chosen, train_score, stable, allowed, neighbors

    # Freeze all choices before evaluating the reserved period.
    def median_metric(rows, field):
        values = [row[field] for row in rows if row[field] is not None]
        return median(values) if values else None

    for (name, scope), (chosen, train_score, stable, allowed, neighbors) in selections.items():
        progress(f"Evaluación final · {name}")
        results, stress = [], []
        for symbol in scope:
            evaluate(symbol, name, DEFAULTS[name], split, end, "original_final", "base", costs)
            results.append(evaluate(symbol, name, chosen, split, end, "final", "base", costs, True))
            for index, scenario in enumerate(config.get("stress", []), 1):
                stress.append(evaluate(symbol, name, chosen, split, end, "final", f"stress_{index}",
                                       replace(costs, **scenario)))
        walk = [r for r in rows if r["strategy"] == name and r["symbol"] in scope and r["stage"] == "walk_oos"]
        training = [r for r in rows if r["strategy"] == name and r["symbol"] in scope
                    and r["stage"] == "train" and json.loads(r["params"]) == chosen]
        walk_positive = sum(r["return"] > 0 for r in walk) / len(walk)
        reasons = []
        if not allowed:
            reasons.append("Reproducción de referencia pendiente")
        if not stable and mode != "fixed":
            reasons.append("Vecinos débiles o insuficientes")
        if walk_positive < .5:
            reasons.append("Menos de la mitad de ventanas walk-forward positivas")
        if any(m["trades"] < min_trades or m["return"] <= 0 for m in results):
            reasons.append("Muestra final negativa o con pocas operaciones en algún activo")
        if any(m["return"] <= 0 for m in stress):
            reasons.append("Rentabilidad negativa o nula bajo costes alternativos")
        ranking.append(dict(strategy=name, params=json.dumps(chosen, sort_keys=True),
                            scope=" / ".join(scope), aggregation="Mediana" if len(scope) > 1 else "Activo",
                            train_calmar=median_metric(training, "calmar"),
                            walk_calmar=median_metric(walk, "calmar"),
                            final_calmar=median_metric(results, "calmar"),
                            final_cagr=median_metric(results, "cagr"),
                            final_profit_factor=median_metric(results, "profit_factor"),
                            final_trades=median_metric(results, "trades"),
                            neighbors=len(neighbors), min_trades=min_trades,
                            neighbor_threshold=.7, walk_threshold=.5,
                            walk_positive=walk_positive,
                            final_return=median(m["return"] for m in results),
                            final_drawdown=median(m["drawdown"] for m in results),
                            reference_pass=allowed,
                            sensitivity_pass=stable if mode != "fixed" else None,
                            walk_pass=walk_positive >= .5,
                            holdout_pass=all(m["trades"] >= min_trades and m["return"] > 0 for m in results),
                            stress_pass=all(m["return"] > 0 for m in stress) if stress else None,
                            verdict="Referencia" if name == "hold" else
                            " | ".join(reasons) if reasons else "Robusta según filtros del estudio"))
    benchmarks = {(r["symbol"], r["start"], r["end"], r["stage"], r["scenario"]): r["return"]
                  for r in rows if r["strategy"] == "hold"}
    for row in rows:
        benchmark = benchmarks.get(tuple(row[k] for k in ("symbol", "start", "end", "stage", "scenario")))
        row["return_vs_hold"] = None if benchmark is None else row["return"] - benchmark
    for row in ranking:
        differences = [r["return_vs_hold"] for r in rows if r["strategy"] == row["strategy"]
                       and r["symbol"] in row["scope"].split(" / ")
                       and r["stage"] == "final" and r["scenario"] == "base"]
        row["final_vs_hold"] = median(differences)
    ranking.sort(key=lambda r: (r["train_calmar"] is not None, r["train_calmar"] or 0), reverse=True)
    write_csv(out / "results.csv", rows)
    write_csv(out / "curves.csv", curves)
    write_csv(out / "ranking.csv", ranking)
    atomic_write(out / "study.json", json.dumps(config, indent=2).encode())
    atomic_write(out / "mayer_reference.json", json.dumps(verification, indent=2).encode())
    from .report import report
    atomic_write(out / "report.html", report(ranking, rows, curves, symbols, verification,
                                            interval, config.get("market", "spot")).encode())
