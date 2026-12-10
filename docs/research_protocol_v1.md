# Trading Lab · Especificación consolidada v1.0

## Fuente y alcance

[Original íntegro](research_protocol_original_v1.md), versión 1.0, SHA-256 `d33a57e6849d158cec9e9e112fc7db9cf01695b6bbefa71d9d195af0b23afbf0`. Los requisitos originales se leen por encabezados, descritos abajo. Esta consolidación conserva sus umbrales y distingue las decisiones aprobadas de las propuestas de implementación. El original contiene referencias de su sesión de investigación que aquí se preservan literalmente.

## Requisitos originales y decisiones aprobadas

| Bloque del original | Regla y conciliación |
|---|---|
| Datos / universo / CVD | Binance Spot primaria. Kraken es contraste público prioritario futuro. PIT anual a 1 de enero, solo información anterior, antigüedad 365 días, cobertura ≥99%, top 20 por mediana de volumen quote de 90 días, sensibilidad top 10/30, exclusiones y mantenimiento de delistings hasta salida ejecutable. Cobertura no comprobada no acredita PIT (D04). N efectivo de activos es diagnóstico espectral. CVD neto = 2 × volumen comprador agresivo − total. Extremos requieren trayectoria ordenada. CVD multiexchange aplazado. |
| Registro / estados | Manifiesto previo, registro acumulativo por familia y una configuración general por versión. DEVELOPMENT, OBSERVED, SEALED, VALIDATION_OPENED y PROSPECTIVE. Un holdout abierto se retira como ciego para versiones derivadas. BTC, ETH, BNB, SOL, AVAX y ADA previamente examinados se consideran OBSERVED en los rangos acreditados. Recuperar ensayos sin imputar cero a los desconocidos (D03/D05). |
| Walk-forward / regímenes | Diario 3 años train, 1 año outer OOS y paso de 1 año; episodios con menos de 4 años útiles tras warmup no apoyan el grado máximo. Intradía futuro 12/3/3 meses. Separar configuración fija y política móvil con continuidad explícita (D02). Causalidad y warmup ordinarios; purga y embargo por horizonte cuando existan etiquetas solapadas. Bull/Bear usan precio BTC vs SMA200 y signo de pendiente de 20 barras; volatilidad de 60 días vs mediana de 730 días previos. Regímenes diagnósticos. |
| Búsqueda / Basin | Rejilla ≤2.000 según dimensionalidad y topología, random/Sobol inicial 500 por encima, Bayesiana opcional; presupuesto y semilla sellados. Extensión única ≤50% si el máximo está en borde con gradiente favorable o menos del 10% es evaluable. C_j es mediana de Calmar OOS de desarrollo con igual peso por activo y ventanas dentro de activo. B_j es mediana de C_j y los C_k vecinos. Cobertura vecinal ≥60%; ≥70% de vecinos disponibles deben tener Calmar positivo y ≥70% de C_j si C_j>0. Orden: técnica, B_j, menor MDD, menor turnover, complejidad/distancia a default. D13 pendiente en los detalles de aplicación. |
| Inferencia | Frecuencia primaria diaria, remuestreo pareado y sincronizado entre activos, candidatos y referencias (D07). Stationary bootstrap 5.000 réplicas, Politis–White, sensibilidad 0,5×/2× y P(ΔCalmar>0) ≥0,95 frente al benchmark ajustado para máximo grado. DSR central ≥0,95 con N efectivo por clusters y 0,5×/2×; registrar incertidumbre (D06). PBO/CSCV diagnóstico sin umbral automático. SPA complementario con ≥20 variantes comparables y p<0,05; Reality Check no rutinario y PSR informativo (D08a–c). |
| Benchmarks / ejecución | Cash, B&H, B&H ajustado por exposición y volatilidad, SMA200, SMA50/200, pasivo PIT y aleatorio diagnóstico. Pesos ajustados congelados en test: media de exposición absoluta en train; min(1, σ estrategia / σ B&H en train) (D10). Condiciones iniciales aprobadas: 10.000 USDT, comisión 0,15% por ejecución, slippage 0,05%, posición 99%, cierre → siguiente apertura, diario primero. |
| Métricas | R = E_T/E_0−1, CAGR = (E_T/E_0)^(365,2425/D)−1, DD desde máximo y Calmar = CAGR/MDD con MDD>0 y ≥365 días (D01). Distinguir curvas reiniciadas y continuas. Ulcer RMS de DD, Sharpe descriptivo anualizado √365, Sortino MAR=0, PF bruto, expectancy neta normalizada, exposición absoluta, turnover, duración censurada y ES95 diario. Estados de validez separados (D11). |
| Equivalencia | Técnica no compensable. Contraste externo con ≥20 señales/ejecuciones o todas si hay menos. Timestamp, lado, precio, cantidad y razón de salida. Tolerancia relativa indicadora 1e−8 para fórmulas idénticas y un tick cuando solo difiere redondeo. Una divergencia inexplicada de lado o fecha invalida. Aplicar por capas (D14). |

## Puntuaciones y cierre

- **S = 35D + 30B + 20T + 15W**. DSR continuo de 0,50 a 0,95; B es probabilidad bootstrap reescalada en ese intervalo; T=min(1,años OOS/3); W proporción de folds externos con Calmar positivo. PBO se informa aparte.
- **E = 40C + 25G + 25D + 10Q**. Fracciones ponderadas de episodios donde el candidato supera el Calmar, CAGR, reduce MDD ≥20% relativo y mejora ES95 respectivamente, contra B&H risk-matched. La Q de esta fórmula es el componente de cola.
- **R = 30P + 25A + 20M + 15K + 10X**. Parametría, activos PIT, regímenes, costes 2× y contraste externo. X=0,5 mientras no exista validación multiexchange.
- **I**. Margen frente a costes, turnover/liquidez, datos especiales y complejidad de ejecución. La fuente no fija subpesos ni escalas.
- **Q global = 0,30S + 0,30E + 0,30R + 0,10I**. Sensibilidad con ±10 puntos redistribuidos entre S/E/R; alerta si cambia dos categorías o más.

Puertas máximas acumulativas: técnica, causalidad, datos, port, congelación, ≥3 años OOS equivalentes, ≥20 cierres OOS, DSR, bootstrap, ventaja mediana con costes 2× y región no aislada. PF y expectancy con <20 cierres se identifican como insuficientes. Candidata robusta exige además Q≥75 y S/E/R≥65 cada uno. Prometedora exige técnica PASS, Q≥60 y evidencia faltante. Especializada exige evidencia en subconjunto predefinido; Frágil falla estabilidad, costes o generalización pese a buen centro; Descartada si Q<45, mediana desfavorable o dominancia simple consistente; No evaluable con fallo técnico, datos insuficientes o ejecución no verificable. Un solo veredicto; conservar cierre UTC y artefactos sellados. Evidencia prospectiva separada para cualquier futura decisión operativa.

## Pendientes y aplicación

Ver [decisiones abiertas](research_protocol_open_decisions.md) para D09/D12/D13 y discrepancias textuales. Por ejemplo, bootstrap define diferencia de medianas, no mediana de diferencias. El N efectivo espectral del original se aplica a activos; para ensayos el original exige clusters, cuyo algoritmo queda pendiente. Los componentes ausentes y la semántica de precedencia no se activan como criterios oficiales.

**Implementación Fase 1:** ledger SQLite y objetos verificables en modo sombra, sin usar la procedencia como entrada de la selección actual. La auditoría y el plan son documentos separados. No ejecutar el ejemplo de 1.050 configuraciones de Mayer en esta fase.
