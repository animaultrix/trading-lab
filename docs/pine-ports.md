# Estrategias Pine originales

## Registro y alcance

| Original | Estado |
|---|---|
| Supertrend Gold Experimental V2 | Port ejecutable. Fuentes de precio, cuatro medias ATR, restricciones Libre/Original/Memoria y umbral previo/actual. Entradas y reversión long/short. |
| Supertrend Adaptive V1 | Port ejecutable. Centros HL2/SMA/EMA/WMA, cuatro ATR, ER firmado, libertad progresiva/binaria/clásica/libre, entradas iniciales por fecha y reversión. |
| Supertrend Donchian V5 | Port ejecutable. Canal anterior, tres métodos de entrada, filtros, invalidación, confirmación ST, stop y límite temporal, long o short. Tick BTCUSDT predeterminado 0,01 y configurable. |
| Mayer 1MA v3 | Port parcial existente. Pendiente simple long, EMA y regresión con comparación nominal de operaciones y PNL contra el cuaderno local. Faltan la lógica «Original», short y salida limitada por beneficio. |
| CVD Supertrend V4 Experimental | Archivado. Requiere reconstruir el OHLC de CVD a partir de subvelas de 30 minutos, además del estado de rescate y sus órdenes. |
| CVD estructura fractal V15 | Archivado. Requiere OHLC de CVD de subvelas de cinco minutos y confirmación de pivotes con el retraso original. |
| Multi ZigZag Harmonic Strategy | Archivado. Faltan la máquina de cuatro ZigZag, detecciones y deduplicación, bracket relativo al fill y bloqueo tras salida en la misma vela. |
| CVD Supertrend V4 Lite | Solo existe Zone.Identifier. Falta el código fuente. |

Los tres ports Supertrend están registrados de forma explícita como código del repositorio. Sus gráficos muestran bandas y, según el caso, canal, ER o stop. Los selectores visuales originales están declarados, pero la interfaz no reproduce todos los rellenos, etiquetas, paneles de diagnóstico ni su visibilidad condicional. Gold y Adaptive requieren Short simulado. Donchian permite Spot para el modo long.

## Causalidad y ejecución

La lógica lee velas cerradas. Las bandas previas se conservan antes de actualizar la recursión y el canal Donchian omite la vela de señal. Las pruebas comparan órdenes y patrimonio con prefijos truncados. Los pivotes que Pine dibuja hacia atrás deberán conservar la fecha efectiva de detección. El valor dibujado en la vela del pivote no puede emplearse como señal en esa fecha.

Las entradas se resuelven a la apertura siguiente. En Adaptive y Donchian, el cierre forzoso por fecha se emite como orden de mercado siguiente, mientras Pine utiliza cierre inmediato. Si el límite coincide con el final del estudio, la valoración final conserva la posición abierta. El modelo short es sintético. No modela liquidaciones ni financiación. El motor calcula tamaño sobre el efectivo con comisión, reserva y costes comunes. TradingView usa porcentaje de patrimonio, tick y sus propias reglas de fill y margen. El estudio usa 0,15 % de comisión y 5 pb en todos los participantes. Los originales Supertrend declaran 0,05 % y un tick. El contraste con exportaciones de operaciones de TradingView está pendiente para los tres ports.

El CVD de Pine usa una aproximación de volumen por dirección de las subvelas. Una variante por agresor tendría que acumular `2 * taker_buy_volume - volume` en la misma temporalidad inferior. Ambos necesitan los máximos y mínimos de la trayectoria intravela. Un delta de cierre diario, aunque use el dato oficial de Binance, no reproduce las mechas ni puede sustituir el cálculo original.

## Investigación inicial

En Histórico → Investigación, selecciona **Pine originales · BTCUSDT diario**. El estudio es `engine/runs/pine-originales-btc-v1`. Usa históricos reales en caché, prueba final 2024–2025 y selección anterior por Calmar. Incluye configuraciones originales, rejillas compactas, walk-forward, referencias básicas, Buy and Hold y dos escenarios de costes.

Donchian V5 pasó los filtros del estudio con +48,83 % en la prueba final y 16,69 % de drawdown. Gold obtuvo +2,39 % y Adaptive −6,95 %. Buy and Hold obtuvo +105,80 % y 31,91 % de drawdown. Estos resultados describen la versión de Trading Lab con costes comunes y quedan sujetos al contraste con TradingView.
