"""Supertrend Adaptive V1: source strategies/Supertrend_Adaptive_V1.txt."""
from datetime import datetime, timezone

from .orders import Order
from .pine_trend import bands, band_visuals, boolean, choice, decimal, integer, order_for


def stamp(year):
    return int(datetime(year,1,1,tzinfo=timezone.utc).timestamp()*1000)


PARAMETERS = dict(
    periodo=integer(5, grid=(3,5,8)), mult=decimal(1.9,.1,.1,(1.5,1.9,2.3)),
    fuente=choice("Media del precio (SMA)","HL2 original","EMA de HL2","WMA de HL2"),
    metodoATR=choice("RMA","SMA","EMA","WMA"), modo=choice("ER progresivo","Libre (V2)","Clasico","ER binario"),
    periodoER=integer(10,grid=(5,10,20)), umbralER=decimal(.60,.01,.05,high=1) | {"step_base":0},
    libMin=decimal(0,0,.05,high=1), libMax=decimal(1,0,.05,high=1),
    usarFechas=boolean(False), desde=integer(stamp(2017),0), hasta=integer(stamp(2099),0),
    entradaInicial=boolean(False), mostrarLibre=boolean(False), mostrarSenales=boolean(True),
    mostrarRelleno=boolean(True), mostrarEstado=boolean(False), mostrarTabla=boolean(True),
)

STRATEGY = dict(id="pine_adaptive", version="1.0.0", name="Supertrend Adaptive V1",
                description="Bandas recursivas con ER direccional. Requiere short simulado.",
                source="Supertrend_Adaptive_V1.txt", requires_short=True, parameters=PARAMETERS)


def date_ms(day):
    if not isinstance(day, datetime):
        day = datetime(day.year,day.month,day.day,tzinfo=timezone.utc)
    return int(day.timestamp()*1000)


def create_advanced(params):
    if params["libMin"] > params["libMax"] or (params["usarFechas"] and params["desde"] >= params["hasta"]):
        raise ValueError("Rango de libertad o fechas inválido")
    step = bands(params, adaptive=True)
    prior_ready_in_window = False
    previous_time = None
    def on_bar(bar, position):
        nonlocal prior_ready_in_window, previous_time
        _, _, trend, event, _, ready = step(bar)
        time = date_ms(bar.day)
        close = time + (time-previous_time if previous_time is not None else 0)
        previous_time = time
        if params["usarFechas"]:
            permitted = time >= params["desde"] and close < params["hasta"]
            initial = permitted and ready and not prior_ready_in_window
            prior_ready_in_window = permitted and ready
            if time >= params["hasta"] or close >= params["hasta"]:
                return Order("close") if position.side else None
            if not permitted:
                return None
            if params["entradaInicial"] and initial:
                event = trend
        return order_for(event,position)
    return on_bar


def visuals(bars, params):
    return band_visuals(bars, params, True)
