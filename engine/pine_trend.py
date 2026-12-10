"""Causal band calculations transcribed from the Gold V2 and Adaptive V1 originals."""
from collections import deque
from math import fsum

from .orders import Order


def integer(default, low=1, grid=()):
    return dict(type="integer", default=default, min=low, step=1, optimization=list(grid))


def decimal(default, low, step, grid=(), high=None):
    result = dict(type="decimal", default=default, min=low, step=step, optimization=list(grid))
    if high is not None:
        result["max"] = high
    return result


def choice(default, *others):
    return dict(type="choice", default=default, options=[default, *others])


def boolean(default):
    return dict(type="boolean", default=default)


def moving_average(length, method):
    values = deque(maxlen=length)
    previous = None

    def update(value):
        nonlocal previous
        values.append(value)
        if method == "EMA":
            alpha = 2 / (length + 1)
            previous = value if previous is None else alpha*value + (1-alpha)*previous
        elif len(values) < length:
            return None
        elif method == "RMA" and previous is not None:
            previous = value/length + (1-1/length)*previous
        elif method == "WMA":
            previous = fsum(i*v for i,v in enumerate(values, 1))/(length*(length+1)/2)
        else:
            previous = fsum(values)/length
        return previous
    return update


def bands(params, *, adaptive):
    length = params["periodo"]
    atr = moving_average(length, params["metodoATR"])
    source = params.get("fuente", params.get("metodo"))
    center = moving_average(length, {"EMA de HL2":"EMA", "WMA de HL2":"WMA"}.get(source, "SMA"))
    history = deque(maxlen=length)
    er_window = deque(maxlen=params.get("periodoER", 1)+1)
    memory = deque(maxlen=params.get("memoria", 1))
    previous_close = up = down = None
    trend = 1

    def freedom(er):
        mode = params["modo"]
        if mode == "Clasico":
            return 0.
        if er is None or mode == "Libre (V2)":
            return 1.
        if mode == "ER binario":
            return params["libMax"] if er >= params["umbralER"] else params["libMin"]
        weight = min(1., max(0., er/params["umbralER"]))
        return params["libMin"] + (params["libMax"]-params["libMin"])*weight

    def step(bar):
        nonlocal previous_close, up, down, trend
        mid = (bar.high+bar.low)/2
        avg = center(mid)
        history.append(bar)
        er_window.append(bar.close)
        tr = bar.high-bar.low
        if previous_close is not None:
            tr = max(tr, abs(bar.high-previous_close), abs(bar.low-previous_close))
        value = atr(tr)
        if source == "Maximos y minimos":
            upper, lower = max(b.high for b in history), min(b.low for b in history)
        elif source == "Extremos del cierre":
            upper, lower = max(b.close for b in history), min(b.close for b in history)
        elif source == "Extremos HL2":
            mids = [(b.high+b.low)/2 for b in history]
            upper, lower = max(mids), min(mids)
        else:
            upper = lower = mid if source == "HL2 original" else avg
        if value is None or upper is None:
            previous_close = bar.close
            return None, None, trend, 0, None, False
        distance = value * (params["mult"] if adaptive else params["multiplicador"])
        base_up, base_down = upper-distance, lower+distance
        ready = up is not None
        prior_up, prior_down = (up, down) if ready else (base_up, base_down)
        restrict_up = max(base_up, prior_up) if previous_close is not None and previous_close > prior_up else base_up
        restrict_down = min(base_down, prior_down) if previous_close is not None and previous_close < prior_down else base_down
        er = None
        if adaptive:
            if len(er_window) == er_window.maxlen:
                travel = fsum(abs(b-a) for a,b in zip(er_window, list(er_window)[1:]))
                er = max(-1., min(1., (er_window[-1]-er_window[0])/travel)) if travel else 0.
            a, b = freedom(er), freedom(None if er is None else -er)
            up = base_up if a == 1 else restrict_up + a*(base_up-restrict_up)
            down = base_down if b == 1 else restrict_down + b*(base_down-restrict_down)
        else:
            memory.append((base_up,base_down))
            mode = params["restriccion"]
            if mode == "Libre":
                up, down = base_up, base_down
            elif mode == "Original":
                up, down = restrict_up, restrict_down
            else:
                up = min(restrict_up,max(p[0] for p in memory))
                down = max(restrict_down,min(p[1] for p in memory))
        old = trend
        threshold_up, threshold_down = (up,down) if params.get("nivelSenal") == "Vela actual" else (prior_up,prior_down)
        if trend == -1 and bar.close > threshold_down:
            trend = 1
        elif trend == 1 and bar.close < threshold_up:
            trend = -1
        event = trend if previous_close is not None and old != trend else 0
        previous_close = bar.close
        return up, down, trend, event, er, ready
    return step


def order_for(direction, position, allocation=.7):
    if not direction or direction == position.side:
        return None
    if position.side:
        return Order("reverse", fraction=allocation)
    return Order("long" if direction > 0 else "short", fraction=allocation)


def band_visuals(bars, params, adaptive):
    step = bands(params, adaptive=adaptive)
    rows = [step(bar) for bar in bars]
    return [
        dict(name="Banda alcista", panel="price", color="#34d399",
             values=[up if trend == 1 else None for up,_,trend,*_ in rows]),
        dict(name="Banda bajista", panel="price", color="#fbbf24",
             values=[down if trend == -1 else None for _,down,trend,*_ in rows]),
        dict(name="ER direccional", panel="separate", group="ER", values=[r[4] for r in rows]),
    ][:3 if adaptive else 2]
