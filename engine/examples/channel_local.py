STRATEGY = {
    "id": "canal_local", "version": "1.0.0", "name": "Canal local",
    "description": "Ruptura de máximos previos y salida por mínimos previos.",
    "defaults": {"entry": 55, "exit": 20}, "warmup": "max(entry, exit) + 1",
    "indicators": ["Canal de máximos/mínimos"], "extra_data": [],
    "optimization": {"entry": [40, 55, 80], "exit": [10, 20, 30]},
}


def channel(history, length, attr, aggregate):
    if len(history) <= length:
        return None
    return aggregate(getattr(bar, attr) for bar in history[-length-1:-1])


def signals(history, params):
    high = channel(history, params["entry"], "high", max)
    low = channel(history, params["exit"], "low", min)
    if high is None or low is None:
        return None
    close = history[-1].close
    return 1 if close > high else -1 if close < low else 0


def visuals(bars, params):
    return {
        "Canal superior": [channel(bars[:i+1], params["entry"], "high", max) for i in range(len(bars))],
        "Canal inferior": [channel(bars[:i+1], params["exit"], "low", min) for i in range(len(bars))],
    }
