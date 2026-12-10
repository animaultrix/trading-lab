from collections import defaultdict
from html import escape

from .strategies import LABELS


def table(rows):
    if not rows:
        return ""
    percent = {"return", "drawdown", "cagr", "final_return", "final_drawdown",
               "walk_positive", "final_vs_hold", "return_vs_hold"}

    def cell(key, value):
        if value is None:
            return "—"
        if key in percent:
            return f"{value:.2%}"
        if isinstance(value, float):
            return f"{value:.3f}"
        return escape(str(value))

    header = "".join(f"<th>{escape(key)}</th>" for key in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{cell(k, v)}</td>" for k, v in row.items())
                   + "</tr>" for row in rows)
    return f"<div class=scroll><table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>"


def plot(rows, key, title):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["strategy"]].append(row)
    top = max(row[key] for row in rows)
    bottom = min(row[key] for row in rows)
    span = top - bottom or 1
    colors = ("#94a3b8", "#38bdf8", "#2dd4bf", "#fbbf24", "#f472b6", "#a78bfa")
    svg, labels = [], []
    for (name, points), color in zip(grouped.items(), colors):
        coords = " ".join(
            f"{45 + i * 725 / (len(points)-1):.2f},{20 + (top-row[key])*185/span:.2f}"
            for i, row in enumerate(points))
        svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2"/>')
        labels.append(f'<span style="color:{color}">{escape(LABELS[name])}</span>')
    unit = ".0%" if key == "drawdown" else ",.0f"
    axes = "".join(f'<text x="0" y="{y}" fill="#b3c2d4" font-size="12">{value:{unit}}</text>'
                   for y, value in [(20, top), (205, bottom)])
    dates = f'{rows[0]["day"]} a {rows[-1]["day"]}'
    paths = "".join(svg)
    return (f'<h3>{title}</h3><svg viewBox="0 0 780 220" role="img" aria-label="{title}">'
            f'{axes}{paths}</svg><p>{" · ".join(labels)} · {dates}</p>')


def heatmaps(rows):
    import json

    groups = defaultdict(list)
    for row in rows:
        if row["stage"] == "train" and row["strategy"] != "hold":
            groups[(row["symbol"], row["strategy"])].append(row)
    figures = []
    for (symbol, name), group in groups.items():
        points = [(tuple(json.loads(r["params"]).values()), r["calmar"]) for r in group]
        columns = sorted({p[0] for p, _ in points})
        rest = sorted({p[1:] for p, _ in points})
        lookup = dict(points)
        scale = max((abs(v) for _, v in points if v is not None), default=1) or 1
        body = []
        for suffix in rest:
            cells = []
            for first in columns:
                v = lookup.get((first,) + suffix)
                style = "" if v is None else (
                    f' style="background:rgba({"16,185,129" if v >= 0 else "244,63,94"},{abs(v)/scale*.65:.2f})"')
                cells.append(f"<td{style}>{'—' if v is None else f'{v:.2f}'}</td>")
            body.append(f"<tr><th>{suffix or '—'}</th>{''.join(cells)}</tr>")
        keys = ", ".join(json.loads(group[0]["params"]).keys())
        head = "".join(f"<th>{c}</th>" for c in columns)
        figures.append(f"<h3>{symbol} · {LABELS[name]}</h3><p>Parámetros (columnas primero): {keys}</p>"
                       f"<div class=scroll><table><tr><th>Resto</th>{head}</tr>{''.join(body)}</table></div>")
    return "".join(figures)


def report(ranking, rows, curves, symbols, verification, interval="1d", market="spot"):
    charts = []
    for symbol in symbols:
        selected = [r for r in curves if r["symbol"] == symbol]
        charts.append(f"<h2>{symbol} · muestra final</h2>"
                      + plot(selected, "equity", "Patrimonio (USDT)")
                      + plot(selected, "drawdown", "Drawdown desde máximos"))
    final = [r for r in rows if r["stage"] in {"original_train", "original_final", "final", "walk_oos"}]
    return f"""<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Trading Lab · Investigación</title><style>
body{{background:#0b1118;color:#e2e8f0;font:15px system-ui;max-width:1180px;margin:auto;padding:22px}}
table{{border-collapse:collapse;width:100%;margin-bottom:20px}}th,td{{border-bottom:1px solid #293648;text-align:left;padding:8px;white-space:nowrap}}
th{{color:#a5c5df}}.scroll{{overflow:auto}}svg{{width:100%;max-width:850px;background:#101b28}}a{{color:#7dd3fc}}
</style><h1>Trading Lab · Investigación histórica</h1>
<p>Binance Spot · velas {interval} UTC · {market} · {" / ".join(symbols)}</p>
<p><a href="study.json">Configuración</a> · <a href="results.csv">Resultados CSV</a> ·
<a href="curves.csv">Curvas CSV</a> · <a href="mayer_reference.json">Validación Mayer</a></p>
<h2>Ranking por Calmar de entrenamiento</h2>{table(ranking)}
{"".join(charts)}<h2>Resultados por activo, ventana y coste</h2>{table(final)}
<h2>Mapas de calor de Calmar en entrenamiento</h2>{heatmaps(rows)}
<h2>Limitaciones</h2><ul>
<li>Patrimonio marcado al cierre diario. Las caídas intradía y el impacto de mercado quedan fuera del modelo.</li>
<li>Cada ventana empieza en efectivo. Las posiciones abiertas al final se valoran al cierre y no cuentan como operaciones cerradas.</li>
<li>Los costes y la reserva se aplican también a Buy and Hold, cuya entrada es al abrir la ventana.</li>
<li>El Profit Factor queda vacío cuando no hay pérdidas realizadas. La muestra final se usa para evaluar elecciones congeladas.</li>
<li>La sensibilidad local y el walk-forward ayudan a detectar fragilidad. Una única muestra final y un universo retrospectivo limitan las inferencias.</li>
</ul></html>"""
