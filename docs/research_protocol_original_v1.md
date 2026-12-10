# Trading Lab — Protocolo definitivo de investigación y validación de estrategias v1.0

## Conclusión ejecutiva

La investigación confirma que la dirección de Trading Lab es correcta, pero también que el protocolo preliminar que habíamos planteado todavía podía producir una falsa sensación de certeza. El problema central no es ejecutar pocos backtests: es **reutilizar los mismos datos, activos y decisiones muchas veces hasta encontrar algo convincente**. La literatura de Arnott, Harvey y Markowitz, Bailey y López de Prado, White, Hansen, Harvey/Liu/Zhu y Lo converge en que la selección repetida, las pruebas múltiples, la dependencia temporal y la escasez efectiva de observaciones son problemas centrales de la investigación cuantitativa. citeturn390639search8turn390639search3turn390639search4turn432660search49turn432660search1

Por tanto, **no recomiendo definir “validada” como “hemos probado 1.050 configuraciones en 16 monedas y la mejor funciona”**. Eso describe una exploración exhaustiva, pero no una validación. Cuantas más variantes se prueban, mayor es la probabilidad de descubrir una configuración históricamente excepcional por selección. El Deflated Sharpe Ratio se diseñó precisamente para corregir parte de esa inflación por múltiples pruebas y no normalidad; PBO/CSCV aborda el riesgo de que la configuración ganadora dentro de muestra decepcione fuera de muestra. citeturn390639search3turn390639search4turn390639search9

El protocolo v1.0 propuesto queda dividido en **dos fases históricas y una fase prospectiva separada**. En desarrollo se explora y se elige exactamente una configuración general. En validación histórica esa configuración queda congelada y se somete a datos que no intervinieron en su elección, benchmarks, costes, dependencia, múltiples pruebas y pruebas de robustez. Finalmente, si algún día se plantea dinero real, se exige una etapa prospectiva/paper con datos posteriores a la congelación. La investigación histórica puede cerrarse definitivamente sin esperar esa tercera etapa; lo que no puede hacer es convertir un backtest en una certificación de rendimiento futuro. Esta distinción es una decisión específica de Trading Lab respaldada por la preocupación metodológica general sobre reutilización de datos y selección señalada por la literatura. citeturn390639search8turn432660search53

Para **Mayer**, BTC, ETH, BNB, SOL, AVAX y ADA y los períodos ya examinados deben etiquetarse como `OBSERVED`, no como prueba ciega. Los resultados que ya posee Trading Lab muestran precisamente que esos seis activos y diversas ventanas se han utilizado anteriormente para selección y evaluación. fileciteturn0file1 Esta condición debe incorporarse al registro de investigación: no se “recupera” independencia estadística volviendo a ejecutar un período conocido.

La rejilla propuesta de 1.050 configuraciones de Mayer **no tiene que descartarse**. Al ser un espacio discreto, de cuatro dimensiones y computacionalmente manejable, resulta razonable como mapa completo de desarrollo si se congela antes de ejecutarse. Lo que cambia es su interpretación: las 1.050 configuraciones forman una sola campaña de búsqueda, todas cuentan para el control de selección múltiple y ninguna de ellas puede elegirse mirando posteriormente la validación. Además, las exploraciones anteriores de Mayer deben registrarse, en la medida en que puedan reconstruirse, como parte del historial de investigación en lugar de fingir que la nueva rejilla constituye el primer intento. El principio de registrar el historial de pruebas es coherente con la literatura sobre data snooping y multiple testing. citeturn432660search3turn432660search49turn390639search3

La recomendación final es **no sustituir todos los resultados por una sola nota de 0 a 100**. Trading Lab debe producir cuatro puntuaciones separadas —Evidencia, Valor económico, Robustez y Operabilidad— y una nota agregada secundaria. La validez técnica será una puerta PASS/FAIL no compensable. Así una estrategia no puede obtener 90/100 porque gana mucho dinero si su port Pine no es causal o si carece de evidencia suficiente. Esta estructura es una decisión de diseño del proyecto; no existe en la literatura una ponderación universal que convierta rendimiento histórico en una probabilidad de éxito futuro.

El documento adjunto pedía precisamente dejar cerradas de antemano la metodología, las fuentes, la optimización, la estadística, los benchmarks, la puntuación y el criterio de finalización; el protocolo siguiente convierte esos requisitos en reglas implementables sin que Codex tenga que improvisarlas. fileciteturn0file0

## Evidencia académica y consecuencias para Trading Lab

Arnott, Harvey y Markowitz subrayan una limitación fundamental: en finanzas hay muchos menos datos independientes de los que la apariencia de grandes bases históricas puede sugerir, especialmente para horizontes largos, y los procedimientos cuantitativos son vulnerables a selección y sobreajuste. Esto es especialmente relevante para una estrategia diaria que quizá realiza pocas operaciones por año: miles de velas o decenas de miles de backtests no equivalen a miles de experimentos independientes. citeturn390639search8

Bailey, Borwein, López de Prado y Zhu definen PBO como la probabilidad de que la configuración seleccionada como óptima dentro de muestra termine por debajo de la mediana de las configuraciones fuera de muestra; CSCV intenta estimarla reutilizando simétricamente particiones de la serie de resultados. PBO es útil como diagnóstico del proceso de selección, no como prueba mágica de que una estrategia tiene alpha. El propio marco analiza también degradación fuera de muestra, probabilidad de pérdida y dominancia frente a una elección aleatoria. citeturn390639search4turn390639search9

El Deflated Sharpe Ratio de Bailey y López de Prado aborda otro aspecto: un Sharpe observado resulta más impresionante cuanto menos intentos se han realizado para encontrarlo. DSR ajusta el umbral de referencia en función del número efectivo de ensayos y además incorpora asimetría y curtosis. Para Trading Lab esto implica que el contador relevante no es únicamente “1.050 configuraciones actuales”; incluye la historia de búsqueda relacionada con esa familia de estrategia y debe descontar la fuerte correlación entre variantes casi idénticas al estimar el número **efectivo** de ensayos. citeturn390639search3

El Probabilistic Sharpe Ratio puede expresarse, en la notación habitual de Bailey y López de Prado, como:

\[
PSR(SR^*)=
\Phi\left[
\frac{(\widehat{SR}-SR^*)\sqrt{T-1}}
{\sqrt{1-\gamma_3\widehat{SR}+
\frac{\gamma_4-1}{4}\widehat{SR}^{2}}}
\right]
\]

