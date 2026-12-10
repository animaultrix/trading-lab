# Auditoría de investigación · Fase 0

## Resumen ejecutivo

Trading Lab ya dispone de simulación histórica, búsqueda por rejilla, walk-forward expansivo, evaluación fija, costes alternativos, formatos exportables y una biblioteca local. Es una base reutilizable. Las brechas principales son la ausencia de procedencia inmutable y registro exhaustivo de ensayos, la exposición previa de los períodos de Mayer, un universo retrospectivo y la falta de inferencia estadística y del contrato de puntuación.

La Fase 0 se cotejó con el [original v1.0](research_protocol_original_v1.md) y su [especificación consolidada](research_protocol_v1.md). La matriz refleja el estado de entrada a Fase 1. Los encabezados del original se cruzan en la tabla de la especificación, incluidos los umbrales, las cuatro notas y seis categorías. La infraestructura añadida después se describe en research_registry_phase1.md.

Se inspeccionaron los archivos versionados y el árbol de trabajo, incluido el código local sin seguimiento. La suite del motor pasó **20 pruebas** con bytecode deshabilitado. Se comprobaron estructura y artefactos existentes sin ejecutar estudios, pruebas de integración que generan experimentos, ni descargas. La equivalencia con TradingView, la verificación visual y el estado del backend Django no se certificaron en esta auditoría.

## Matriz de requisitos

| Requisito | Clasificación | Evidencia y límite |
|---|---|---|
| Ingesta OHLCV UTC, intervalos y volumen agresivo | Implementado y verificado | `engine/data.py` · `Candle`, `parse_archive`, `validate`, `load_history`. Pruebas existentes cubren corte temporal, huecos, OHLCV y delta. La comprobación remota de intervalos no se repitió. |
| Snapshots reproducibles de históricos | Implementado parcialmente | `load_history` registra URL y SHA-256 de ZIP y exige continuidad; manifiestos por rango son reescribibles y el artefacto guardado no fija de forma completa los datos normalizados, sus revisiones y dependencias. |
| Ejecución causal y escenarios | Implementado y verificado | `engine/backtest.py` · `Costs`, `simulate`; `engine/orders.py` · `simulate_orders`. Pruebas de siguiente apertura, short optativo, stops, objetivos, costes y prefijos. El alcance verificado es el simulador local. |
| Reproducción del broker de TradingView | Incompatible con la arquitectura actual | `simulate_orders` usa convención OHLC conservadora y semántica local de fills. La paridad exacta exige datos/eventos y un perfil de ejecución específico, además de referencias externas. Contrastar indicadores y señales por separado sí es viable. |
| Retorno, DD, CAGR, Calmar, PF y operaciones | Implementado parcialmente | `backtest.summarize`, `study.score`, `study.run`. DD al cierre, métricas indefinidas como valores ausentes en varios casos, anualización por tiempo transcurrido y Calmar usado para elegir. Falta política apta para ventanas cortas, estados de evidencia y definición uniforme de exposición. |
| Buy and Hold con mismas ventanas y costes | Implementado y verificado | `simulate(..., baseline=True)`, `workbench.backtest`, `study.run`; los resultados guardados incluyen la referencia con curvas y diferencias de retorno. La entrada de referencia ocurre en la primera apertura. |
| Benchmarks ajustados por exposición y volatilidad | Pendiente de decisión metodológica | La referencia actual no ajusta riesgo ni tiempo invertido. Faltan definición de peso, efectivo, rebalanceo, costes y calibración causal. Véase decisiones D10. |
| Rejilla, criterios y sensibilidad | Implementado parcialmente | `strategies.candidates`, `workbench.plan`, `study.run/select`, `report.heatmaps`. Vecinos que difieren en un parámetro y umbral del 70% son una heurística, no un Basin Score. Falta geometría, volumen, soporte y establecida política de empates. |
| Walk-forward con reoptimización | Implementado parcialmente | `study.run` selecciona con prefijos expansivos, evalúa en el tramo posterior y congela la última selección antes de la prueba final. Falta diseño anidado explícito, purga, embargo y política de continuidad de posiciones. |
| Validación de configuración congelada | Implementado parcialmente | `study.run` admite `selection_mode=fixed` y `fixed_params`; el frontend puede transferir una selección. Falta objeto congelado con identidad, fecha de decisión, política de acceso y evidencia independiente de que no se eligió de nuevo. |
| Separación entre desarrollo, histórico observado, validación y prospectivo | Pendiente | `study.json` conserva fechas, pero no registra la historia de exposición de datos ni impide reutilizar resultados observados para decidir. Una división cronológica no acredita cegamiento. |
| Universo point-in-time y delistings | Incompatible con la arquitectura actual | `workbench.SYMBOLS`, `multiasset.json`, `data.validate` y `study.run` presuponen una lista seleccionada retrospectivamente y cobertura completa por símbolo. Falta resolver elegibilidad y calendarios por fecha y guardar salidas del universo. |
| Registro y versionado de investigaciones | Implementado parcialmente | `workbench.main`, `describe_run`, `package`; `frontend/app/api/lab/route.ts` · `experiment`, identificación UUID, metadatos y SHA-256 de configuración. No hay un historial acumulativo ni identidad integral de código, datos, entorno y decisiones. |
| Manifiesto inmutable y reconstrucción exacta | Pendiente | El hash de configuración es calculado al leer el archivo. El ZIP empaqueta este y otros artefactos, pero no certifica el conjunto mediante manifiesto con hashes de todos sus insumos y resultados. |
| Universo de ensayos y DSR | Pendiente de decisión metodológica | `study.run` escribe filas de pruebas completadas; `workbench.plan` cuenta simulaciones previstas. Ninguno mide oportunidades de selección independientes ni registra ensayos anteriores externos, abortados o descartados. |
| Dependencia, stationary bootstrap, PBO/CSCV y SPA | Pendiente | `study.run` conserva métricas por candidato y curvas de seleccionados, no la matriz de retornos alineados para los candidatos. No se hallaron implementaciones ni resultados de estas pruebas. |
| Cuatro puntuaciones y seis veredictos | Pendiente de decisión metodológica | `study.run` emite filtros booleanos y veredicto heurístico. El original fija S/E/R y pesos globales. La rúbrica I, varias normalizaciones y la precedencia siguen abiertas. |
| Evaluación estándar | Pendiente | `frontend/app/page.tsx` y `ResearchWorkspace.tsx` ofrecen navegación de Histórico, formularios, sondeo, comparación y resultados. No existe un flujo separado de evaluación con protocolo versionado. |
| Estrategias, equivalencia Pine/Python | Implementado parcialmente | `engine/library.py`, `strategies.bundled_pine`, `engine/pine_*.py`, `study.check_mayer`, `docs/pine-ports.md`. Mayer parcial con referencia de cuaderno; Gold, Adaptive y Donchian ejecutables sin reconciliación independiente; otros CVD y ZigZag archivados. CVD Lite solo tiene metadatos. |
| Exportación y consulta | Implementado parcialmente | `workbench.package`, `study.write_csv`, `report.report`, `ResearchWorkspace.Chart/exportCompare`. CSV, JSON, HTML, ZIP y PNG del gráfico. Falta paquete de evidencia reproducible con tensor de retornos, ledger y decisiones estadísticas. |
| Pruebas y automatización | Implementado parcialmente | `engine/test_*.py` pasó 20 casos. `smoke_history.py` y `smoke_local_api.py` están disponibles pero generan experimentos y quedaron fuera de esta fase. Falta suite estadística y prueba de navegador reproducible. |

