# Motor de investigación de Trading Lab

Ejecutar desde la raíz del repositorio en WSL. Python 3.10+ y biblioteca estándar.

```bash
python3 -m unittest discover -s engine -t . -v
python3 -m engine engine/pilot.json --out engine/runs/piloto
python3 -m engine engine/pilot.json --offline --out engine/runs/piloto-repetido
python3 -m engine engine/multiasset.json --out engine/runs/multiactivo
```

Abrir `report.html` dentro del directorio de salida. `results.csv` contiene métricas por configuración, activo, ventana y escenario. `curves.csv` contiene patrimonio y drawdown diario de las configuraciones finales. `ranking.csv` ordena por Calmar de entrenamiento. El informe enlaza la configuración aplicada y la verificación de Mayer. Las fechas finales en JSON y CSV son exclusivas. Para una prueba individual, dejar una sola estrategia con un objeto vacío en `strategies`. Buy and Hold se incluye siempre.

## Datos y ejecución

- Velas públicas de [Binance Spot](https://github.com/binance/binance-public-data/). El motor descarga archivos mensuales y completa los huecos con archivos diarios. Verifica SHA-256 al descargar, guarda ZIP y manifiestos de procedencia en `engine/data`, normaliza timestamps y valida fechas y OHLCV. `--offline` exige una caché completa.
- Simulación spot long en moneda cotizada, con 10.000 de partida, 0,15 % de comisión por lado, 5 puntos básicos de deslizamiento y 1 % de reserva inicial por entrada en el piloto. La señal se observa al cierre y se materializa en la apertura siguiente. Buy and Hold entra en la primera apertura y aplica las mismas reglas de costes y reserva.
- Reinversión del efectivo acumulado. En la comparación común, el tamaño se determina al ejecutar con el precio de apertura y los costes. Cada ventana empieza en efectivo. El patrimonio incluye posiciones abiertas valoradas al cierre diario, con drawdown desde su máximo acumulado incluido el capital inicial.
- SMA de precio, cruce SMA, Donchian con canales previos de 55/20 y confirmación al cierre, y Supertrend con ATR de Wilder de 10 velas y factor 3. Son definiciones de laboratorio con pruebas de causalidad y comportamiento. No se hallaron exportaciones externas para contrastar sus resultados agregados.

## Mayer y estrategias originales

`strategies/Mayer_1_Media_Visual_v3.pine` y `references/pruebas.ipynb` fijan el caso de referencia. Se reproduce la pendiente simple con parámetros 200/40/20/10, solo long, salida a mercado y sin filtro de beneficio. La comprobación de referencia usa tamaño calculado al cierre, tick de 0,01 y paso de 0,00001. Al 7 de diciembre de 2026 se reprodujeron +1.748,94 % y 26 cierres desde junio de 2018, y +260,62 % y 12 cierres desde enero de 2023, además de fecha, precio y cantidad de la primera orden de cada prueba. Esta comprobación reproduce el cuaderno, cuyos resultados guardados son la referencia disponible. No hay un export independiente de TradingView para confirmar equivalencia con su emulador.

El caso de referencia requiere su rango histórico fijo incluso si el estudio solicita otro intervalo. Un resultado distinto bloquea la búsqueda de parámetros de Mayer. El estudio común usa las mismas condiciones para todas las estrategias, por lo que su PNL difiere del resultado de reproducción. Quedan fuera los modos de Mayer alternativos, las órdenes límite de beneficio y el resto de Pine de `strategies/`. Cada port futuro precisa condiciones de ejecución y resultados contrastables.

## Selección y resultados

Se usan configuraciones predeterminadas y rejillas pequeñas. Se selecciona por Calmar y un mínimo de operaciones cerradas, usando la mediana de Calmar entre activos cuando hay varios. El walk-forward expande el entrenamiento y evalúa cada selección en la ventana posterior. El estudio congela todas las selecciones antes de la muestra final. La reproducción fija de Mayer comprueba el port, no el rendimiento de parámetros alternativos. El tramo final ya observado en este piloto no debe volver a usarse como prueba ciega de futuras reglas.

Los filtros documentados en el ranking consideran sensibilidad de vecinos que difieren en un parámetro, resultados walk-forward, número de operaciones, comportamiento final y costes alternativos. Los cortes de sensibilidad y frecuencia de ventanas positivas son heurísticos. El estudio no estima significación estadística y el universo común es retrospectivo. El motor calcula drawdown al cierre diario y no simula excursiones intradía, liquidez o impacto. Profit Factor queda vacío cuando no hay pérdidas cerradas.

La interfaz existente incorpora la navegación de Histórico. La ejecución y lectura de resultados se hacen desde la terminal y el HTML local.

## Primera ejecución

- `engine/runs/btc-pilot/report.html`: muestra final BTCUSDT de enero de 2024 a diciembre de 2025. Buy and Hold obtuvo +105,80 % y 31,91 % de drawdown. El cruce SMA 20/120 pasó los filtros con +81,76 % y 31,54 % de drawdown. Mayer original obtuvo +72,84 % y 29,94 % de drawdown, con sensibilidad a los parámetros vecinos.
- `engine/runs/multiactivo/report.html`: seis activos y configuración común por estrategia. En la muestra final de 2025, ninguna estrategia pasó todos los filtros. Mayer obtuvo una mediana de +4,94 % y Buy and Hold, −22,49 %. Los períodos difieren del piloto BTC, por lo que ambos estudios responden a preguntas distintas.
- Seis pruebas unitarias, piloto repetido con `--offline`, ESLint y TypeScript sin errores.