donde \(T\) es el número de observaciones, \(\gamma_3\) la asimetría y \(\gamma_4\) la curtosis no excedente. DSR sustituye \(SR^*\) por un umbral que refleja el mejor Sharpe esperable bajo múltiples ensayos. citeturn390639search3

Andrew Lo demostró que la distribución y la anualización del Sharpe cambian cuando las rentabilidades presentan autocorrelación; por tanto, multiplicar automáticamente un Sharpe diario por \(\sqrt{365}\) y tratarlo como estadísticamente comparable puede ser engañoso en estrategias con dependencia temporal. Trading Lab puede conservar el Sharpe anualizado convencional como métrica descriptiva, pero la inferencia debe utilizar la serie nativa y procedimientos que respeten su dependencia. citeturn432660search1

Harvey, Liu y Zhu muestran, en un contexto de factores financieros, que el umbral tradicional de significación pierde credibilidad cuando se han ensayado muchas hipótesis. Su famoso endurecimiento del umbral de \(t\) pertenece a su contexto concreto y **no debe convertirse en una regla universal de “t>3” para Trading Lab**; la enseñanza transferible es que el historial completo de investigación importa y que las pruebas múltiples deben formar parte de la inferencia. citeturn432660search49turn432660search53

White construyó el Reality Check para preguntar si la mejor regla encontrada tras una búsqueda realmente supera a un benchmark una vez considerado el data snooping. Hansen desarrolló después el test de Superior Predictive Ability, que utiliza estadísticos studentizados y una distribución nula dependiente de la muestra; su prueba es más potente y menos sensible a que el conjunto incluya muchas alternativas claramente malas. Para Trading Lab, SPA es preferible a ejecutar simultáneamente SPA y Reality Check como dos “votos” diferentes: responden a preguntas muy relacionadas y contarlos por separado duplicaría evidencia. citeturn432660search48turn940639search12

La stationary bootstrap de Politis y Romano permite remuestrear series dependientes mediante bloques de longitud aleatoria conservando la estacionariedad del pseudo-histórico; Politis y White desarrollaron posteriormente un procedimiento automático para estimar una longitud de bloque apropiada. Es una alternativa mucho más defendible que barajar días individualmente como si las rentabilidades fueran i.i.d. citeturn161995search6turn390639search7

En selección de hiperparámetros, Bergstra y Bengio encuentran que random search puede ser mucho más eficiente que grid search cuando solo una parte de las dimensiones importa; Bayesian Optimization puede reducir el número de evaluaciones costosas mediante búsqueda secuencial. Sin embargo, esos resultados proceden principalmente del aprendizaje automático y no implican que Trading Lab deba abandonar las rejillas: para espacios pequeños y discretos, una rejilla facilita algo que nos interesa mucho, **ver la topología y estabilidad de las regiones paramétricas**. citeturn482870search36turn482870search37

La validación anidada resuelve otro problema: utilizar el mismo procedimiento de validación tanto para escoger hiperparámetros como para informar del rendimiento produce estimaciones optimistas. Varma y Simon muestran que una capa externa de evaluación reduce sustancialmente ese sesgo. En series financieras no debemos trasladar aleatoriamente los folds de clasificación convencional, pero sí el principio: **selección dentro; evaluación fuera**. citeturn482870search5

La literatura de trend following ofrece además un control conceptual importante. Hurst, Ooi y Pedersen documentan resultados de seguimiento de tendencia en múltiples clases de activos y en un histórico que se extiende hasta 1880; ello no demuestra que nuestras estrategias tengan ventaja, pero sí muestra por qué una estrategia de tendencia debería evaluarse a través de muchos regímenes y mercados, no únicamente en un tramo de Bitcoin. citeturn161995search0turn161995search11

Finalmente, el sesgo de supervivencia es especialmente relevante en cripto. Ammann, Burdorf, Liebi y Stöckl estudian tanto supervivencia como delistings y muestran que excluir criptomonedas desaparecidas altera materialmente la imagen del mercado. Por eso seleccionar hoy “las 20 mejores monedas” y retroceder diez años con ellas es metodológicamente inaceptable para un protocolo que pretende llamarse robusto. citeturn161995search1turn161995search47

**Conclusión metodológica:** Trading Lab v1.0 utilizará Calmar para orientar la selección económica porque nuestro objetivo es explícitamente drawdown frente a crecimiento, pero la validación no dependerá de Calmar solamente. PBO será diagnóstico del proceso de selección; DSR y bootstrap dependiente medirán calidad de evidencia; SPA será una auditoría complementaria cuando exista una familia grande de reglas comparada contra el mismo benchmark. White RC y PSR no se usarán como pruebas independientes adicionales cuando SPA/DSR ya respondan al mismo problema, evitando una falsa sensación de consenso estadístico.

## Datos, universo y construcción de CVD

### Inventario de fuentes

La fuente principal para v1.0 debe continuar siendo **Binance Spot Public Data**. Su archivo oficial proporciona archivos diarios y mensuales, klines, aggTrades y trades; los klines contienen volumen base y quote, número de operaciones y volumen comprador agresivo base y quote; cada ZIP dispone de CHECKSUM y Binance mantiene un registro de correcciones históricas. Esto encaja especialmente bien con la reproducibilidad que ya tiene Trading Lab. citeturn843207search0

Kraken es la mejor segunda fuente pública encontrada para validación independiente: ofrece OHLCVT desde la primera operación de cada mercado, intervalos de 1, 5, 15, 60, 240, 720 y 1.440 minutos, manifiestos y checksums; además ofrece cada operación pública histórica con timestamp, precio, volumen y lado `b/s`. A noviembre de 2026 su archivo completo llega hasta el 30 de septiembre de 2026 y recibe actualizaciones trimestrales. citeturn843207search1turn843207search6

OKX dispone oficialmente de operaciones tick desde septiembre de 2021 y velas descargables desde julio de 2023, por lo que resulta útil para contraste reciente y CVD, pero su profundidad histórica es menor que la de Binance/Kraken. citeturn843207search2

Bybit ofrece oficialmente históricos descargables de OHLCV y trades y su API de operaciones identifica el lado del taker como `Buy` o `Sell`. La documentación consultada no proporciona una única fecha inicial universal para todos los mercados; por tanto, su cobertura debe tratarse como **declarada hasta que Trading Lab interrogue y congele el catálogo efectivo por símbolo**. citeturn843207search3turn843207search4

