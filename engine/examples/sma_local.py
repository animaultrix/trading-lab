from statistics import mean

STRATEGY = {
    "id": "sma_local", "version": "1.0.0", "name": "SMA local",
    "description": "Tendencia por media simple del cierre.",
    "defaults": {"length": 100}, "warmup": "length",
    "indicators": ["SMA"], "extra_data": [], "optimization": {"length": [50, 100, 150]},
}


def signals(history, params):
    length = params["length"]
    if len(history) < length:
        return None
    close = history[-1].close
    average = mean(bar.close for bar in history[-length:])
    return int(close > average) - int(close < average)
