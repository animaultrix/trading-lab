"""Supertrend Gold Experimental V2: source strategies/super trend raro.pine."""
from .pine_trend import bands, band_visuals, boolean, choice, decimal, integer, order_for

STRATEGY = dict(
    id="pine_gold", version="1.0.0", name="Supertrend Gold Experimental V2",
    description="Port de las bandas y cambios de tendencia del Pine original. Requiere short simulado.",
    source="super trend raro.pine", requires_short=True,
    parameters=dict(
        periodo=integer(5, grid=(3,5,8)), multiplicador=decimal(2.2,0,.1,(1.8,2.2,2.6)),
        metodo=choice("Maximos y minimos","Extremos del cierre","Extremos HL2","Media del precio","HL2 original"),
        metodoATR=choice("RMA","SMA","EMA","WMA"), restriccion=choice("Libre","Original","Memoria limitada"),
        memoria=integer(3), nivelSenal=choice("Vela anterior","Vela actual"),
        mostrarSenales=boolean(True), mostrarRelleno=boolean(True), mostrarOriginal=boolean(False),
    ))


def create_advanced(params):
    step = bands(params, adaptive=False)
    def on_bar(bar, position):
        return order_for(step(bar)[3],position)
    return on_bar


def visuals(bars, params):
    return band_visuals(bars, params, False)
