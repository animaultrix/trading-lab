# Ampliación del contrato de estrategias

El motor admite parámetros tipados definidos por el propio módulo, señales incrementales y ejecución avanzada optativa. El registro conserva estrategias JSON, módulos con defaults antiguos y autorización SHA-256. Los ejemplos incrementales son código local revisable y no se habilitan automáticamente.

Histórico expone cinco temporalidades y el modelo corto sintético. Se conserva la caché diaria. Cada solicitud usa un símbolo y una temporalidad por descarga, con archivos diarios en los extremos y archivos mensuales completos dentro del rango. Backtesting y los estudios pueden anteponer hasta 600 velas para calentamiento. Para contener el uso de memoria, cada histórico se limita a 300.000 velas. Los gráficos tienen zoom y desplazamiento y muestran las ejecuciones, las protecciones y las series declaradas.

## Pine

La biblioteca lista los siete originales presentes. Mayer tiene un port de la variante predeterminada long y una comparación automatizada contra el cuaderno local. No hay exportaciones independientes de TradingView en el repositorio para los originales restantes. Siguen como referencias hasta implementar y contrastar cada variante, especialmente ventanas de datos inferiores en CVD, confirmación diferida de pivotes en ZigZag y la lógica de posición de cada script. La entrada CVD Lite solo dispone de un archivo Zone.Identifier.

## Comprobaciones

`python3 -m unittest discover -s engine -t . -v` ejecuta la suite local. `python3 -m engine.check_intervals` comprueba la descarga y relectura offline para los cinco intervalos. `python3 -m engine.smoke_local_api -v` requiere Next.js en localhost y verifica importación, backtest, optimización y exportación. La comparación de regresión se genera con `python3 -m engine engine/pilot.json --offline --out engine/runs/contract-regression`.
