# Fase 1 · Registro sombra y procedencia

`engine/provenance.py` implementa un registro SQLite local y un almacén de objetos por SHA-256. `engine/research_registry.py` permite recuperar legado, enumerar ejecuciones, consultar eventos, verificar manifiestos y registrar exposición. No requiere nuevos servicios ni dependencias. Por defecto, los datos quedan en `engine/research_registry/`, excluido de Git. `TRADING_LAB_LEDGER` permite usar otra ubicación.

## Esquema y ciclo

La tabla `events` guarda `seq`, `key` única, `execution`, `kind`, `at_utc` y `payload` JSON. Los triggers impiden UPDATE y DELETE normales. Candidatos, simulaciones y decisiones son eventos distintos. El candidato combina estrategia/versionado y parámetros; la configuración usa JSON canónico con espacio de nombres; la campaña tiene identidad derivada del plan; la ejecución recibe UUID nuevo y podrá declarar `retry_of` para otra ejecución terminada con la misma configuración. Las decisiones identifican selección, fecha, alcance, número de alternativas y etapa. Un benchmark, escenario y fold pueden producir ejecuciones sin crear un candidato nuevo. El campo `opportunity` identifica una decisión competitiva observada, no un ensayo independiente.

La CLI y Workbench registran intención antes de simular, snapshots de entradas tras cargar datos y manifiesto de resultado al terminar. Los objetos incluyen original del protocolo, configuración solicitada, código Python del motor, Pine de referencia, archivos de las estrategias registradas seleccionadas, ZIP leídos, OHLCV normalizado, cobertura y artefactos generados. Los binarios quedan fuera de Git. El manifiesto incluye plataforma, versión de Python, UTC y semillas declaradas. Su publicación en el registro ocurre después de escribir y verificar sus objetos mediante un enlace atómico. La exposición admite los cinco estados mediante CLI; el uso real por los flujos anteriores se registra como OBSERVED. En modo sombra los estados documentan eventos y no bloquean acceso.

La cancelación SIGTERM o la interrupción de teclado produce `aborted`. Una excepción registrada produce `failed`. Un SIGKILL, caída del sistema o interrupción anterior al arranque del proceso puede dejar una ejecución sin cierre o sin evento; no se infiere automáticamente su estado. Los reintentos enlazados requieren indicar `retry_of` explícitamente. Este registro local no acredita quién leyó por fuera del programa. La protección de SQLite y hashes no sustituye un anclaje externo; quien controla todos los archivos puede modificar o sustituir el registro completo.

## Inventario inicial de Mayer

Se importaron 21 investigaciones/backtests persistidos con 908 filas Mayer, 135 apariciones de configuraciones distintas por experimento y 18 configuraciones únicas entre esos archivos. Se conservaron solicitudes, CSV, JSON, informes y ZIP hallados dentro de esos directorios mediante copias por contenido. El cuaderno archivado tiene ocho celdas de código, con totales explícitos de 168, 480, 120 y 72 ejecuciones en las celdas 5, 7, 8 y 9. Son recuentos declarados de ejecuciones, no hipótesis independientes; no se suman al CSV como universo efectivo de ensayos. Los barridos completos no se reconstruyen a partir de rankings truncados. Los ensayos externos, abortados o sin evidencias recuperables quedan con cantidad desconocida.

Las ventanas observadas se registran por fila y por backtest. El cuaderno acredita también la evaluación 2023–Actual con FIN compartido hasta 2026-12-07 inclusivo en BTC, ETH, BNB, SOL, AVAX y ADA. Se conserva la incertidumbre del inicio efectivo de la ventana «Histórico» por símbolo y las pruebas ajenas al repositorio. La reproducción guardada de Mayer es contraste técnico, no validación económica independiente.

## Uso y ejemplo

```bash
python3 -m engine.research_registry recover
python3 -m engine.research_registry runs
python3 -m engine.research_registry events 117d03195b9e438683e4a50dd0090892
python3 -m engine.research_registry verify 2a37c0d7e20e30be1b3a75a1eb12079487262277b6487c4a1a62c3e473f99eef
python3 -m unittest discover -s engine -t . -v
```

El ejemplo verificado corresponde a un backtest SMA con BTCUSDT en caché, efectuado en un directorio de resultados temporal. El registro y el manifiesto persisten. La prueba `python3 -m engine.phase1_smoke` permite repetir la comprobación con el mismo alcance y nuevos identificadores. La regresión automatizada compara byte a byte las salidas de un estudio SMA con y sin instrumentación usando velas de prueba.

## Próximo paso propuesto

Fase 2: acordar contrato versionado de retornos y benchmarks, empezando con fixtures de exposición, volatilidad estimada en entrenamiento, DD y períodos insuficientes. Resolver ventanas y referencia primaria de riesgo antes de generar la primera métrica oficial. En paralelo, acordar cómo capturar dependencias transitivas de estrategias externas y certificar cobertura sin interpretar la exposición local como cegamiento.
