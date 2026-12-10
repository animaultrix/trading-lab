"""A linear-time causal SMA with a private rolling window per run."""
from collections import deque

STRATEGY = {
    "id": "sma_incremental", "version": "1.0.0", "name": "SMA incremental",
    "description": "Cierre frente a media móvil de actualización incremental.",
    "parameters": {"window": {"name": "Ventana SMA", "type": "integer", "default": 50,
                              "min": 2, "max": 500, "step": 1, "optimization": [20, 50, 100]}},
}


def create(params):
    values = deque()
    total = 0.
    window = params["window"]
    def on_bar(bar):
        nonlocal total
        values.append(bar.close)
        total += bar.close
        if len(values) > window:
            total -= values.popleft()
        if len(values) < window:
            return None
        mean = total/window
        return int(bar.close > mean)-int(bar.close < mean)
    return on_bar