Coin Metrics dispone de un cliente Python y de catálogos que devuelven mercados, frecuencias y rangos reales de disponibilidad por mercado; ofrece parte de sus datos como Community Data y otros productos comerciales. Es especialmente atractivo para construir metadatos point-in-time y contrastar cobertura, pero el acceso exacto a market trades y a cada mercado depende del producto contratado. citeturn344965search0turn833493search12

Kaiko es la opción comercial más completa de las revisadas: documenta trades tick, OHLCV y múltiples productos de spot y derivados, con cobertura de productos CEX que puede remontarse a 2010, aunque la disponibilidad exacta varía por exchange e instrumento. Su precio y licencia son contractuales y dependen de activos, granularidad, histórico y usos. citeturn344965search1turn833493search13

CryptoCompare/CCData ofrece históricos y datos procedentes de numerosos exchanges, pero su licencia impone condiciones de uso y las capacidades comerciales dependen del plan. Es útil como fuente de contraste y agregación, no la elegiría como fuente primaria de v1.0 mientras Binance y Kraken permitan conservar localmente una cadena de procedencia más sencilla. citeturn833493search14turn833493search51

| Fuente | OHLCV | Trades/agresor | Profundidad declarada | Integración | Rol v1.0 |
|---|---|---|---|---|---|
| Binance Public | Sí | Sí; maker/taker y taker-buy | Por símbolo; archivo público | Muy sencilla | **Primaria** |
| Kraken | Sí | Sí; lado de trade | Desde primera operación de cada mercado | Sencilla | **Validación externa prioritaria** |
| OKX | Sí | Trades tick | Trades desde sep-2021; OHLC desde jul-2023 | Sencilla | Complementaria |
| Bybit | Sí | Sí; lado del taker | Debe verificarse símbolo a símbolo | Sencilla | Complementaria |
| Coin Metrics | Sí | Según producto | Catálogo programático por mercado | Muy buena | Metadatos/comercial |
| Kaiko | Sí | Sí, tick | Producto CEX desde 2010, variable por mercado | Muy buena | Comercial/institucional |
| CryptoCompare/CCData | Sí | Trades/agregados según plan | Variable según producto | Buena | Contraste/agregación |
| Coinbase | API de mercado | Trades disponibles | Sin un archivo público completo equivalente verificado en esta revisión | Buena | Validación de venue posterior |

La columna “profundidad declarada” **no significa que Trading Lab haya verificado localmente cada rango**. Actualmente la única fuente validada en el proyecto es Binance. Para que una fuente pase a estado `VERIFIED`, Trading Lab deberá descargar el mercado concreto, guardar timestamp de recuperación, primer/último registro, número de observaciones, esquema, gaps, timezone, base/quote, versión o manifiesto del proveedor y hash de los archivos recibidos. Binance y Kraken facilitan explícitamente checksums/manifiestos; los servicios API deberán recibir un hash calculado localmente sobre la respuesta congelada. citeturn843207search0turn843207search1

### Universo point-in-time

El protocolo no utilizará una lista permanente de “criptomonedas que hoy sabemos que sobrevivieron”. La **decisión v1.0** será formar cohortes anuales usando exclusivamente información disponible antes de comenzar el año que se evaluará.

Para cada 1 de enero:

| Regla de elegibilidad | V1.0 |
|---|---|
| Mercado | Spot, quote USDT o USD-equivalente definido |
| Antigüedad mínima antes del año evaluado | 365 días |
| Calidad de datos previa | ≥99 % de barras esperadas con negociación o ausencia explicada |
| Liquidez | Top 20 por mediana de volumen quote de los 90 días anteriores |
| Stablecoins, tokens apalancados/wrapped sintéticos | Excluidos del universo direccional |
| Delisted durante el año | **Se conserva** y se fuerza salida en el último precio ejecutable documentado |
| Información utilizada para seleccionar la cohorte | Solo \(t-1\) y anterior |
| Reconstitución | Una vez por año |

El “Top 20” y los 365 días son **decisiones operativas del proyecto**, no constantes científicas. El motivo es reproducibilidad, liquidez razonable y coste computacional. El informe siempre deberá mostrar resultados de sensibilidad con Top 10 y Top 30 para comprobar que la conclusión no depende precisamente de 20. El tratamiento point-in-time y la inclusión de activos posteriormente retirados sí responden directamente al problema de supervivencia documentado en cripto. citeturn161995search1turn161995search47

La validación transversal no se confundirá con independencia temporal. Diez criptomonedas pueden experimentar el mismo shock macro y no constituyen diez experimentos independientes. El protocolo calculará la matriz de correlaciones OOS y un **número efectivo de activos**

\[
N_{\mathrm{eff}}=
\frac{\left(\sum_i\lambda_i\right)^2}
{\sum_i\lambda_i^2},
\]

donde \(\lambda_i\) son los autovalores de la matriz de correlación de rentabilidades. Esta es una medida de participación espectral que Trading Lab utilizará como diagnóstico de concentración; no se interpretará como un número exacto de “muestras independientes”.

### CVD y multiexchange

Para un CVD de una sola fuente, Binance ya permite calcular el delta neto por vela a partir de sus klines:

\[
\Delta_t =
2\,V_{\text{taker-buy},t}-V_{\text{total},t}.
\]

Esto proporciona correctamente el **cambio neto** del CVD de esa vela, pero no el máximo y mínimo intravela del CVD. Para reconstruir una vela CVD completa hay que ordenar las operaciones individuales dentro de la vela y acumular su volumen firmado; sumar los máximos y mínimos de “velas CVD” de diferentes exchanges sería incorrecto porque esos extremos pueden haberse producido en instantes diferentes. Esta conclusión se deriva de los campos de trades/klines publicados por Binance y de los archivos trade-by-trade de Kraken/Bybit. citeturn843207search0turn843207search6turn843207search4

Para un futuro CVD multiexchange, v1.0 fija estas reglas metodológicas: barras UTC comunes; spot separado de derivados; cantidades convertidas a una unidad común antes de agregarse; lado agresor verificado específicamente para cada proveedor; ningún venue se rellena hacia atrás antes de su existencia; y los pesos nunca utilizarán cuotas de mercado futuras. Para evitar saltos estructurales cuando cambia la cobertura, la versión de referencia combinará desequilibrios normalizados por venue,

\[
d_{e,t}=
\frac{V^{buy}_{e,t}-V^{sell}_{e,t}}
{V^{buy}_{e,t}+V^{sell}_{e,t}},
\]

con pesos de liquidez calculados exclusivamente en una ventana pasada. El CVD raw agregado seguirá guardándose para auditoría. Estas son **decisiones de Trading Lab**, no una fórmula académicamente única.

