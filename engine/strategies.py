from collections import deque
from itertools import chain, product
from statistics import mean

from .library import documents, parameter_specs, trusted_modules, validate_parameter, validate_value
from . import pine_adaptive, pine_donchian, pine_gold

# Signals observed at the close: +1 enter, -1 exit, 0 hold, None warming up.
DEFAULTS = {
    "hold": {},
    "sma": {"length": 200},
    "cross": {"fast": 50, "slow": 200},
    "donchian": {"entry": 55, "exit": 20},
    "supertrend": {"length": 10, "factor": 3},
    "mayer": {"sma": 200, "ema": 40, "slope": 20, "reg": 10},
}
LABELS = {
    "hold": "Buy and Hold", "sma": "SMA", "cross": "Cruce SMA",
    "donchian": "Donchian", "supertrend": "Supertrend", "mayer": "Mayer 1MA v3",
}
ALIASES = {}
PLUGINS = {}
PLUGIN_META = {}
for identifier, document in documents():
    DEFAULTS[identifier] = document["defaults"]
    LABELS[identifier] = document["name"]
    ALIASES[identifier] = {"close_above_sma": "sma", "sma_above_sma": "cross"}[document["rule"]]
def bundled_pine():
    for module in (pine_adaptive, pine_donchian, pine_gold):
        metadata = module.STRATEGY
        specs = parameter_specs({}, metadata["parameters"])
        yield f'{metadata["id"]}@{metadata["version"]}', {
            **metadata, "custom_parameters": True,
            "defaults": {key: spec["default"] for key,spec in specs.items()},
        }, module


for identifier, metadata, module in chain(bundled_pine(), trusted_modules()):
    if identifier in DEFAULTS:
        raise ValueError(f"Duplicate strategy: {identifier}")
    DEFAULTS[identifier] = metadata["defaults"]
    LABELS[identifier] = metadata["name"]
    PLUGINS[identifier] = module
    PLUGIN_META[identifier] = metadata


def specs_for(name):
    if name in PLUGIN_META:
        return PLUGIN_META[name]["parameters"]
    return parameter_specs(DEFAULTS[name])


def validate_strategy_parameter(name, key, value):
    if PLUGIN_META.get(name, {}).get("custom_parameters"):
        validate_value(key, value, specs_for(name)[key])
    else:
        validate_parameter(key, value)


def advanced_factory(name):
    return getattr(PLUGINS.get(name), "create_advanced", None)


def candidates(name, grid):
    defaults = DEFAULTS[name]
    if set(grid) - defaults.keys() or any(not values for values in grid.values()):
        raise ValueError(f"Invalid grid for {name}")
    yield defaults.copy()
    for values in product(*(grid.get(key, [value]) for key, value in defaults.items())):
        params = dict(zip(defaults, values))
        if params != defaults and (ALIASES.get(name, name) != "cross" or params["fast"] < params["slow"]):
            yield params


def sma(values, length):
    window = deque()
    total = 0.0
    for value in values:
        window.append(value)
        total += value
        if len(window) > length:
            total -= window.popleft()
        yield total / length if len(window) == length else None


def direction(value, baseline):
    return int(value > baseline) - int(value < baseline)


def mayer_series(closes, p):
    alpha = 2 / (p["ema"] + 1)
    length = p["reg"]
    midpoint = (length - 1) / 2
    denominator = sum((x - midpoint) ** 2 for x in range(length))
    weights = [1 / length + (x - midpoint) * midpoint / denominator
               for x in range(length)] if length else []
    ema = None
    history = deque(maxlen=length or 1)
    for close, basis in zip(closes, sma(closes, p["sma"])):
        if basis is None:
            yield None
            continue
        ratio = close / basis
        ema = ratio if ema is None else alpha * ratio + (1 - alpha) * ema
        history.append(ema)
        if len(history) < length:
            yield None
            continue
        value = sum(w * v for w, v in zip(weights, history)) if length else ema
        yield value


def mayer(closes, p):
    evaluated = deque(maxlen=p["slope"] + 1)
    for value in mayer_series(closes, p):
        if value is None:
            yield None
            continue
        evaluated.append(value)
        yield direction(value, evaluated[0]) if len(evaluated) == evaluated.maxlen else None


def supertrend(bars, length, factor, *, line=False):
    seed = []
    previous_close = atr = upper = lower = None
    trend = -1
    for bar in bars:
        tr = bar.high - bar.low if previous_close is None else max(
            bar.high - bar.low, abs(bar.high - previous_close), abs(bar.low - previous_close))
        if atr is None:
            seed.append(tr)
            if len(seed) < length:
                previous_close = bar.close
                yield None
                continue
            atr = mean(seed)
        else:
            atr = (atr * (length - 1) + tr) / length
        midpoint = (bar.high + bar.low) / 2
        top, bottom = midpoint + factor * atr, midpoint - factor * atr
        if upper is not None:
            top = top if top < upper or previous_close > upper else upper
            bottom = bottom if bottom > lower or previous_close < lower else lower
            if trend < 0 and bar.close > top:
                trend = 1
            elif trend > 0 and bar.close < bottom:
                trend = -1
        upper, lower, previous_close = top, bottom, bar.close
        yield (bottom if trend > 0 else top) if line else trend


def signals(name, bars, params):
    if set(params) != DEFAULTS[name].keys():
        raise ValueError(f"Invalid parameters for {name}")
    if name in PLUGINS:
        for key, value in params.items():
            validate_strategy_parameter(name, key, value)
        incremental = getattr(PLUGINS[name], "create", None)
        if incremental:
            on_bar = incremental(params.copy())
            result = [on_bar(bar) for bar in bars]
            if any(value is not None and (type(value) is not int or value not in (-1, 0, 1))
                   for value in result):
                raise ValueError(f"Invalid signal from {name}")
            return result
        history = []
        result = []
        for bar in bars:
            history.append(bar)
            signal = PLUGINS[name].signals(tuple(history), params.copy())
            if signal not in (None, -1, 0, 1):
                raise ValueError(f"Invalid signal from {name}")
            result.append(signal)
        return result
    name = ALIASES.get(name, name)
    for key, value in params.items():
        if key == "factor":
            if not 0 < value < 100:
                raise ValueError("Invalid Supertrend factor")
        elif type(value) is not int or (value < 1 and not (key == "reg" and value == 0)):
            raise ValueError(f"Invalid {key}: {value}")
    if name == "mayer" and params["reg"] == 1:
        raise ValueError("Mayer regression needs at least two observations")
    if name == "hold":
        return [1] * len(bars)
    closes = [bar.close for bar in bars]
    if name == "sma":
        return [direction(c, avg) if avg is not None else None
                for c, avg in zip(closes, sma(closes, params["length"]))]
    if name == "cross":
        if params["fast"] >= params["slow"]:
            raise ValueError("The fast SMA must be shorter than the slow SMA")
        return [direction(f, s) if s is not None else None for f, s in
                zip(sma(closes, params["fast"]), sma(closes, params["slow"]))]
    if name == "donchian":
        entry, exit_ = params["entry"], params["exit"]
        warmup = max(entry, exit_)
        return [None if i < warmup else
                1 if bar.close > max(b.high for b in bars[i-entry:i]) else
                -1 if bar.close < min(b.low for b in bars[i-exit_:i]) else 0
                for i, bar in enumerate(bars)]
    if name == "supertrend":
        return list(supertrend(bars, params["length"], params["factor"]))
    return list(mayer(closes, params))
