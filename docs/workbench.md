# Histórico local

## Resultados y experimentos

Al terminar un trabajo, Histórico abre el resultado exacto en su pestaña de origen. El título indica si corresponde al último trabajo o a un experimento guardado. Backtesting, Optimización e Investigación tienen bibliotecas separadas. Los estudios antiguos sin tipo explícito se clasifican como Investigación. Comparador consulta todos los tipos y oculta las pruebas internas por defecto.

El selector muestra el nombre de la estrategia o un nombre personalizado, el activo, el intervalo y la fecha de ejecución. El identificador interno está en **Identificador y metadatos**. Puedes renombrar, duplicar los campos de configuración, exportar o quitar un experimento de la biblioteca con confirmación. La eliminación mueve el directorio a `engine/runs/.trash`.

En Optimización, el recuento automático incluye el entrenamiento, las ventanas walk-forward, Buy and Hold, los originales y los escenarios de costes. La tabla principal muestra la selección hecha con datos de entrenamiento junto a los resultados posteriores. Usa el selector de configuraciones evaluadas para abrir Backtesting o **Validar … como configuración fija** para trasladar los parámetros a Investigación. Las modalidades fija, común e independiente por activo determinan el ámbito de selección. La prueba final se reserva para evaluación.

Los controles de fechas indican cobertura descargada y el prehistórico solicitado. **Máximo común en caché** aplica un rango compartido y actualiza las divisiones del estudio de forma explícita. Los atajos de años se muestran cuando caben en ese rango. La cobertura pública fuera de caché no se presume.

En Comparador, filtra por tipo, estrategia, activo, intervalo o fecha incluida. Añade curvas guardadas y exporta la comparación en CSV. Si los experimentos difieren en fechas, costes, capital o ejecución, aparece un aviso.

La regresión `python3 -m engine.smoke_history -v` comprueba la recuperación por identificador, los tipos, una optimización exclusiva de Mayer, su transferencia a evaluación fija en BTC y ETH, el renombrado y la descarga ZIP.

Arranca Next.js desde `frontend/` con `npm run dev -- --hostname 127.0.0.1` y abre http://localhost:3000. El servidor necesita `python3` disponible en el mismo entorno. Si Next.js ya está en ejecución en WSL, recarga la página.

1. En **Estrategias**, importa `engine/examples/sma_declarative.json`.
2. En **Backtesting**, selecciona **SMA de laboratorio**, cambia la longitud y ejecuta con BTCUSDT. La opción de caché viene activada. Desactívala o usa **Datos** para descargar históricos que falten.
3. En **Optimización**, introduce una lista como `50,100,150` o un rango `50:150:50`. Consulta el número de pruebas previsto y ejecuta. Usa el ranking del experimento para abrir una configuración en Backtesting.
4. En **Comparador**, selecciona un trabajo guardado. Puedes añadir curvas de estudios y de backtests sin volver a calcular. Las curvas de estudios se comparan por separado de las de backtests.
5. Descarga el ZIP, HTML, JSON o CSV desde el experimento guardado. Los gráficos individuales tienen descarga PNG. Se admiten configuraciones JSON y resultados individuales `backtest.json` para consulta local.

El backend de Histórico es un Route Handler de Next.js con un proceso hijo Python por trabajo. Las rutas mutables se limitan a loopback. Solo se admite un trabajo activo. El estado de ejecución se conserva en memoria y los experimentos completados se guardan en `engine/runs`. El progreso indica fases reales. Los trabajos interrumpidos no aparecen como experimentos terminados. Se conservan el navegador, el motor Python y el formato de los informes existentes.

Actualmente se admite Binance Spot diario. La descarga completa los archivos que faltan. Los rangos que muestra Datos provienen de manifiestos ya validados. Los gráficos incluyen SMA, canales Donchian, Supertrend, Mayer y series de módulos locales que las declaren. El tamaño de entrada es un porcentaje del efectivo, limitado por la reserva del 1 % en la interfaz. En Optimización e Investigación la validación es walk-forward expansiva con una muestra final reservada y un escenario de costes adicional. El informe indica qué filtros se cumplieron.

Pendiente: exportación nativa a XLSX, importación de ZIP completos, resultados parciales visibles durante el cálculo, temporalidades adicionales y ports validados del resto de archivos Pine.

Pruebas: `python3 -m unittest discover -s engine -t . -v`, `python3 -m engine.smoke_local_api -v` con Next activo, `npm run lint` y `npm exec --no -- tsc --noEmit` desde frontend. El smoke test genera una estrategia y dos experimentos locales para comprobar importación, backtest, optimización y exportación.