Las “velas enormes” de un CVD no se recortarán ni winsorizarán automáticamente. Primero se comprobarán cambios en constituyentes, gaps, unidades, duplicados, cambios de esquema, operaciones extraordinarias y crecimiento legítimo de volumen. Si se desea un indicador menos dependiente de escala, se desarrollará como nueva estrategia usando delta normalizado; no se manipulará retrospectivamente la serie original.

## Diseño experimental, muestras y optimización

### Registro previo obligatorio

Antes del primer backtest que pueda influir en una versión, Trading Lab generará un `research_manifest` inmutable con estrategia/version/hash, universo, fuentes y hashes de datos, dominio de parámetros, presupuesto, criterio de selección, benchmarks, costes, folds, estadísticas y fecha de congelación. Toda modificación de lógica de señal, filtros, stop, fuente de datos relevante o dominio de parámetros después de observar validación crea una **versión nueva**.

Existirá además un `trial_ledger` acumulativo por `family_id`. Una estrategia Mayer v3.1 no puede pretender que las pruebas realizadas para Mayer v3.0 nunca existieron si v3.1 surgió después de verlas. Este registro es necesario para que DSR y la interpretación de data snooping se aproximen al proceso real de descubrimiento. La necesidad de contabilizar intentos está directamente relacionada con selección múltiple y backtest overfitting. citeturn390639search3turn432660search49

### Estados de los datos

Cada combinación estrategia–activo–intervalo temporal tendrá uno de cuatro estados:

| Estado | Puede seleccionar parámetros | Puede puntuar validación | Significado |
|---|---:|---:|---|
| `DEVELOPMENT` | Sí | No | Datos usados directa o indirectamente para diseñar |
| `OBSERVED` | Sí | No como ciegos | Ya vistos previamente aunque no fueran “entrenamiento” formal |
| `SEALED` | No | No hasta abrir | No consultables antes de congelar |
| `VALIDATION_OPENED` | No | Sí una sola vez | Se abrió después de congelar |
| `PROSPECTIVE` | No | Sí, para decisión operativa | Datos aparecidos después de congelación |

Una vez abierto un holdout, queda retirado como “ciego” para **toda versión derivada de esa familia**. Revisar el resultado y después cambiar `EMA=40` por `EMA=45` convierte automáticamente ese holdout en desarrollo/observado para la nueva versión.

Este mecanismo resuelve uno de los principales problemas prácticos de la investigación repetitiva: no existe un “holdout eterno” que pueda mirarse cincuenta veces conservando su independencia.

### Walk-forward anidado

Para estrategias diarias v1.0, el procedimiento histórico principal será un walk-forward anidado y cronológico. Cuando haya suficiente historial, cada ciclo utilizará:

\[
\text{train}=3\ \text{años},
\qquad
\text{outer OOS}=1\ \text{año},
\qquad
\text{step}=1\ \text{año}.
\]

Dentro de cada train se realizan las subdivisiones necesarias para selección; el año externo no participa en ella. Si hay menos de cuatro años útiles tras warmup, ese episodio no contribuye al grado “históricamente robusto”. Los tres y un año son umbrales del proyecto diseñados para forzar exposición a más de un régimen sin destruir todo el corto histórico cripto; no son constantes universales. El principio de evaluación externa separada de la selección está respaldado por la evidencia sobre nested validation. citeturn482870search5

Para intradía v1.0 se utilizarán por defecto 12 meses de entrenamiento, 3 meses OOS y paso trimestral, pero el **número de barras no se confundirá con independencia**: una estrategia de cinco minutos que opera durante un único crash no posee miles de regímenes independientes.

El calentamiento utiliza datos anteriores al inicio efectivo del fold pero esos datos no generan patrimonio ni operaciones. Cada outer fold comienza con una política previamente fijada. Para investigación de una configuración estática, empieza en efectivo. Para simular un procedimiento de reoptimización continua, se crea un experimento separado que arrastra patrimonio y trata explícitamente la posición cuando cambia la configuración. No se mezclarán ambos resultados.

Purging y embargo **no se aplicarán automáticamente** a cualquier SMA o Supertrend. Son especialmente relevantes cuando las etiquetas/objetivos se solapan temporalmente o cuando las observaciones de entrenamiento contienen información cuyo horizonte entra en el período de test. Para las estrategias causales sencillas con señal al cierre y ejecución a la siguiente apertura, la separación cronológica más warmup es suficiente; si en el futuro se introducen labels multi-bar, ML o eventos solapados, el manifiesto activará purging y un embargo igual al horizonte máximo de la etiqueta. Esta decisión evita aplicar mecánicamente herramientas diseñadas para problemas distintos.

### Regímenes de mercado

Los regímenes se utilizarán **para diagnóstico, no para seleccionar parámetros después de conocer el resultado**. La regla causal v1.0 para cripto diario usará BTC como referencia general:

\[
\text{Bull}: P_t>SMA_{200,t}\ \land\ \Delta SMA_{200,t}^{20}>0
\]

\[
\text{Bear}: P_t<SMA_{200,t}\ \land\ \Delta SMA_{200,t}^{20}<0
\]

y `Sideways/transition` en los demás casos. La volatilidad se etiquetará adicionalmente como alta/baja comparando la volatilidad realizada de 60 días con la mediana de los 730 días anteriores. Todas las variables usan únicamente información disponible en \(t\). Estas definiciones son decisiones transparentes de Trading Lab, no una clasificación universal de mercados.

### Búsqueda de parámetros

No existe un único optimizador que deba aplicarse siempre. V1.0 adopta esta regla:

| Espacio declarado | Método |
|---|---|
| ≤2 parámetros y ≤2.000 combinaciones | Grid completo |
| >2 parámetros pero ≤2.000 combinaciones | Grid completo si interesa topología |
| >2.000 combinaciones | Random/Sobol reproducible, presupuesto inicial 500 |
| Test muy costoso y dominio continuo amplio | Bayesian Optimization opcional, nunca por defecto |
| Cualquier método | Semilla, presupuesto y reglas de parada congelados |

Random search tiene ventajas demostradas frente a grid cuando solo algunas dimensiones son importantes, mientras que Bayesian Optimization está diseñada para funciones costosas; el protocolo conserva grid cuando mapear regiones vecinas aporta más valor que ahorrar unas evaluaciones. citeturn482870search36turn482870search37

Por tanto, **las 1.050 combinaciones del Mayer son admisibles** en v1.0. Se probarían todas porque quedan por debajo del límite de 2.000 y porque cuatro dimensiones discretas permiten estudiar la estabilidad local. Esto no significa que el ganador sea el máximo Calmar.

