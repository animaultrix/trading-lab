# Estrategias de Trading Lab

## Importación declarativa en Histórico → Estrategias

Carga `engine/examples/sma_declarative.json` y pulsa **Validar e importar JSON**. Una versión está identificada por `id@version` y no se sobrescribe. La estrategia aparecerá en el selector de Backtesting, Optimización e Investigación.

```json
{
  "id": "sma_laboratorio",
  "version": "1.0.0",
  "name": "SMA de laboratorio",
  "description": "Entra por encima de la media simple y sale por debajo.",
  "rule": "close_above_sma",
  "defaults": {"length": 100}
}
```

Reglas admitidas: `close_above_sma` con `length`, y `sma_above_sma` con `fast` y `slow`. Los valores son enteros entre 2 y 400, con `fast < slow`. Ambas reglas incluyen el cierre actual, emiten entrada al superar la referencia, salida por debajo y mantienen en igualdad. El calentamiento termina al completar la ventana más larga. Solo se admiten las propiedades mostradas. No se aceptan expresiones ni código en el JSON.

## Módulos Python locales

Revisa el código completo y sus dependencias antes de autorizar un módulo. El proceso de Python tiene los permisos del usuario local. Esta autorización no constituye un aislamiento. La interfaz web solo importa JSON declarativo o archiva texto Pine.

Cada módulo exporta `STRATEGY` y uno de los callbacks descritos aquí. Declara `id`, `name`, `version`, `description` y `parameters` o `defaults`. Opcionalmente incluye `warmup`, `indicators`, `extra_data` y `optimization` como metadatos. La estrategia calcula su propio calentamiento. El motor entrega OHLCV y volumen agresivo de Binance Spot.

`history` es una tupla causal de velas inmutables con `day`, `open`, `high`, `low`, `close` y `volume`. Retorna `None` si falta historial, `1` para entrar, `-1` para salir y `0` para mantener. Opcionalmente, `visuals(bars, params)` devuelve un diccionario de nombre a serie numérica alineada, con `None` para puntos ausentes. Las series son de presentación. Los ejemplos completos están en `engine/examples/sma_local.py` y `engine/examples/channel_local.py`.

Desde la raíz, calcula `sha256sum engine/examples/sma_local.py` y autoriza el hash revisado:

```bash
python3 -m engine.approve_strategy engine/examples/sma_local.py sma_local@1.0.0 --sha256 HASH_REVISADO
cd frontend
TRADING_LAB_TRUSTED_PYTHON=1 npm run dev -- --hostname 127.0.0.1
```

Las versiones autorizadas conservan una copia del módulo. El cargador comprueba el SHA-256 antes de importar. Una revisión de lógica requiere crear una versión nueva. Usa prefijos causales y evita estado global mutable. No importes bibliotecas o archivos locales ajenos a la versión si necesitas reproducibilidad exacta.

## Parámetros arbitrarios e indicadores incrementales

Los módulos nuevos pueden declarar `parameters` en lugar de `defaults`. Cada clave es un identificador elegido por el autor. Los campos obligatorios son `type` y `default`. Agrega `name`, `description`, `min`, `max`, `step`, `options` u `optimization` según corresponda. Los tipos son `integer`, `decimal`, `boolean` y `choice`. Las opciones son cadenas únicas y la rejilla se declara como lista de valores del tipo correspondiente. El incremento numérico se mide desde el mínimo, o desde cero si no hay mínimo. En el formulario de optimización se pueden usar listas separadas por coma o rangos numéricos `mín:máx:paso`. Las estrategias con `defaults` conservan el esquema anterior.

`create(params)` crea un callback privado por cálculo. El motor lo invoca como `on_bar(bar)`, de la más antigua a la más reciente. Devuelve las mismas señales que `signals(history, params)`. Usa ventanas acotadas y acumuladores para calcular cada valor una vez. Los estudios reutilizan señales simples para una misma combinación y prefijo temporal. Los callbacks avanzados se reinician en cada simulación porque dependen de sus ejecuciones. `engine/examples/sma_incremental.py` implementa una SMA incremental.

## Órdenes avanzadas

Exporta `create_advanced(params)` con un callback `on_bar(bar, position)`. El estado al cierre es inmutable e incluye `side` (0, 1, −1), `quantity` positiva, `entry`, `equity`, `stop`, `target`, `trailing` y `active_orders`. Durante el calentamiento el callback recibe un estado plano y sus órdenes se descartan.

- `Order("long", fraction=.5)` invierte hasta la mitad del efectivo disponible. `short` abre un corto sintético y requiere `short_sim`.
- `Order("close", fraction=.5)` liquida la mitad. Cada cierre parcial cuenta como una operación realizada. `reverse` liquida la posición y abre la contraria en la misma apertura, cobrando costes en ambas ejecuciones.
- `stop` y `target` son precios absolutos. `Order("protect", stop=..., target=...)` reemplaza la protección desde la vela siguiente. `None` elimina el nivel.
- `trailing=.05` actualiza el stop desde los cierres confirmados y solo lo mueve a favor. `Order("cancel")` cancela las protecciones pendientes. Las órdenes de mercado vencen tras la siguiente apertura y no permanecen pendientes hasta otro cierre.

Primero se resuelven niveles cruzados al abrir, después la orden de mercado y por último los niveles intravela. Cuando stop y objetivo son alcanzables sin orden observable, gana el stop. Un hueco adverso de stop se ejecuta al precio de apertura antes de costes. El objetivo se valora al nivel indicado, sin mejora por hueco favorable. El deslizamiento se aplica a todas las ejecuciones, incluidos objetivos. Las protecciones nuevas de una entrada pueden activarse en esa vela. Las actualizaciones al cierre no se aplican retroactivamente.

El modelo corto es sintético sobre velas Spot, limitado por el tamaño disponible al abrir. No modela préstamos, financiación, liquidaciones ni garantías de un exchange. El resultado puede registrar patrimonio negativo. La ruta spot anterior sigue disponible.

## Visuales y volumen

`visuals(bars, params)` admite el diccionario antiguo o una lista de series con `name`, `panel` (`price` o `separate`), `values` alineados, y opcionalmente `group`, `style` (`line`, `points`, `histogram`) y `color`. Usa un grupo por escala. Define estados o señales como series de puntos; el motor añade las ejecuciones y los niveles de protección de las estrategias avanzadas.

`bar.taker_buy_volume` es el volumen comprador agresivo en activo base cuando existe. `bar.volume_delta` calcula `2 * taker_buy_volume - volume`. Devuelve `None` cuando falta el campo. El CVD de ejemplo acumula desde el comienzo de los datos cargados; no reconstruye operaciones intravela. `engine/examples/delta_protected.py` combina parámetros de los cuatro tipos, stops, objetivos, CVD e histogramas. Las temporalidades admitidas son 1d, 4h, 1h, 15m y 5m. El formato diario conserva fechas y caché anteriores; las velas intradía usan timestamps UTC.

## Ejecución y referencias

El motor mantiene una posición como máximo. Ejecuta las señales a la siguiente apertura y aplica tamaño, reserva, comisión y deslizamiento. Una señal en la última vela no produce una ejecución fuera de la ventana.

Pine se archiva como referencia de texto. Para ejecutarlo se necesita un port específico y contrastar sus resultados con la fuente original.
