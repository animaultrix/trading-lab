"""Supertrend Donchian V5 state machine, based on the original Pine file."""
from collections import deque
from math import ceil, floor

from .orders import Order
from .pine_adaptive import PARAMETERS, date_ms
from .pine_trend import bands, band_visuals, boolean, choice, decimal, integer

PARAMS = {k:v for k,v in PARAMETERS.items() if k not in
          {"entradaInicial","mostrarLibre","mostrarSenales","mostrarRelleno","mostrarEstado","mostrarTabla"}}
PARAMS.update(
    modo=choice("Libre (V2)","Clasico","ER progresivo","ER binario"),
    modoOperacion=choice("Donchian LONG","Donchian SHORT"), dcPeriodo=integer(22,2,(15,22,35)),
    dcModo=choice("Rebote confirmado","Espera fija","Ruptura del canal"),
    dcEspera=integer(2,0,(1,2,4)), dcExtra=integer(8,0),
    dcRebote=choice("Romper extremo anterior","Cierre mejora"), dcMitad=boolean(True),
    dcInvalidar=boolean(True), dcCancelarCentral=boolean(False),
    filtroPendiente=choice("Desactivado","Evitar canal adverso","Rebote reforzado"),
    periodoPendiente=integer(5), periodoRefuerzo=integer(2,2), dcUsarStop=boolean(True),
    dcConservarStop=boolean(False), dcBuffer=integer(0,0), maxSinConfirmar=integer(0,0),
    mostrarCanal=boolean(True), canalSiempre=boolean(False), mostrarST=boolean(True),
    mostrarSTPrevio=boolean(False), mostrarSL=boolean(True), mostrarMarcas=boolean(False),
    mostrarOperaciones=boolean(True), tick=decimal(.01,.00000001,.00000001),
)

STRATEGY = dict(id="pine_donchian",version="1.0.0",name="Supertrend Donchian V5",
                description="Canal previo, espera y confirmación de Supertrend.",source="Supertrend_Donchian_V5_Entradas_Claras.txt",
                parameters=PARAMS)


def create_advanced(p):
    if p["libMin"] > p["libMax"] or (p["usarFechas"] and p["desde"] >= p["hasta"]):
        raise ValueError("Rango de libertad o fechas inválido")
    st = bands(p,adaptive=True)
    history = deque(maxlen=max(p["dcPeriodo"],p["periodoRefuerzo"]))
    channels = deque(maxlen=p["periodoPendiente"]+1)
    last_bar = last_channel = None
    setup = None
    confirmed, age, index = False, 0, -1
    direction = 1 if p["modoOperacion"] == "Donchian LONG" else -1

    def on_bar(bar, position):
        nonlocal last_bar,last_channel,setup,confirmed,age,index
        index += 1
        _,_,trend,_,_,ready = st(bar)
        previous, prior = last_bar,last_channel
        channel = None
        if len(history) >= p["dcPeriodo"]:
            window = list(history)[-p["dcPeriodo"]:]
            high,low = max(b.high for b in window),min(b.low for b in window)
            channel = (high,(high+low)/2,low)
        reinforcement = list(history)[-p["periodoRefuerzo"]:]
        history.append(bar)
        last_bar,last_channel = bar,channel
        channels.append(channel)
        time = date_ms(bar.day)
        close_time = time + (time-date_ms(previous.day) if previous else 0)
        if p["usarFechas"] and close_time >= p["hasta"]:
            setup = None
            return Order("close") if position.side else None
        aligned = trend == direction
        if position.side:
            setup = None
            age += 1
            new_confirmation = not confirmed and aligned
            confirmed = confirmed or aligned
            if (confirmed and not aligned) or (not confirmed and 0 < p["maxSinConfirmar"] <= age):
                return Order("close", clear_protection=True)
            if new_confirmation and not p["dcConservarStop"]:
                return Order("cancel")
            return None
        age,confirmed = 0,False
        if not ready or channel is None or channel[0] <= channel[2] or (p["usarFechas"] and time < p["desde"]):
            setup = None
            return None
        high,mid,low = channel
        close = bar.close
        cross = lambda column, sign: prior is not None and sign*(close-channel[column]) > 0 and sign*(previous.close-prior[column]) <= 0
        trend_filter = p["filtroPendiente"]
        old = channels[0] if len(channels) == channels.maxlen else None
        adverse = old is not None and direction*(high-old[0]) < 0 and direction*(low-old[2]) < 0
        strong = len(reinforcement) == p["periodoRefuerzo"] and (
            close > max(b.high for b in reinforcement) if direction > 0 else close < min(b.low for b in reinforcement))
        filter_ok = trend_filter == "Desactivado" or (old is not None and (not adverse or (trend_filter == "Rebote reforzado" and strong)))
        extreme = low if direction > 0 else high
        if p["dcModo"] == "Ruptura del canal":
            setup = None
            enter = cross(0 if direction > 0 else 2,direction)
        else:
            if cross(1,-direction) and setup is None:
                setup = index,extreme
            if setup is None:
                return None
            elapsed = index-setup[0]
            deadline = p["dcEspera"] + (p["dcExtra"] if p["dcModo"] == "Rebote confirmado" else 0)
            if elapsed > deadline or (p["dcInvalidar"] and direction*(close-setup[1]) < 0) or (p["dcCancelarCentral"] and cross(1,direction)):
                setup = None
                return None
            rebound = previous.close if p["dcRebote"] == "Cierre mejora" else previous.high if direction > 0 else previous.low
            enter = (elapsed >= p["dcEspera"] and low < close < high
                     and (not p["dcMitad"] or direction*(close-mid) <= 0)
                     and (p["dcModo"] == "Espera fija" or direction*(close-rebound) > 0) and filter_ok)
            if elapsed == deadline and not enter:
                setup = None
        if enter:
            setup = None
            tick = p["tick"]
            stop = (floor if direction > 0 else ceil)((extreme-direction*p["dcBuffer"]*tick)/tick)*tick
            need = p["dcUsarStop"] and (not aligned or p["dcConservarStop"])
            if not need or (stop > 0 and direction*(close-stop) > 0):
                confirmed = aligned
                return Order("long" if direction > 0 else "short",fraction=.7,stop=stop if need else None)
        return None
    return on_bar


def visuals(bars,p):
    result = band_visuals(bars,p,True) if p["mostrarST"] else []
    length = p["dcPeriodo"]
    if p["mostrarCanal"]:
        highs = [max(b.high for b in bars[i-length:i]) if i >= length else None for i in range(len(bars))]
        lows = [min(b.low for b in bars[i-length:i]) if i >= length else None for i in range(len(bars))]
        for name,values in [("Donchian superior",highs),("Donchian central",[(a+b)/2 if a is not None else None for a,b in zip(highs,lows)]),
                            ("Donchian inferior",lows)]:
            result.append(dict(name=name,panel="price",values=values))
    return result