La selección de una única configuración general se realizará exclusivamente sobre los outer-OOS de desarrollo. Para cada configuración \(j\):

\[
C_j = \operatorname{median}_{a,w}
(\text{Calmar}_{j,a,w})
\]

dando primero el mismo peso a cada activo y después el mismo peso a sus ventanas no solapadas. Se calculará además el **Basin Score**:

\[
B_j=
\operatorname{median}
\left(
C_j,\{C_k:k\in N(j)\}
\right),
\]

donde \(N(j)\) son todas las configuraciones a distancia de una posición de rejilla en cada dimensión. Una configuración será “paramétricamente estable” si al menos el 60 % de los vecinos posibles están disponibles y al menos el 70 % de esos vecinos conservan un Calmar OOS de signo positivo y ≥70 % del \(C_j\) cuando \(C_j>0\). Estos dos umbrales son **heurísticos pre-registrados del proyecto**, no niveles de significación.

La selección se hará en este orden: elegibilidad técnica → \(B_j\) máximo → menor MDD mediano → menor turnover → menor complejidad/distancia a los defaults originales como último desempate. El holdout jamás intervendrá en el desempate.

No se amplía una rejilla porque la mejor celda esté “casi bien”. Solo se permite una ampliación si **antes de abrir validación** ocurre una de estas condiciones previamente registradas: el máximo de Basin Score está en un borde y su gradiente hacia el borde es positivo; o menos del 10 % de la rejilla resulta evaluable por una mala definición original del dominio. Se permite **una sola ampliación**, con máximo +50 % del presupuesto original. Después se congela. Esta regla es deliberadamente estricta para impedir optimización infinita.

## Estadística, benchmarks y métricas

### Conjunto estadístico obligatorio

No recomiendo convertir Trading Lab en un laboratorio de veinte tests estadísticos. El conjunto mínimo v1.0 será:

| Método | Estado | Qué responde |
|---|---|---|
| Nested walk-forward | Obligatorio | Generalización temporal del proceso de selección |
| Stationary bootstrap emparejado | Obligatorio | Incertidumbre manteniendo dependencia temporal |
| Deflated Sharpe Ratio | Obligatorio | Inflación por selección + no normalidad |
| PBO/CSCV | Obligatorio como diagnóstico | Riesgo de degradación del ganador IS |
| Hansen SPA | Complementario | Si alguna regla de una familia supera benchmark tras búsqueda múltiple |
| White Reality Check | No rutinario | Redundante si se usa SPA |
| PSR | Informativo | Componente/precursor de DSR |
| Monte Carlo de trades | Complementario | Secuencia y concentración de operaciones, no sustituto temporal |
| Bootstrap i.i.d. por moneda | Prohibido | Rompe dependencia y crea pseudorreplicación |

El stationary bootstrap utilizará **5.000 réplicas**. La longitud media del bloque se estimará automáticamente mediante el procedimiento Politis–White; además se presentará sensibilidad usando 0,5× y 2× dicha longitud. Politis y White diseñaron precisamente un método data-dependent para la selección del bloque, y Politis–Romano fundamentan el stationary bootstrap para series dependientes. citeturn390639search7turn161995search6

En estudios multiactivo se remuestrearán **los mismos bloques calendario simultáneamente para todos los activos disponibles**, no bloques independientes por moneda. Así un crash general de mercado sigue apareciendo como un evento conjunto en las réplicas. Cuando un activo no exista en un bloque, permanece ausente; no se inventa historia.

Se calculará por bootstrap el diferencial de mediana multiactivo:

\[
\Delta C =
\operatorname{median}
(Calmar_{\text{strategy}})
-
\operatorname{median}
(Calmar_{\text{benchmark,risk-matched}})
\]

y también diferencia en CAGR y MDD. Para la categoría máxima de robustez histórica se exigirá

\[
P_{\text{bootstrap}}(\Delta C>0)\ge 0.95.
\]

El 95 % es un nivel convencional de evidencia adoptado como puerta de proyecto, no una garantía económica.

DSR se calculará sobre la serie OOS consolidada del procedimiento seleccionado y utilizará **todos los ensayos relacionados registrados**. Trading Lab guardará `N_raw_trials` y `N_effective_trials`. El segundo se estimará a partir de clusters de correlación de las series de retornos de las configuraciones; como no existe una forma universal de convertir un grid altamente correlacionado en un único \(N_\text{eff}\), el informe repetirá DSR con tres hipótesis —\(N_\text{eff}\) estimado, 0,5× y 2×— y no ocultará su sensibilidad. DSR ≥0,95 en la hipótesis central será requisito para “candidata históricamente robusta”. La necesidad de ajustar selección y no normalidad proviene del DSR original; la forma concreta de estimar la dependencia entre trials es una decisión del proyecto. citeturn390639search3

PBO/CSCV se calculará siempre que existan suficientes configuraciones y segmentos para construir la matriz requerida. **No tendrá un umbral PASS/FAIL automático.** Un PBO alto es una alerta importante, pero PBO mide el proceso de selección relativo entre configuraciones y puede comportarse de forma poco intuitiva cuando numerosas configuraciones similares son todas razonables. El informe mostrará PBO, degradación IS→OOS, probabilidad de pérdida y dominancia, que son las dimensiones propuestas por el marco original. citeturn390639search9

SPA se ejecutará cuando una campaña haya evaluado al menos 20 variantes contra el mismo benchmark y se quiera responder a la pregunta familiar “¿alguna variante aporta valor?”. Se utilizará \(p<0,05\) como evidencia complementaria, con stationary bootstrap. SPA es preferible al Reality Check rutinario por su mayor potencia y menor sensibilidad a alternativas malas. citeturn940639search12

No se impondrá un número mágico de operaciones como sustituto de evidencia. Sin embargo, las métricas de trade como Profit Factor y expectancy quedarán marcadas `INSUFFICIENT_TRADES` si hay menos de 20 cierres en el conjunto OOS relevante. Una estrategia puede seguir evaluándose con retornos diarios, pero **no podrá alcanzar la categoría máxima** hasta acumular al menos 20 operaciones OOS y tres años calendario OOS equivalentes. Estos son guardrails de Trading Lab para evitar concluir demasiado a partir de dos trades extraordinarios.

### Benchmarks

Todas las estrategias usarán exactamente los mismos datos, capital, ventanas, comisiones, slippage, reserva y convención de ejecución que sus referencias. El protocolo incluirá:

