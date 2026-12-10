"""Incremental volume delta example with optional market protection."""
from collections import deque

from engine.orders import Order

STRATEGY = {
    "id": "delta_protected", "version": "1.0.0", "name": "Delta protegido",
    "description": "Delta acumulado de ventana con tamaño y protección configurables.",
    "parameters": {
        "window": {"name": "Ventana delta", "description": "Velas de volumen agresivo.", "type": "integer",
                   "default": 20, "min": 2, "max": 100, "step": 1, "optimization": [10, 20, 40]},
        "risk_stop": {"name": "Distancia stop", "type": "decimal", "default": .03,
                      "min": .01, "max": .10, "step": .01, "optimization": [.02, .03, .05]},
        "use_target": {"name": "Activar objetivo", "type": "boolean", "default": True,
                       "optimization": [True, False]},
        "exit_style": {"name": "Salida", "type": "choice", "default": "opposite",
                       "options": ["opposite", "bracket"], "optimization": ["opposite", "bracket"]},
    },
    "warmup": "window", "indicators": ["Delta de volumen", "CVD"],
    "extra_data": ["taker_buy_volume"],
}


def create_advanced(params):
    history = deque()
    total = 0.
    def on_bar(bar, position):
        nonlocal total
        delta = bar.volume_delta
        if delta is None:
            raise ValueError("Esta estrategia requiere volumen comprador agresivo")
        history.append(delta)
        total += delta
        if len(history) > params["window"]:
            total -= history.popleft()
        if len(history) < params["window"]:
            return None
        if not position.side and total > 0:
            distance = bar.close * params["risk_stop"]
            return Order("long", fraction=.5, stop=bar.close-distance,
                         target=bar.close+2*distance if params["use_target"] else None)
        if position.side and total < 0 and params["exit_style"] == "opposite":
            return Order("close")
        return None
    return on_bar


def visuals(bars, params):
    deltas, cvd, cumulative = [], [], 0.
    for bar in bars:
        delta = bar.volume_delta
        deltas.append(delta)
        if delta is not None:
            cumulative += delta
        cvd.append(cumulative if delta is not None else None)
    return [
        {"name": "Delta", "panel": "separate", "group": "Delta comprador", "style": "histogram",
         "color": "#38bdf8", "values": deltas},
        {"name": "CVD", "panel": "separate", "group": "CVD", "style": "line",
         "color": "#a78bfa", "values": cvd},
    ]