## Inventario operativo

- Motor Python local y adaptador Next.js en la misma máquina. Django/DRF conserva el endpoint de prueba ficticio `backend/strategies/views.py::FakeBacktestView`; queda fuera del camino real de Histórico.
- Caché local observada de aproximadamente 2,7 MiB y experimentos de 26 MiB. Se encontraron 39 archivos `study.json`, incluidos pilotos y pruebas internas. No equivalen a 39 hipótesis o a 39 ensayos independientes.
- El estudio Pine guardado contiene `study.json`, `results.csv`, `ranking.csv`, `curves.csv`, `mayer_reference.json`, `manifest.json`, `report.html` y `experiment.zip`. Los resultados de la rejilla y la reproducción de Mayer son evidencia del trabajo exploratorio.
- `references/pruebas.ipynb` conserva varias rejillas exploratorias, variantes de regresión y pruebas multiactivo. Registrar como observado lo que figure en celdas, salidas o artefactos. Las celdas presentes sin ejecución demostrada quedan como intención, y lo no recuperable queda como desconocido.
- Los documentos actuales `STRATEGY_FORMAT.md`, `docs/workbench.md`, `docs/research-engine.md`, `docs/strategy-contract.md` y `docs/pine-ports.md` describen capacidades existentes. Los nuevos documentos de Fase 0 complementan ese inventario.

**Fase 1 autorizada:** procedencia, manifiesto y registro de ensayos en modo sombra, conservando las decisiones de ejecución o selección. Quedan fuera las métricas y reglas oficiales futuras.