| Benchmark | Finalidad |
|---|---|
| Cash 0 % nominal | Suelo operativo simple |
| Buy & Hold 100 % | Pasivo pleno |
| Buy & Hold de exposición equivalente | Distinguir timing de permanecer en efectivo |
| Buy & Hold de volatilidad equivalente | Comparar a riesgo aproximadamente similar |
| SMA 200 | Trend following elemental |
| SMA 50/200 | Cruce elemental |
| Cartera pasiva point-in-time | Benchmark del estudio multiactivo |
| Control aleatorio | Diagnóstico complementario del timing |

La exposición equivalente del fold de test se calculará **solo con el train anterior**:

\[
w_{\text{exp}}=
\overline{\text{exposure}}_{\text{strategy,train}},
\]

y el benchmark OOS mantendrá \(w_{\text{exp}}\) en Buy & Hold y \(1-w_{\text{exp}}\) en cash.

La versión de volatilidad equivalente fijará:

\[
w_{\sigma}=
\min\left(
1,
\frac{\sigma_{\text{strategy,train}}}
{\sigma_{\text{B\&H,train}}}
\right)
\]

y congelará ese peso durante el test. Así una estrategia no obtiene crédito por “reducir riesgo” simplemente porque está invertida la mitad del tiempo.

### Métricas definitivas

El resultado neto se calcula sobre patrimonio:

\[
R=\frac{E_T}{E_0}-1.
\]

Para \(D\) días calendario:

\[
CAGR=
\left(\frac{E_T}{E_0}\right)^{365.2425/D}-1.
\]

Drawdown:

\[
DD_t=1-\frac{E_t}{\max_{s\le t}E_s},
\qquad
MDD=\max_t DD_t.
\]

Calmar:

\[
Calmar=\frac{CAGR}{MDD},
\]

solo si el período cubre al menos un año y \(MDD>0\); si no, se marca `NA`, nunca infinito.

Ulcer Index:

\[
UI=
\sqrt{\frac{1}{T}\sum_t DD_t^2}.
\]

Sharpe descriptivo:

\[
SR=
\frac{\bar r-r_f}{s_r}\sqrt{365}
\]

para diario cripto, pero su inferencia no utilizará ciegamente esta anualización debido a autocorrelación; PSR/DSR operarán sobre la frecuencia nativa y la incertidumbre principal vendrá del bootstrap dependiente. citeturn432660search1turn390639search3

Sortino empleará desviación de retornos por debajo de MAR=0. Profit Factor será beneficios realizados brutos divididos por pérdidas realizadas brutas y se mostrará `NA` si no existen suficientes pérdidas para interpretarlo. Expectancy será P&L neto medio por operación expresado como fracción del patrimonio previo. Exposure será la media de la fracción absoluta de capital comprometido. Turnover anual será notional negociado acumulado dividido por patrimonio medio y anualizado. Drawdown duration será el máximo número de días entre un máximo de equity y su recuperación; si el drawdown no se ha recuperado al final, se marcará `censored`. Tail risk será Expected Shortfall histórico del 95 % de los retornos diarios netos.

**Calmar seguirá siendo la métrica económica primaria de selección**, porque combina crecimiento anualizado con el riesgo que más nos preocupa. No será el criterio de aprobación estadística. Un Calmar elevado debido a una única operación, un período corto o una exposición mínima será detectado por los demás componentes.

## Puntuación, puertas y criterio definitivo de cierre

La investigación concluye que un único “76/100” es demasiado opaco si oculta de dónde procede la confianza. Trading Lab v1.0 tendrá primero **puertas no compensables**, después cuatro notas y finalmente una nota global secundaria.

### Puertas no compensables

Una estrategia no puede recibir `HISTORICALLY_ROBUST` si falla cualquiera de estas condiciones:

| Gate | Exigencia |
|---|---|
| Técnica | PASS completo |
| Causalidad | Sin lookahead/repainting no documentado |
| Datos | Cobertura y procedencia verificadas |
| Port | Contraste independiente cuando exista implementación externa |
| Congelación | Configuración elegida sin mirar validación |
| Evidencia temporal | ≥3 años OOS-equivalentes |
| Trades | ≥20 cierres OOS para grado máximo |
| DSR | ≥0,95 |
| Bootstrap ΔCalmar | \(P(\Delta Calmar>0)\ge0,95\) frente a benchmark risk-matched |
| Costes | Mediana OOS no pierde su ventaja económica con costes 2× |
| Parametría | Región no aislada según regla de vecinos |

La equivalencia Pine/Python actualmente pendiente significa que **los ports Pine no deberían superar el gate técnico máximo hasta ser contrastados independientemente**. TradingView documenta que, con la ejecución por defecto, una estrategia se calcula al cierre y una orden de mercado puede rellenarse en la apertura siguiente, que coincide conceptualmente con Trading Lab; pero settings como `calc_on_every_tick`, ejecuciones tras fills y determinadas construcciones pueden modificar el comportamiento y producir repainting. citeturn833493search0turn833493search3

Para cada port se exigirá una muestra de referencia con al menos 20 señales/ejecuciones o todas las disponibles si la estrategia tiene menos, comparando timestamp de señal, lado, precio teórico, cantidad y razón de salida. Tolerancia de indicador: \(10^{-8}\) relativa cuando la fórmula sea idéntica; tolerancia de precio de ejecución: un tick cuando la diferencia provenga únicamente de redondeo. Cualquier divergencia de dirección o de fecha que no pueda explicarse por una diferencia documentada del broker emulator será un **error invalidante**.

### Cuatro puntuaciones

**Evidencia estadística \(S\), 0–100**

\[
S=
35D+30B+20T+15W
\]

con cada componente entre 0 y 1: \(D\)=función continua de DSR (0 en 0,5; 1 en ≥0,95); \(B\)=probabilidad bootstrap de \(\Delta Calmar>0\), reescalada entre 0,5 y 0,95; \(T\)=\(\min(1,\text{OOS años}/3)\); \(W\)=proporción de outer folds OOS con Calmar positivo. PBO se muestra al lado, pero no se incorpora a la nota para evitar contabilizar dos veces el mismo fenómeno de selección.

**Valor económico \(E\), 0–100**

\[
E=
40C+25G+25D+10Q
\]

donde \(C\) es la fracción ponderada de episodios OOS donde Calmar supera al B&H risk-matched; \(G\), donde CAGR lo supera; \(D\), donde MDD es al menos 20 % menor en términos relativos; y \(Q\), donde Expected Shortfall 95 % es mejor. El 20 % de reducción de MDD es una **decisión económica del proyecto**, no una frontera estadística.

**Robustez \(R\), 0–100**

\[
R=
30P+25A+20M+15K+10X
\]

donde \(P\)=estabilidad paramétrica de vecinos; \(A\)=consistencia entre activos point-in-time; \(M\)=consistencia entre regímenes; \(K\)=resistencia a costes 2×; y \(X\)=confirmación externa por fuente/exchange. Si todavía no existe validación multiexchange, \(X=0,5\), no cero: así no se penaliza como fracaso algo aún no ejecutado, pero tampoco se concede crédito completo.

**Operabilidad \(I\), 0–100**

Se reparte entre margen frente a costes, turnover/liquidez, dependencia de datos especiales y complejidad de ejecución. Una SMA que necesita solo OHLCV parte con menos riesgo operativo que un CVD multiexchange que requiere sincronizar seis venues; esa diferencia merece quedar visible aunque ambos backtests produzcan el mismo Calmar.

La nota global será:

\[
Q=
0.30S+0.30E+0.30R+0.10I.
\]

Los pesos son una **convención explícita de Trading Lab**, no evidencia científica. Para comprobar que el ranking no depende artificialmente de ellos, cada informe recalculará \(Q\) con ±10 puntos porcentuales redistribuidos entre S, E y R. Si cambiar los pesos dentro de ese margen cambia la clasificación en dos categorías o más, se añadirá `SCORE_WEIGHT_SENSITIVE`.

### Veredictos

| Veredicto | Regla v1.0 |
|---|---|
| **Candidata históricamente robusta** | Todos los gates + \(Q≥75\), S/E/R cada uno ≥65 |
| **Prometedora, pendiente de evidencia** | Técnica PASS y \(Q≥60\), pero falta algún gate de evidencia |
| **Especializada** | Evidencia positiva y reproducible solo en un subconjunto/regímenes predefinidos, sin robustez general |
| **Frágil** | Buen resultado central pero falla estabilidad paramétrica, costes o generalización |
| **Descartada** | \(Q<45\), mediana OOS económicamente desfavorable o benchmark simple domina consistentemente |
| **No evaluable** | Fallo técnico, datos insuficientes o imposibilidad de distinguir ejecución correcta |

Los cortes 75/60/45 son **umbrales administrativos del proyecto**. Lo científicamente importante son las estadísticas y sus incertidumbres; los cortes sirven para que el proceso efectivamente termine.

Cuando se emite un veredicto se guarda `research_closed_at`, la configuración seleccionada, el hash del código y el manifiesto completo. **No se ejecutan automáticamente más optimizaciones.** Una mejora posterior de lógica constituye nueva versión. Un mero cambio de parámetros después de observar validación también fuerza una nueva versión y pierde el antiguo holdout como prueba ciega.

“Candidata históricamente robusta” **no equivale a “aprobada para dinero real”**. Para ese segundo estado, fuera del alcance de esta fase, v1.0 exigirá una fase prospectiva/paper con datos que literalmente no existían cuando se congeló la versión. Ningún procedimiento de bootstrap o walk-forward puede transformar datos retrospectivos repetidamente observados en información futura desconocida.

## Especificación final para Trading Lab y aplicación al Mayer

### Configuración implementable por Codex

Trading Lab debe añadir un modo **Evaluación estándar v1.0** que no permita modificar criterios después de iniciar una campaña. La estructura mínima sería equivalente a:

```yaml
protocol_version: "1.0"

strategy:
  family_id: "..."
  id: "..."
  version: "..."
  code_sha256: "..."
  source_sha256: "..."

data:
  primary_source: "binance_spot"
  interval: "1d"
  coverage_manifest_sha256: "..."
  universe_rule: "point_in_time_top20_v1"
  quote: "USDT"

execution:
  signal_time: "bar_close"
  fill_time: "next_open"
  capital: 10000
  fee_per_fill: 0.0015
  slippage: 0.0005
  position_fraction: 0.99

search:
  method: "exhaustive"
  parameter_space: {}
  max_configs: 2000
  extension_allowed: true
  max_extension_fraction: 0.50

selection:
  primary_metric: "median_outer_oos_calmar"
  use_basin_score: true
  neighbor_distance: 1
  min_neighbor_coverage: 0.60
  min_neighbor_retention: 0.70

validation:
  daily_train_years: 3
  daily_outer_oos_years: 1
  step_years: 1
  sealed_registry: true
  common_and_individual_history: true

statistics:
  stationary_bootstrap_reps: 5000
  block_length: "politis_white_auto"
  dsr: true
  pbo_cscv: true
  spa: "conditional"
  bootstrap_joint_assets: true

benchmarks:
  - cash
  - buy_hold
  - buy_hold_exposure_matched
  - buy_hold_volatility_matched
  - sma_200
  - sma_50_200

stress:
  fee_slippage_multiplier: [1.0, 2.0]

scoring:
  technical_gate: true
  evidence: true
  economic: true
  robustness: true
  operability: true
```

### Pseudocódigo normativo

```text
freeze_manifest()

verify_strategy_port()
verify_data_manifests()
register_all_prior_trials_for_family()

build_point_in_time_development_universe()

for each outer_walk_forward_fold:
    development_train = data strictly before outer_test

    evaluate every permitted configuration on development_train

    calculate per-asset/per-window metrics
    calculate parameter-neighborhood stability

    select ONE configuration using Basin Score
    freeze that selection for this fold

    run selected configuration on untouched outer_test
    run all predefined benchmarks on identical outer_test

aggregate outer-OOS returns and metrics

select ONE final general configuration
using DEVELOPMENT evidence only

freeze final configuration

open historical validation assets/windows exactly once
run frozen configuration
run frozen benchmarks

run:
    stationary bootstrap
    DSR
    PBO/CSCV
    optional SPA
    cost stress
    regime diagnostics
    point-in-time asset analysis

calculate technical gates
calculate S, E, R, I
calculate Q
perform score-weight sensitivity

issue exactly one verdict
freeze report
close research version
```

### Pruebas de aceptación del motor

Trading Lab v1.0 no estará metodológicamente terminado hasta superar controles positivos y negativos. El control negativo debe incluir una estrategia de señal aleatoria con semilla congelada y otra deliberadamente sin información —por ejemplo entrada/salida independiente de precio—; el protocolo no debería convertirlas sistemáticamente en candidatas robustas tras optimización. El control positivo debe ser una regla causal conocida y reproducible cuyo backtest pueda verificarse exactamente, no porque “deba ganar dinero”, sino para demostrar que el pipeline detecta correctamente una señal, ejecución y métrica conocidas.

También se introducirán tests deliberados de lookahead que **deben fallar**, una estrategia que use `close[t+1]`, una con warmup insuficiente, una con parámetros que cambien después de abrir holdout y otra cuyo hash de datos cambie. La suite pasa solamente si el protocolo bloquea esas investigaciones.

TradingView documenta expresamente diferencias entre histórico y realtime y advierte que ciertas configuraciones de cálculo pueden producir repainting; por ello un test de equivalencia de Pine debe conservar también las propiedades `strategy()` relevantes y no únicamente copiar la fórmula del indicador. citeturn833493search1turn833493search5

### Ejemplo correcto de aplicación a Mayer

No se inventará ninguna nueva métrica de Mayer. El estado de partida será:

| Elemento | Tratamiento v1.0 |
|---|---|
| BTC/ETH/BNB/SOL/AVAX/ADA ya examinados | `OBSERVED` |
| Ventanas históricas ya vistas | No ciegas |
| Resultados del cuaderno local | Validación de regresión técnica, no prueba económica independiente |
| TradingView independiente | Pendiente |
| Pruebas anteriores recuperables | Registrar en `trial_ledger` |
| Grid 1.050 | Permitido como campaña de desarrollo |
| Parámetro “ganador” | **No existe hasta ejecutar v1.0** |
| Nuevos activos | Elegidos por regla point-in-time, no manualmente |
| Nueva validación temporal genuinamente ciega | Solo datos sellados/no observados; para Mayer, la forma más limpia será futura |

Los datos ya guardados muestran que Mayer ha sido comparado previamente en los seis activos y en múltiples ventanas, por lo que utilizarlos otra vez como si fueran validación nueva violaría el protocolo. fileciteturn0file1

La rejilla de 1.050 puede seguir siendo:

\[
7\times5\times6\times5=1050,
\]

si esos son definitivamente los valores que queremos declarar. Se ejecutará completa en la zona `DEVELOPMENT/OBSERVED`; el sistema calculará Basin Score, DSR considerando ensayos previos y outer walk-forward. Solo después se congela una configuración. Los activos de validación adicional se obtendrán aplicando el universo point-in-time, no escogiendo XRP, LTC, DOGE, etc. uno por uno porque nos parezcan históricamente interesantes.

Por haber visto ya gran parte del histórico cripto durante el desarrollo del Mayer, incluso un resultado excelente de v1.0 debe describirse con precisión: puede alcanzar **“candidata históricamente robusta”** si supera todas las pruebas históricas, pero la aprobación para uso real requerirá posteriormente evidencia prospectiva. Esto no impide cerrar el Mayer y pasar a CVD; al contrario, evita que “falta una prueba futura” se convierta en excusa para seguir optimizando indefinidamente.

### Plantilla final por estrategia

Cada investigación cerrada generará una sola ficha comparable:

| Campo | Contenido |
|---|---|
| Estrategia / versión / hash | Identidad inmutable |
| Protocolo | Trading Lab v1.0 |
| Fecha de congelación | UTC |
| Fuente y hashes | Datos exactos |
| Trials anteriores registrados | Número y procedencia |
| Espacio de parámetros | Dominio congelado |
| Configuraciones ejecutadas | Total |
| Configuración seleccionada | Única |
| Original/default | Referencia |
| Activos development / observed / validation | Separados |
| Años efectivos OOS | Valor |
| Operaciones OOS | Valor |
| CAGR mediana + IQR | Valor |
| MDD mediana + IQR | Valor |
| Calmar mediana + IQR | Valor |
| Ulcer / ES95 / DD duration | Valores |
| B&H / risk-matched / SMA benchmarks | Comparación |
| DSR | Valor + sensibilidad \(N_\text{eff}\) |
| PBO | Valor diagnóstico |
| Bootstrap ΔCalmar | Probabilidad + IC |
| SPA | Si procede |
| Estabilidad paramétrica | Valor |
| Regímenes | Bull/Bear/Sideways |
| Costes 2× | Resultado |
| Score Evidencia | /100 |
| Score Económico | /100 |
| Score Robustez | /100 |
| Score Operabilidad | /100 |
| Score global Q | /100 |
| Sensibilidad a pesos | Estable / sensible |
| Technical gate | PASS / FAIL |
| Veredicto | Una de seis categorías |
| Limitaciones | Automáticas + manuales |
| Estado | `RESEARCH_CLOSED` |

### Lo que el backtest nunca podrá resolver

Ni un millón de backtests elimina los cambios de régimen futuros, la reacción de otros participantes, los cierres de exchanges, cambios regulatorios, pérdida de liquidez, errores de datos no conocidos, impacto de mercado real o eventos que no aparecen en el histórico. Los trabajos sobre overfitting ayudan a medir cuánto puede haberse inflado un resultado por selección; no convierten el pasado en una muestra de todos los futuros posibles. citeturn390639search8turn390639search3

Tampoco una colección de criptomonedas altamente correlacionadas produce el mismo nivel de evidencia que mercados realmente independientes. La literatura de trend following muestra el valor de ampliar el contraste a acciones, renta fija, divisas y materias primas cuando la hipótesis económica pretende ser universal; para Trading Lab esto debe ser una fase externa posterior, no una obligación de v1.0 para toda estrategia específicamente cripto. citeturn161995search0

Por último, las fuentes comerciales no son automáticamente “mejores” por ser caras. Kaiko y Coin Metrics ofrecen una cobertura y metadatos que pueden resultar valiosos, pero el protocolo debe seguir separando cobertura anunciada de cobertura realmente obtenida y congelada por Trading Lab. citeturn344965search0turn344965search1

**Veredicto sobre el propio protocolo:** con estas reglas, Trading Lab ya tiene un criterio objetivo para decir “la investigación histórica de esta versión ha terminado”. No es necesario seguir buscando configuraciones hasta que algo funcione. Una versión entra, se registra todo lo que ya sabemos de ella, explora un espacio congelado, selecciona una única configuración sin mirar validación, pasa una batería limitada pero rigurosa de pruebas dependientes y múltiples, recibe cuatro notas más una clasificación, se congela y se archiva. Solo una modificación explícitamente versionada puede volver a abrir el proceso. Este diseño cumple el objetivo metodológico planteado en el documento de requisitos: que la herramienta produzca resultados comparables y finalizables sin que Codex tenga que tomar decisiones estadísticas improvisadas. fileciteturn0file0