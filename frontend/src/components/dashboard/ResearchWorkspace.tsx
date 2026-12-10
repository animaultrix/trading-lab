"use client";

import { useEffect, useState, type FormEvent, type ReactNode } from "react";

export const sections = ["Backtesting", "Optimización", "Comparador", "Investigación", "Estrategias", "Datos"] as const;
export type Section = typeof sections[number];
type ParamValue = number | boolean | string;
type Parameter = { key: string; default: ParamValue; type: "integer" | "decimal" | "boolean" | "choice";
  name?: string; description?: string; min?: number; max?: number; step?: number; options?: string[];
  optimization?: ParamValue[] };
type Strategy = { id: string; name: string; version: string; description: string; advanced?: boolean; requiresShort?: boolean; parameters: Parameter[] };
type Params = Record<string, ParamValue>;
type Saved = { id: string; config: Record<string, unknown>; files: string[];
  kind: "Backtesting" | "Optimización" | "Investigación"; name: string; updated: number; internal: boolean; status: string; sha256: string };
type Candle = { day: string; open: number; high: number; low: number; close: number };
type Curve = { day: string; equity: number; drawdown: number; baseline: number; baseline_drawdown: number };
type Backtest = { resultId?: string; config: Record<string, unknown>; metrics: Record<string, unknown>; benchmark: Record<string, unknown>;
  candles: Candle[]; curve: Curve[]; orders: [string, string, number, number][]; trades: Record<string, unknown>[];
  indicators?: PlotLine[]; oscillators?: PlotLine[]; order_reasons?: string[] };
type Job = { status: string; log: string; result?: string | number };
const symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "AVAXUSDT", "ADAUSDT"];
const intervals = ["1d", "4h", "1h", "15m", "5m"];
const barsPerDay: Record<string,number> = { "1d":1, "4h":6, "1h":24, "15m":96, "5m":288 };
const input = "mt-1 w-full rounded-lg border border-slate-700 bg-[#111820] px-3 py-2 text-sm text-slate-100";
const button = "rounded-lg border border-cyan-400/30 bg-cyan-400/10 px-3 py-2 text-sm text-cyan-200 disabled:opacity-40";
const colors = ["#22d3ee", "#fbbf24", "#c084fc", "#34d399", "#fb7185", "#a3e635"];
const file = (id: string, name: string, download = false) =>
  `/api/lab?action=file&id=${encodeURIComponent(id)}&file=${name}${download ? "&download=1" : ""}`;

const headings: Record<string,string> = {
  strategy:"Estrategia",params:"Parámetros",scope:"Activos",aggregation:"Agregación",
  train_calmar:"Calmar entrenamiento",walk_calmar:"Calmar walk-forward",final_calmar:"Calmar prueba final",
  final_cagr:"CAGR final",final_return:"PNL final",final_drawdown:"Caída máxima final",
  final_vs_hold:"Diferencia frente a Buy and Hold",final_profit_factor:"Factor de beneficio final",
  final_trades:"Operaciones finales",verdict:"Veredicto",calmar:"Calmar",return:"PNL",trades:"Operaciones",
  cagr:"CAGR",drawdown:"Caída máxima",profit_factor:"Factor de beneficio",symbol:"Activo",
  stage:"Fase",scenario:"Escenario",start:"Inicio",end:"Fin exclusivo",
  walk_positive:"Ventanas positivas",neighbors:"Configuraciones vecinas",min_trades:"Mínimo de cierres",
  neighbor_threshold:"Umbral de sensibilidad",walk_threshold:"Umbral de ventanas positivas",
  reference_pass:"Referencia validada",sensitivity_pass:"Sensibilidad",walk_pass:"Walk-forward",
  holdout_pass:"Prueba final",stress_pass:"Costes alternativos",return_vs_hold:"Diferencia frente a Buy and Hold",
};
const rates = new Set(["return","drawdown","cagr","final_return","final_drawdown","final_cagr",
  "return_vs_hold","final_vs_hold","walk_positive","neighbor_threshold","walk_threshold"]);
function displayCell(key: string, value: unknown) {
  if (value == null || value === "") return "—";
  if (value === true || value === "True") return "Sí";
  if (value === false || value === "False") return "No";
  if (rates.has(key) && Number.isFinite(Number(value))) return new Intl.NumberFormat("es", {
    style:"percent",maximumFractionDigits:2,
  }).format(Number(value));
  return typeof value === "number" ? value.toLocaleString("es",{maximumFractionDigits:5}) : String(value);
}

async function csvRows(id: string, filename: string) {
  const response = await fetch(file(id,filename));
  if (!response.ok) throw Error("Tabla no disponible");
  const split = (row: string) => (row.match(/("(?:[^"]|"")*"|[^,]*)(,|$)/g) ?? [])
    .filter((c,i,a) => c || i < a.length-1)
    .map((cell) => cell.replace(/,$/,"").replace(/^"(.*)"$/,"$1").replaceAll('""','"'));
  const [header,...rows] = (await response.text()).trim().split(/\r?\n/).map(split);
  return rows.map((row) => Object.fromEntries(header.map((key,i) => [key,row[i]])));
}

async function request<T>(query = "", body?: unknown): Promise<T> {
  const response = await fetch(`/api/lab${query}`, body === undefined ? undefined : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error ?? "Error de acceso");
  return data;
}

function Card({ title, children }: { title: string; children: ReactNode }) {
  return <section className="min-w-0 rounded-2xl border border-slate-800 bg-[#0d1219] p-4">
    <h2 className="mb-3 text-sm font-semibold text-slate-100">{title}</h2>{children}
  </section>;
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return <label className="block min-w-0 text-xs text-slate-300">{label}{children}</label>;
}

function Table({ rows }: { rows: Record<string, unknown>[] }) {
  const [sort, setSort] = useState<{ key: string; desc: boolean }>();
  const keys = [...new Set(rows.flatMap(Object.keys))];
  const sorted = sort ? [...rows].sort((a, b) => {
    const first = a[sort.key], second = b[sort.key];
    if (first == null || first === "") return second == null || second === "" ? 0 : 1;
    if (second == null || second === "") return -1;
    const numeric = Number.isFinite(Number(first)) && Number.isFinite(Number(second));
    const difference = numeric ? Number(first)-Number(second) :
      String(first).localeCompare(String(second), undefined, {numeric:true});
    return difference * (sort.desc ? -1 : 1);
  }) : rows;
  return rows.length ? <div className="max-h-96 overflow-auto">
    <table className="w-full text-left text-xs tabular-nums"><thead className="sticky top-0 bg-slate-900">
      <tr>{keys.map((key) => <th key={key} className="p-2"><button type="button" onClick={() =>
        setSort({ key, desc: sort?.key === key ? !sort.desc : false })}>{headings[key] ?? key}</button></th>)}</tr>
    </thead><tbody>{sorted.map((row, i) => <tr key={i} className="border-t border-slate-800">
      {keys.map((key) => <td key={key} className="p-2">{displayCell(key,row[key])}</td>)}
    </tr>)}</tbody></table>
  </div> : <p className="text-sm text-slate-400">Sin filas.</p>;
}

type PlotLine = { name: string; group?: string; color?: string; style?: "line" | "histogram" | "points"; points: { day: string; value: number }[] };
function Chart({ title, lines, candles = [], orders = [], reasons = [] }: {
  title: string; lines: PlotLine[]; candles?: Candle[]; orders?: Backtest["orders"]; reasons?: string[];
}) {
  const [zoom, setZoom] = useState(100);
  const [offset, setOffset] = useState(100);
  const [svg, setSvg] = useState<SVGSVGElement | null>(null);
  const dates = [...new Set([...candles.map((c) => c.day), ...lines.flatMap((l) => l.points.map((p) => p.day))])].sort();
  if (!dates.length) return null;
  const count = Math.max(2, Math.ceil(dates.length * zoom / 100));
  const start = Math.floor(Math.max(0, dates.length - count) * offset / 100);
  const window = dates.slice(start, start + count);
  const index = new Map(window.map((day, i) => [day, i]));
  const bars = candles.filter((bar) => index.has(bar.day));
  const visible = lines.map((line) => ({ ...line, points: line.points.filter((p) => index.has(p.day)) }));
  const values = [...bars.flatMap((bar) => [bar.low, bar.high]),
    ...(visible.some((line) => line.style === "histogram") ? [0] : []),
    ...orders.filter(([day]) => index.has(day)).map(([, , price]) => price),
    ...visible.flatMap((line) => line.points.map((point) => point.value))];
  const [lo, hi] = values.reduce(([low, high], value) =>
    [Math.min(low, value), Math.max(high, value)], [Infinity, -Infinity]);
  const x = (day: string) => 55 + (index.get(day) ?? 0) * 710 / Math.max(1, window.length - 1);
  const y = (value: number) => 225 - (value - lo) * 200 / (hi - lo || 1);
  const width = Math.max(.6, Math.min(7, 500/window.length));
  function png() {
    if (!svg) return;
    const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(svg)], { type: "image/svg+xml;charset=utf-8" }));
    const image = new Image();
    image.onload = () => {
      const canvas = document.createElement("canvas");
      canvas.width = 1560; canvas.height = 500;
      canvas.getContext("2d")?.drawImage(image, 0, 0, 1560, 500);
      const anchor = document.createElement("a");
      anchor.href = canvas.toDataURL(); anchor.download = title + ".png"; anchor.click();
      URL.revokeObjectURL(url);
    };
    image.onerror = () => URL.revokeObjectURL(url);
    image.src = url;
  }
  return <Card title={title}>
    <svg ref={setSvg} xmlns="http://www.w3.org/2000/svg" width="780" height="250" viewBox="0 0 780 250" className="h-auto w-full" role="img" aria-label={title}>
      <rect width="780" height="250" fill="#090e14" />
      {[lo, (lo+hi)/2, hi].map((value, i) => <g key={i}>
        <line x1="52" x2="770" y1={y(value)} y2={y(value)} stroke="#273448" />
        <text x="3" y={y(value)+4} fontSize="10" fill="#94a3b8">{value.toPrecision(4)}</text>
      </g>)}
      {bars.map((bar) => {
        const color = bar.close >= bar.open ? "#34d399" : "#fb7185";
        return <g key={bar.day}><line x1={x(bar.day)} x2={x(bar.day)} y1={y(bar.high)} y2={y(bar.low)} stroke={color}/>
          <rect x={x(bar.day)-width/2} y={Math.min(y(bar.open), y(bar.close))} width={width}
            height={Math.max(1, Math.abs(y(bar.open)-y(bar.close)))} fill={color}/></g>;
      })}
      {visible.map((line, i) => {
        const color = line.color ?? colors[i%colors.length];
        if (line.style === "histogram") return <g key={line.name}>{line.points.map((p) =>
          <rect key={p.day} x={x(p.day)-width/2} y={Math.min(y(0),y(p.value))} width={width}
            height={Math.abs(y(p.value)-y(0))} fill={color}/>)}</g>;
        if (line.style === "points") return <g key={line.name}>{line.points.map((p) =>
          <circle key={p.day} cx={x(p.day)} cy={y(p.value)} r="2" fill={color}/>)}</g>;
        return <polyline key={line.name} fill="none" stroke={color}
          strokeWidth="1.7" points={line.points.map((p) => `${x(p.day)},${y(p.value)}`).join(" ")} />;
      })}
      {orders.map(([day, side, price],i) => index.has(day) && <circle key={i} cx={x(day)} cy={y(price)}
        r="4" fill={(reasons.length ? reasons[i] === "entry" : side === "buy") ? "#22d3ee" : "#fb7185"}>
        <title>{day} · {side} · {reasons[i]} · {price}</title></circle>)}
      <text x="55" y="244" fontSize="11" fill="#94a3b8">{window[0]}</text>
      <text x="763" y="244" textAnchor="end" fontSize="11" fill="#94a3b8">{window.at(-1)}</text>
    </svg>
    <div className="mt-2 flex flex-wrap gap-3 text-xs">
      {lines.map((l,i) => <span key={l.name} style={{ color: l.color ?? colors[i%colors.length] }}>{l.name}</span>)}
      {candles.length > 0 && <span className="text-slate-400">Entradas en cian · salidas en rosa</span>}
      <label>Zoom <input type="range" min="5" max="100" value={zoom} onChange={(e) => setZoom(+e.target.value)}/></label>
      <label>Posición <input type="range" value={offset} onChange={(e) => setOffset(+e.target.value)}/></label>
      <button className={button} type="button" onClick={png}>PNG</button>
    </div>
  </Card>;
}

function curveLine(name: string, data: Backtest, key: Exclude<keyof Curve, "day">) {
  return { name, points: data.curve.map((row) => ({day: row.day, value: row[key]})) };
}

export function ResearchWorkspace({ section, openBacktest, openResearch }: { section: Section; openBacktest: () => void; openResearch: () => void }) {
  const [catalog, setCatalog] = useState<Strategy[]>([]);
  const [saved, setSaved] = useState<Saved[]>([]);
  const [datasets, setDatasets] = useState<Record<string, unknown>[]>([]);
  const [pine, setPine] = useState<Record<string, unknown>[]>([]);
  const [name, setName] = useState("sma");
  const [symbol, setSymbol] = useState("BTCUSDT");
  const [interval, setIntervalValue] = useState("1d");
  const [market, setMarket] = useState("spot");
  const [start, setStart] = useState("2020-01-01");
  const [end, setEnd] = useState("2026-01-01");
  const [holdout, setHoldout] = useState("2024-01-01");
  const [folds, setFolds] = useState("2022-01-01,2023-01-01");
  const [capital, setCapital] = useState(10000);
  const [allocation, setAllocation] = useState(100);
  const [fee, setFee] = useState(.15);
  const [slippage, setSlippage] = useState(5);
  const [offline, setOffline] = useState(true);
  const [studySource, setStudySource] = useState<Record<string, unknown>>({});
  const [params, setParams] = useState<Params>({});
  const [strategyGrids, setStrategyGrids] = useState<Record<string, Record<string, string>>>({});
  const [chosen, setChosen] = useState(["sma", "cross"]);
  const [selectionMode, setSelectionMode] = useState("common");
  const [fixedParams, setFixedParams] = useState<Record<string,Params>>({});
  const [training, setTraining] = useState<Record<string,string>[]>([]);
  const [evaluation, setEvaluation] = useState<Record<string,string>[]>([]);
  const [rankingFor, setRankingFor] = useState("");
  const [plan, setPlan] = useState("");
  const [assets, setAssets] = useState(["BTCUSDT"]);
  const [source, setSource] = useState("");
  const [views, setViews] = useState<Partial<Record<Section, Saved>>>({});
  const [latest, setLatest] = useState<Partial<Record<Section, string>>>({});
  const [jobSection, setJobSection] = useState<Section>("Backtesting");
  const [comparison, setComparison] = useState<Record<string, Backtest>>({});
  const [backtests, setBacktests] = useState<Record<string,Backtest>>({});
  const [jobId, setJobId] = useState("");
  const [loadingBacktest, setLoadingBacktest] = useState("");
  const [job, setJob] = useState<Job>();
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [filter, setFilter] = useState("");
  const [distribution, setDistribution] = useState<Record<string, unknown>[]>([]);
  const [studyLines, setStudyLines] = useState<Record<string, { equity: PlotLine[]; drawdown: PlotLine[] }>>({});
  const strategy = catalog.find((item) => item.id === name);
  const current = views[section];
  const backtest = backtests[views.Backtesting?.id ?? "imported"];
  const selected = current?.id ?? "";
  const busy = Boolean(jobId);
  const [showInternal, setShowInternal] = useState(false);
  const [kindFilter, setKindFilter] = useState("");
  const [assetFilter, setAssetFilter] = useState("");
  const [strategyFilter, setStrategyFilter] = useState("");
  const [intervalFilter, setIntervalFilter] = useState("");
  const [periodFilter, setPeriodFilter] = useState("");
  const backtesting = section === "Backtesting";
  const study = section === "Investigación" || section === "Optimización";
  const costs = { fee: fee/100, slippage_bps: slippage, allocation: allocation/100, reserve: .01 };
  const activeParams = Object.fromEntries((strategy?.parameters ?? []).map((p) => [p.key, params[p.key] ?? p.default]));
  const grids = strategyGrids[name] ?? {};

  function refresh() {
    return Promise.all([
      request<Strategy[]>("?action=catalog").then(setCatalog),
      request<Saved[]>().then(setSaved),
      request<Record<string, unknown>[]>("?action=datasets").then(setDatasets),
      request<Record<string, unknown>[]>("?action=pine_references").then(setPine),
    ]);
  }

  useEffect(() => { void refresh().catch((e) => setError(e.message)); }, []);
  const rankingId = study && current?.files.includes("ranking.csv") ? current.id : "";
  useEffect(() => {
    if (!rankingId) return;
    let active = true;
    void Promise.all([csvRows(rankingId,"ranking.csv"),csvRows(rankingId,"results.csv")]).then(([rows,all]) => {
      if (active) {
        setDistribution(rows); setTraining(all.filter((r) => r.stage === "train"));
        setEvaluation(all.filter((r) => ["original_train","original_final","final","walk_oos"].includes(r.stage)));
        setRankingFor(rankingId);
      }
    }).catch((e) => { if (active) setError(e.message); });
    return () => {active = false;};
  }, [rankingId]);
  useEffect(() => {
    if (!jobId) return;
    let active = true;
    let pending = false;
    const poll = async () => {
      if (pending) return;
      pending = true;
      try {
        const next = await request<Job>(`?action=job&id=${jobId}`);
        if (!active) return;
        setJob(next);
        if (next.status !== "running") {
          if (next.status === "done") {
            if (typeof next.result === "string") {
              if (next.result !== jobId) throw Error("El trabajo devolvió un identificador distinto");
              const entry = await request<Saved>(`?action=experiment&id=${jobId}`);
              const data = entry.kind === "Backtesting" ?
                await request<Backtest>(`?action=file&id=${jobId}&file=backtest.json`) : undefined;
              if (!active) return;
              if (data) setBacktests((old) => ({...old,[jobId]:{...data,resultId:jobId}}));
              setViews((old) => ({...old, [entry.kind]:entry}));
              setLatest((old) => ({...old, [entry.kind]:jobId}));
              setSaved((old) => [entry, ...old.filter((item) => item.id !== entry.id)]);
            }
            void refresh().catch((e) => setError(`Resultado cargado. No se pudo actualizar la biblioteca: ${e.message}`));
          }
          setJobId("");
        }
      } catch (e) {
        if (active) { setError(String(e)); setJobId(""); setJob(undefined); }
      } finally { pending = false; }
    };
    const timer = setInterval(() => void poll(), 450);
    void poll();
    return () => { active = false; clearInterval(timer); };
  }, [jobId]);

  async function submit(action: string, config: unknown, destination = section) {
    setError(""); setNotice("");
    try {
      if (action === "import" || action === "pine") {
        const key = await request<string>("", {action, config});
        setNotice(`Guardado · ${key}`);
        await refresh();
        return;
      }
      const payload = (action === "study" || action === "backtest") ? { ...(config as object), kind: destination } : config;
      const result = await request<{ id: string }>("", {action, config: payload});
      setJobSection(destination);
      setJob({ status: "running", log: "" }); setJobId(result.id);
    } catch (e) { setError(String(e)); }
  }

  function gridFor(id: string) {
    return Object.fromEntries(Object.entries(strategyGrids[id] ?? {}).filter(([, value]) => value.trim()).map(([key,value]) => {
      const spec = catalog.find((s) => s.id === id)?.parameters.find((p) => p.key === key);
      if (spec?.type === "choice" || spec?.type === "boolean") {
        const list = [...new Set(value.split(",").map((part) => part.trim()))];
        if (spec.type === "choice" && list.every((part) => spec.options?.includes(part))) return [key,list];
        if (spec.type === "boolean" && list.every((part) => part === "true" || part === "false")) return [key,list.map((p) => p === "true")];
        throw Error(`Rejilla inválida: ${key}`);
      }
      const range = value.split(":").map(Number);
      if (range.length === 3 && range[2] > 0 && range[1] >= range[0] && (range[1]-range[0])/range[2] < 100) {
        return [key,Array.from({length:Math.floor((range[1]-range[0])/range[2]+1e-9)+1},
          (_,i) => Number((range[0]+range[2]*i).toPrecision(12)))];
      }
      const values = [...new Set(value.split(",").map((part) => part.trim() ? Number(part) : NaN))];
      if (values.some((x) => !Number.isFinite(x))) throw Error(`Rejilla inválida: ${key}`);
      return [key,values];
    }));
  }

  function studyConfig() {
    const selectedNames = section === "Optimización" ? [name] : chosen;
    const selectedAssets = section === "Optimización" ? [symbol] : assets;
    const dateStart = new Date(`${start}T00:00:00Z`);
    dateStart.setUTCDate(dateStart.getUTCDate() - Math.ceil(600/barsPerDay[interval]));
    const dataStart = [dateStart.toISOString().slice(0,10), selectedAssets.some((asset) => asset !== "BTCUSDT") ? "2020-10-01" : "2017-08-17"].sort().at(-1);
    const mode = section === "Optimización" ? "common" : selectionMode;
    return {start, end, interval, market, data_start: dataStart, holdout_start: holdout,
      selection_mode: mode, fixed_params: mode === "fixed" ? Object.fromEntries(selectedNames.filter((id) => fixedParams[id]).map((id) => [id,fixedParams[id]])) : {},
      folds: [...folds.split(",").map((value) => value.trim()).filter(Boolean), holdout],
      capital, costs, offline, symbols: selectedAssets, strategies:
        Object.fromEntries(selectedNames.map((id) => [id, mode === "fixed" ? {} : gridFor(id)])),
      stress: studySource.stress ?? [{fee: fee/100 * 2, slippage_bps: slippage * 3}],
      min_trades: studySource.min_trades ?? 3};
  }

  const preview = (() => {
    if (!study || !catalog.length) return "";
    try { return JSON.stringify(studyConfig()); } catch { return ""; }
  })();
  useEffect(() => {
    if (!preview) return;
    let active = true;
    const timeout = setTimeout(() => {
      void request<{backtests:number; combinations:Record<string,number>; mayer_conditional:boolean}>("", {action:"plan",config:JSON.parse(preview)})
        .then((result) => { if (active) setPlan(`${result.backtests} pruebas previstas · ${Object.entries(result.combinations).map(([k,v]) => `${k}: ${v}`).join(" · ")}${result.mayer_conditional ? " · Mayer sujeto a reproducción" : ""}`); })
        .catch((e) => {if (active) setPlan(e.message);});
    }, 350);
    return () => {active = false;clearTimeout(timeout);};
  }, [preview]);

  function launch(event: FormEvent) {
    event.preventDefault();
    const invalid = dateError();
    if (invalid) {setError(invalid); return;}
    if (backtesting) {
      void submit("backtest", {strategy: name, symbol, start, end, interval, market, capital, params: activeParams, offline, costs});
      return;
    }
    try { void submit("study", studyConfig()); }
    catch (e) { setError(String(e)); }
  }

  const activeAssets = section === "Investigación" ? assets : [symbol];
  const warmupDays = Math.ceil(600/barsPerDay[interval]);
  function shift(day: string, days: number) {
    const stamp = new Date(`${day}T00:00:00Z`);
    stamp.setUTCDate(stamp.getUTCDate()+days);
    return stamp.toISOString().slice(0,10);
  }
  const ranges = activeAssets.map((id) => {
    const item = datasets.find((row) => row.symbol === id && row.interval === interval);
    const windows = (item?.windows ?? []) as {start:string;end:string}[];
    return [...windows].sort((a,b) => (Date.parse(b.end)-Date.parse(b.start))-(Date.parse(a.end)-Date.parse(a.start)))[0];
  });
  const commonStart = ranges.length && ranges.every(Boolean) ? shift(ranges.map((r) => r.start).sort().at(-1)!,warmupDays) : "";
  const commonEnd = commonStart ? ranges.map((r) => r.end).sort()[0] : "";
  function applyRange(from: string, until: string) {
    setStart(from);setEnd(until);
    if (study) {
      const days = Math.floor((Date.parse(until)-Date.parse(from))/86400000);
      setHoldout(shift(from,Math.floor(days*.75)));setFolds(shift(from,Math.floor(days*.5)));
    }
  }
  function dateError() {
    const days = (Date.parse(end)-Date.parse(start))/86400000;
    if (!(days >= 2) || end > new Date().toISOString().slice(0,10)) return "Elige al menos dos días cerrados y un fin posterior al inicio.";
    if (!activeAssets.length) return "Selecciona un activo.";
    if ((days+warmupDays)*barsPerDay[interval] > 300000) return "El rango con calentamiento supera 300.000 velas.";
    if (offline && (!commonStart || start < commonStart || end > commonEnd)) {
      // Short archive windows can still cover low-warmup strategies. Python is authoritative.
      if (!ranges.every((r) => r && start >= r.start && end <= r.end))
        return "Los manifiestos de caché no cubren el intervalo solicitado. Descarga los datos o desactiva la caché exclusiva.";
    }
    if (study && !(start < holdout && holdout < end)) return "La prueba final debe empezar dentro del período analizado.";
    return "";
  }

  function loadConfig(config: Record<string, unknown>) {
    setIntervalValue(intervals.includes(String(config.interval)) ? String(config.interval) : "1d");
    setMarket(config.market === "short_sim" ? "short_sim" : "spot");
    if (Array.isArray(config.symbols) && config.strategies && Array.isArray(config.folds)) {
      setStudySource(config);
      setSelectionMode(typeof config.selection_mode === "string" ? config.selection_mode : "common");
      setFixedParams((config.fixed_params ?? {}) as Record<string,Params>);
      const names = Object.keys(config.strategies);
      setChosen(names); setAssets(config.symbols as string[]);
      setName(names[0] ?? "sma"); setSymbol(String(config.symbols[0]));
      setStart(String(config.start)); setEnd(String(config.end)); setHoldout(String(config.holdout_start));
      setFolds(config.folds.slice(0,-1).join(","));
      setStrategyGrids(Object.fromEntries(Object.entries(config.strategies).map(([id,grid]) =>
        [id,Object.fromEntries(Object.entries(grid as Record<string, number[]>).map(([k,v]) => [k,v.join(",")]))])));
      const c = config.costs as typeof costs | undefined;
      setFee((c?.fee ?? .0015)*100); setSlippage(c?.slippage_bps ?? 5); setAllocation((c?.allocation ?? 1)*100);
      setCapital(Number(config.capital ?? 10000));
      setNotice("Campos del estudio cargados. Abre Investigación para revisarlos. Para una reproducción exacta, usa el botón Repetir configuración guardada.");
      return;
    }
    if (!catalog.some((item) => item.id === config.strategy)) { setError("La estrategia de esta configuración no está disponible."); return; }
    if (!config.costs || !config.params || !symbols.includes(String(config.symbol))) {
      setError("La configuración requiere activo, costes y parámetros."); return;
    }
    setName(String(config.strategy)); setSymbol(String(config.symbol)); setParams(config.params as Params);
    setStart(String(config.start)); setEnd(String(config.end)); setCapital(Number(config.capital));
    const c = config.costs as typeof costs; setFee(c.fee * 100); setSlippage(c.slippage_bps);
    setAllocation((c.allocation ?? 1)*100); openBacktest();
  }

  const namesOf = (entry: Saved) => (entry.config.strategy ? [String(entry.config.strategy)] :
    Object.keys(entry.config.strategies ?? {})).map((id) => catalog.find((s) => s.id === id)?.name ?? id).join(", ");
  const labelOf = (entry: Saved) => entry.name || namesOf(entry) || entry.kind;
  const filtered = saved.filter((entry) => (showInternal || !entry.internal) &&
    (section === "Comparador" ? !kindFilter || kindFilter === entry.kind : section === entry.kind) &&
    (section !== "Comparador" || (
      (!assetFilter || String(entry.config.symbol ?? entry.config.symbols).split(",").includes(assetFilter)) &&
      (!strategyFilter || entry.config.strategy === strategyFilter || Object.keys(entry.config.strategies ?? {}).includes(strategyFilter)) &&
      (!intervalFilter || (entry.config.interval ?? "1d") === intervalFilter) &&
      (!periodFilter || String(entry.config.start) <= periodFilter && String(entry.config.end) > periodFilter))) &&
    `${labelOf(entry)} ${namesOf(entry)} ${entry.kind} ${JSON.stringify(entry.config)}`.toLowerCase().includes(filter.toLowerCase()));
  const compared = saved.filter((entry) => comparison[entry.id] || studyLines[entry.id]);
  function exportCompare() {
    const format = (v: unknown) => '"' + String(v ?? "").replaceAll('"','""') + '"';
    const data = [["Experimento","Serie","Fecha","Patrimonio","Drawdown"]];
    for (const [id,b] of Object.entries(comparison)) {
      for (const row of b.curve) data.push([id,"Estrategia",row.day,String(row.equity),String(row.drawdown)],
        [id,"Buy and Hold",row.day,String(row.baseline),String(row.baseline_drawdown)]);
    }
    for (const [id,lines] of Object.entries(studyLines)) {
      lines.equity.forEach((line,i) => line.points.forEach((p,j) =>
        data.push([id,line.name,p.day,String(p.value),String(lines.drawdown[i]?.points[j]?.value ?? "")])));
    }
    const url = URL.createObjectURL(new Blob([data.map((row) => row.map(format).join(",")).join("\n")],{type:"text/csv;charset=utf-8"}));
    const link = document.createElement("a");link.href=url;link.download="comparacion.csv";link.click();
    setTimeout(() => URL.revokeObjectURL(url),1000);
  }
  async function showSaved(id: string) {
    setDistribution([]); setError("");
    const entry = saved.find((item) => item.id === id);
    setViews((old) => ({...old, [section]: entry}));
    if (section === "Backtesting" && entry) {
      setLoadingBacktest(id);
      try {
        const data = await request<Backtest>(`?action=file&id=${encodeURIComponent(id)}&file=backtest.json`);
        setBacktests((old) => ({...old,[id]:{...data,resultId:id}}));
      } catch (e) { setError(String(e)); }
      finally { setLoadingBacktest((old) => old === id ? "" : old); }
    }
  }
  return <div className="space-y-4">
    {error && <p role="alert" className="rounded-lg border border-rose-900 p-3 text-rose-300">{error}</p>}
    {notice && <p role="status" className="text-emerald-300">{notice}</p>}
    {job && <Card title={`${jobSection} · ${({running:"en curso", done:"terminada", failed:"fallida", cancelled:"cancelada"} as Record<string,string>)[job.status]}`}>
      <pre aria-live="polite" className="whitespace-pre-wrap text-xs text-slate-300">{job.log || "Preparando ejecución…"}</pre>
      {busy && <button className={button} onClick={() => void request("", {action:"cancel",id:jobId}).catch((e) => setError(e.message))}>Cancelar</button>}
    </Card>}
    {(backtesting || study) && <div className="grid items-start gap-4 lg:grid-cols-[270px_minmax(0,1fr)]">
      <Card title={section}>
        <form className="space-y-3" onSubmit={launch}>
          <Field label={section === "Investigación" ? "Estrategia cuya rejilla se editará" : "Estrategia"}>
            <select className={input} value={name} onChange={(e) => {
              const next = e.target.value;
              setName(next);setParams({});
              if (catalog.find((item) => item.id === next)?.requiresShort) setMarket("short_sim");
            }}>
              {catalog.filter((s) => backtesting || s.id !== "hold").map((s) => <option key={s.id} value={s.id}>{s.name} · {s.version}</option>)}
            </select>
          </Field>
          <Field label="Activo"><select className={input} value={symbol} onChange={(e) => setSymbol(e.target.value)}>
            {symbols.map((id) => <option key={id}>{id}</option>)}</select></Field>
          <Field label="Temporalidad"><select className={input} value={interval} onChange={(e) => setIntervalValue(e.target.value)}>
            {intervals.map((tf) => <option key={tf}>{tf}</option>)}</select></Field>
          {(study || strategy?.advanced) && <Field label="Modelo de ejecución">
            <select className={input} value={market} onChange={(e) => setMarket(e.target.value)}>
              <option value="spot">Spot long</option><option value="short_sim">Short simulado</option>
            </select>
          </Field>}
          {section === "Investigación" && <>
            <Field label="Modalidad"><select className={input} value={selectionMode} onChange={(e) => setSelectionMode(e.target.value)}>
              <option value="fixed">Configuraciones fijas</option><option value="common">Optimización común</option>
              <option value="independent">Optimización por activo</option>
            </select></Field>
            <p className="text-xs text-slate-400">{selectionMode === "fixed" ? "Usa parámetros transferidos o los originales en cada ventana." :
              selectionMode === "common" ? "Elige por Calmar de entrenamiento agregado entre activos." : "Elige por separado con el entrenamiento de cada activo."}</p>
            {[{label:"Estrategias ejecutables", choices:catalog.filter((s) => s.id !== "hold").map((s) => [s.id,s.name]),
              values:chosen,set:setChosen}, {label:"Activos del estudio",choices:symbols.map((s) => [s,s]),values:assets,set:setAssets}]
              .map(({label,choices,values,set}) => <fieldset key={label} className="space-y-1 text-xs">
                <legend>{label}</legend>
                <button className={button} type="button" onClick={() => set(values.length === choices.length ? [] : choices.map(([id]) => id))}>Seleccionar / deseleccionar todo</button>
                {choices.map(([id,label]) => <label key={id} className="block"><input type="checkbox" checked={values.includes(id)}
                  onChange={(e) => set(e.target.checked ? [...values,id] : values.filter((x) => x !== id))}/> {label}</label>)}
              </fieldset>)}
          </>}
          <Field label="Inicio"><input required type="date" className={input} value={start} onChange={(e) => setStart(e.target.value)}/></Field>
          <Field label="Fin exclusivo"><input required type="date" className={input} value={end} onChange={(e) => setEnd(e.target.value)}/></Field>
          <div className="space-y-2 text-xs text-slate-400">
            <p>Origen: Binance Spot. Los manifiestos locales certifican rangos descargados, no la cobertura total del origen.</p>
            <p>Caché: {activeAssets.map((id,i) => ranges[i] ? `${id} ${ranges[i].start} → ${ranges[i].end}` : `${id} sin manifiesto`).join(" · ")}</p>
            <p>Prehistórico solicitado: hasta 600 velas ({warmupDays} días). Rango común efectivo: {commonStart && commonStart < commonEnd ? `${commonStart} → ${commonEnd}` : "sin rango común confirmado"}.</p>
            {commonStart && commonStart < commonEnd && [0,1,3,5].map((years) => {
              const from = years ? shift(commonEnd,-365*years) : commonStart;
              if (from < commonStart) return null;
              return <button key={years} className={button} type="button" onClick={() => applyRange(from,commonEnd)
              }>{years ? `Últimos ${years} a.` : "Máximo común en caché"}</button>;
            })}
          </div>
          {study && <>
            <Field label="Inicio de prueba reservada"><input required type="date" className={input} value={holdout} onChange={(e) => setHoldout(e.target.value)}/></Field>
            <Field label="Inicios de validación walk-forward"><input required className={input} value={folds} onChange={(e) => setFolds(e.target.value)}/></Field>
          </>}
          {([["Capital",capital,setCapital,1,1e9,1], ["Tamaño (%)",allocation,setAllocation,.01,100,.01],
            ["Comisión (%)",fee,setFee,0,10,.01], ["Deslizamiento (pb)",slippage,setSlippage,0,1000,1]] as const).map(([label,value,set,min,max,step]) =>
            <Field key={label} label={label}><input required className={input} type="number" value={value}
              min={min} max={max} step={step} onChange={(e) => set(e.target.valueAsNumber)}/></Field>)}
          {section === "Investigación" && selectionMode === "fixed" && <p className="text-xs">Parámetros transferidos: {JSON.stringify(fixedParams)}</p>}
          {(section !== "Investigación" || selectionMode !== "fixed") && strategy?.parameters.map((p) => <Field key={p.key} label={study ? `${p.name ?? p.key} · rejilla` : p.name ?? p.key}>
            {p.description && <span className="block text-slate-400">{p.description}</span>}
            {study ? <input className={input} placeholder={p.optimization?.join(",") || String(p.default)} value={grids[p.key] ?? ""}
              onChange={(e) => setStrategyGrids({...strategyGrids,[name]:{...grids,[p.key]:e.target.value}})}/> :
              p.type === "boolean" ? <input className="ml-2" type="checkbox" checked={Boolean(activeParams[p.key])}
                onChange={(e) => setParams({...params,[p.key]:e.target.checked})}/> :
              p.type === "choice" ? <select className={input} value={String(activeParams[p.key])}
                onChange={(e) => setParams({...params,[p.key]:e.target.value})}>
                {p.options?.map((option) => <option key={option}>{option}</option>)}</select> :
              <input required className={input} type="number" value={Number(activeParams[p.key])} min={p.min} max={p.max}
                step={p.step ?? (p.type === "integer" ? 1 : "any")}
                onChange={(e) => setParams({...params,[p.key]:e.target.valueAsNumber})}/>}
          </Field>)}
          {study && <button className={button} type="button" disabled={busy} onClick={() => {
            setNotice(""); setError("");
            try {
              void request<{backtests:number; combinations:Record<string,number>; mayer_conditional:boolean}>("", {action:"plan",config:studyConfig()})
                .then((plan) => setNotice(`${plan.backtests} backtests previstos · ${Object.entries(plan.combinations).map(([k,v]) => `${k}: ${v}`).join(" · ")}${plan.mayer_conditional ? " · Mayer sujeto a reproducción" : ""}`))
                .catch((e) => setError(e.message));
            } catch (e) { setError(String(e)); }
          }}>Calcular combinaciones y backtests</button>}
          {study && preview && <p className="text-xs text-slate-300" aria-live="polite">{plan}. Incluye referencias, ventanas walk-forward, prueba final y escenarios de costes.</p>}
          <label className="flex items-center gap-2 text-xs"><input type="checkbox" checked={offline} onChange={(e) => setOffline(e.target.checked)}/> Usar solo caché</label>
          <p className="text-xs text-slate-400">Desactiva la caché exclusiva para descargar datos faltantes de Binance.</p>
          <button disabled={busy || !strategy} className={button}>Ejecutar {backtesting ? "backtest" : "estudio"}</button>
        </form>
      </Card>
      <div className="space-y-4">
        {(current || (backtesting && backtest && !backtest.resultId)) && <Card title={current ?
          `${labelOf(current)} · ${latest[section] === current.id ? "Resultado del último trabajo" : "Experimento guardado"}` : "Backtest importado"}>
          {(() => {
            const c = current?.config ?? backtest!.config;
            const cCosts = (c.costs ?? {}) as Record<string, number>;
            return <div className="space-y-2 text-sm text-slate-300">
              <p>{String(c.symbol ?? c.symbols)} · {String(c.interval ?? "1d")} · {String(c.start)} → {String(c.end)} (exclusivo)</p>
              <p>Capital {String(c.capital ?? 10000)} · Comisión {(cCosts.fee ?? .0015)*100}% · Deslizamiento {cCosts.slippage_bps ?? 5} pb · {c.market === "short_sim" ? "Short simulado" : "Spot long"}</p>
              <p>Versión y parámetros <code className="break-all">{JSON.stringify(c.strategy_versions ?? c.version ?? "sin registrar")} · {JSON.stringify(c.params ?? c.fixed_params ?? c.strategies)}</code></p>
              {current && <details><summary>Identificador y metadatos</summary><p>{current.id} · {current.kind} · Terminado · {new Date(current.updated).toLocaleString("es")}</p>
                <p className="break-all">SHA-256 de la configuración: {current.sha256}</p>
                {current.config.planned_combinations != null && <p>Combinaciones previstas: {JSON.stringify(current.config.planned_combinations)}</p>}</details>}
            </div>;
          })()}
        </Card>}
        {backtesting && backtest && backtest.resultId === current?.id ? <>
          <Card title="Métricas"><Table rows={[{serie:"Estrategia", ...backtest.metrics}, {serie:"Buy and Hold", ...backtest.benchmark}]}/></Card>
          <Chart title="Velas y ejecuciones" candles={backtest.candles} orders={backtest.orders} reasons={backtest.order_reasons} lines={backtest.indicators ?? []}/>
          {[...new Set(backtest.oscillators?.map((line) => line.group ?? "Osciladores"))].map((group) =>
            <Chart key={group} title={group} lines={backtest.oscillators?.filter((line) => (line.group ?? "Osciladores") === group) ?? []}/>)}
          <Chart title="Patrimonio" lines={[curveLine("Estrategia",backtest,"equity"),curveLine("Buy and Hold",backtest,"baseline")]}/>
          <Chart title="Drawdown" lines={[curveLine("Estrategia",backtest,"drawdown"),curveLine("Buy and Hold",backtest,"baseline_drawdown")]}/>
          <Card title="Operaciones cerradas"><Table rows={backtest.trades}/></Card>
        </> : study && current?.files.includes("report.html") ? <>
          <Card title={current.config.selection_mode === "fixed" ? "Evaluación de parámetros fijos" : "Selección de entrenamiento y evaluación posterior"}><Table rows={rankingFor === current.id ? distribution : []}/></Card>
          <Card title="Original, walk-forward y prueba final">
            <Table rows={rankingFor === current.id ? evaluation.map((row) => ({...row,stage:({
              original_train:"Original · entrenamiento",original_final:"Original · prueba final",
              final:"Configuración evaluada · prueba final",walk_oos:"Validación walk-forward",
            } as Record<string,string>)[row.stage]})) : []}/>
          </Card>
          <Card title="Todas las configuraciones evaluadas en entrenamiento">
            <Table rows={rankingFor === current.id ? training : []}/>
            <select className={input} aria-label="Abrir configuración de entrenamiento" value="" onChange={(e) => {
              if (!e.target.value) return;
              const row = training[Number(e.target.value)];
              loadConfig({...current.config,strategy:row.strategy,symbol:row.symbol,params:JSON.parse(row.params),
                start:row.start,end:row.end,capital:current.config.capital ?? 10000,costs:current.config.costs ?? {fee:.0015,slippage_bps:5}});
            }}><option value="">Abrir configuración en Backtesting</option>
              {(rankingFor === current.id ? training : []).map((r,i) => <option key={i} value={i}>{r.strategy} · {r.symbol} · {r.params}</option>)}</select>
            {(rankingFor === current.id ? distribution : []).filter((r) => r.strategy !== "hold").map((r,i) => <button key={i} className={button} onClick={() => {
              setChosen([String(r.strategy)]);setName(String(r.strategy));setSelectionMode("fixed");
              setAssets((current.config.symbols as string[]) ?? ["BTCUSDT"]);
              setStart(String(current.config.start));setEnd(String(current.config.end));setHoldout(String(current.config.holdout_start));
              setFolds((current.config.folds as string[]).slice(0,-1).join(","));
              setIntervalValue(String(current.config.interval ?? "1d"));
              const copied = (current.config.costs ?? {}) as Record<string,number>;
              setCapital(Number(current.config.capital ?? 10000));setFee((copied.fee ?? .0015)*100);
              setSlippage(copied.slippage_bps ?? 5);setAllocation((copied.allocation ?? 1)*100);
              setMarket(String(current.config.market ?? "spot"));setStudySource(current.config);
              setFixedParams({[String(r.strategy)]:JSON.parse(String(r.params))});openResearch();
            }}>Validar {String(r.strategy)} como configuración fija</button>)}
          </Card>
          <iframe key={current.id} title="Informe de investigación" sandbox="" className="h-[760px] w-full rounded-xl border border-slate-800"
            src={file(current.id,"report.html")}/></> : <Card title="Resultados"><p className="text-sm text-slate-400">{loadingBacktest && loadingBacktest === current?.id ? "Cargando experimento guardado…" : "Los resultados aparecerán aquí al terminar la ejecución."}</p></Card>}
      </div>
    </div>}
    {section === "Estrategias" && <div className="grid gap-4 lg:grid-cols-2">
      <div className="space-y-4">
        <Card title="Biblioteca"><Table rows={catalog.map((s) => ({id:s.id, nombre:s.name, versión:s.version, descripción:s.description}))}/></Card>
        <Card title="Originales Pine del proyecto"><Table rows={pine}/></Card>
      </div>
      <Card title="Importar estrategia JSON o referencia Pine">
        <input type="file" accept=".json,.pine,.txt" aria-label="Archivo de estrategia" onChange={(e) => void e.target.files?.[0]?.text().then(setSource)}/>
        <textarea className={input} rows={10} value={source} onChange={(e) => setSource(e.target.value)} aria-label="Código de estrategia"/>
        <div className="flex gap-2">
          <button className={button} disabled={busy} onClick={() => {try {void submit("import",JSON.parse(source));} catch {setError("JSON inválido");}}}>Validar e importar JSON</button>
          <button className={button} disabled={busy} onClick={() => void submit("pine",{code:source})}>Archivar Pine como referencia</button>
        </div>
      </Card>
    </div>}
    {section === "Datos" && <>
      <Card title="Históricos Binance Spot">
        <Table rows={datasets.flatMap(({ symbol, interval, source, bytes, windows }) => (windows as Record<string, unknown>[]).length ?
          (windows as Record<string, unknown>[]).map((w) => ({symbol,interval,source,bytes,...w,estado:"Validado"})) : [{symbol,interval,source,bytes,estado:"Sin rango validado"}])}/>
      </Card>
      <Card title="Descargar o completar la caché"><form className="grid gap-3 sm:grid-cols-4" onSubmit={(e) => {
        e.preventDefault(); void submit("download",{symbol,start,end,interval});
      }}>
        <Field label="Activo"><select className={input} value={symbol} onChange={(e) => setSymbol(e.target.value)}>{symbols.map((s) => <option key={s}>{s}</option>)}</select></Field>
        <Field label="Temporalidad"><select className={input} value={interval} onChange={(e) => setIntervalValue(e.target.value)}>
          {intervals.map((tf) => <option key={tf}>{tf}</option>)}</select></Field>
        <Field label="Inicio"><input required className={input} type="date" value={start} onChange={(e) => setStart(e.target.value)}/></Field>
        <Field label="Fin exclusivo"><input required className={input} type="date" value={end} onChange={(e) => setEnd(e.target.value)}/></Field>
        <button className={button} disabled={busy}>Descargar</button>
      </form></Card>
    </>}
    {section !== "Estrategias" && section !== "Datos" && <Card title="Experimentos guardados">
      <Field label="Filtrar por nombre, activo, fechas o configuración"><input className={input} value={filter} onChange={(e) => setFilter(e.target.value)}/></Field>
      {section === "Comparador" && <Field label="Tipo de experimento"><select className={input} value={kindFilter} onChange={(e) => setKindFilter(e.target.value)}>
        <option value="">Todos</option>{["Backtesting","Optimización","Investigación"].map((kind) => <option key={kind}>{kind}</option>)}
      </select></Field>}
      {section === "Comparador" && <div className="grid gap-2 sm:grid-cols-4">
        <Field label="Estrategia"><select className={input} value={strategyFilter} onChange={(e) => setStrategyFilter(e.target.value)}>
          <option value="">Todas</option>{catalog.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </select></Field>
        <Field label="Activo"><select className={input} value={assetFilter} onChange={(e) => setAssetFilter(e.target.value)}>
          <option value="">Todos</option>{symbols.map((s) => <option key={s}>{s}</option>)}
        </select></Field>
        <Field label="Temporalidad"><select className={input} value={intervalFilter} onChange={(e) => setIntervalFilter(e.target.value)}>
          <option value="">Todas</option>{intervals.map((s) => <option key={s}>{s}</option>)}
        </select></Field>
        <Field label="Fecha incluida en el período"><input className={input} type="date" value={periodFilter} onChange={(e) => setPeriodFilter(e.target.value)}/></Field>
      </div>}
      <label className="text-xs"><input type="checkbox" checked={showInternal} onChange={(e) => setShowInternal(e.target.checked)}/> Mostrar pruebas internas</label>
      <select aria-label="Experimento guardado" className={input} value={selected} onChange={(e) => void showSaved(e.target.value)}>
        <option value="">Selecciona un resultado</option>
        {filtered.map((entry) => <option key={entry.id} value={entry.id}>{labelOf(entry)} · {String(entry.config.symbol ?? entry.config.symbols)} · {String(entry.config.interval ?? "1d")} · {new Date(entry.updated).toLocaleString("es")}{entry.internal ? " · Prueba interna" : ""}</option>)}
      </select>
      <div className="mt-3 flex flex-wrap gap-2">
        {current && <>
          <button className={button} onClick={() => {
            const name = window.prompt("Nombre del experimento",current.name);
            if (name === null) return;
            void request("", {action:"rename",id:current.id,config:{name}}).then(() => {
              setViews((old) => ({...old,[section]:{...current,name:name.trim()}}));
              return refresh();
            }).catch((e) => setError(e.message));
          }}>Renombrar</button>
          <button className={button} onClick={() => {
            if (!window.confirm(`¿Eliminar «${labelOf(current)}» de la biblioteca?`)) return;
            void request("", {action:"delete",id:current.id}).then(() => {
              setViews((old) => Object.fromEntries(Object.entries(old).filter(([,v]) => v.id !== current.id)));
              setDistribution([]);
              return refresh();
            }).catch((e) => setError(e.message));
          }}>Eliminar</button>
          <button className={button} onClick={() => {
            loadConfig(current.config);
            if (current.kind !== "Backtesting") openResearch();
          }}>Duplicar configuración</button>
        </>}
        {current?.files.map((f) => <a className={button} key={f} href={file(current.id,f,f !== "report.html")} target={f === "report.html" ? "_blank" : undefined} rel="noreferrer">{f}</a>)}
        {current && <button className={button} disabled={busy} onClick={() => void submit(
          current.files.includes("backtest.json") ? "backtest" : "study", {...current.config, offline: true}, current.kind
        )}>Repetir configuración guardada</button>}
        {current?.files.includes("backtest.json") && <>
          <button className={button} onClick={() => {
            void request<Backtest>(`?action=file&id=${encodeURIComponent(current.id)}&file=backtest.json`).then((data) => {
              setViews((old) => ({...old, Backtesting:current}));
              setBacktests((old) => ({...old,[current.id]:{...data,resultId:current.id}})); loadConfig(data.config);
            }).catch((e) => setError(e.message));
          }}>Abrir en Backtesting</button>
          {section === "Comparador" && <button className={button} onClick={() => {
            void request<Backtest>(`?action=file&id=${encodeURIComponent(current.id)}&file=backtest.json`)
              .then((data) => setComparison((old) => ({...old,[current.id]:data}))).catch((e) => setError(e.message));
          }}>Añadir a comparación</button>}
        </>}
        {section === "Comparador" && current?.files.includes("ranking.csv") && <button className={button} onClick={() => {
          void csvRows(current.id,"ranking.csv").then((rows) => {
            setDistribution(rows);setRankingFor(current.id);
          }).catch((e) => setError(e.message));
        }}>Ver ranking</button>}
        {section === "Comparador" && current?.files.includes("curves.csv") && !current.files.includes("backtest.json") &&
          <button className={button} onClick={() => {
            void fetch(file(current.id,"curves.csv")).then(async (response) => {
              if (!response.ok) throw Error("Curvas no disponibles");
              const [header,...lines] = (await response.text()).trim().split(/\r?\n/);
              if (header !== "symbol,strategy,day,equity,drawdown") throw Error("Formato de curvas no compatible");
              const equity = new Map<string, PlotLine["points"]>();
              const drawdown = new Map<string, PlotLine["points"]>();
              for (const line of lines) {
                const [asset,strategy,day,value,dd] = line.split(",");
                const name = `${current.id} · ${asset} · ${strategy}`;
                if (!equity.has(name)) { equity.set(name,[]); drawdown.set(name,[]); }
                equity.get(name)?.push({day,value:Number(value)});
                drawdown.get(name)?.push({day,value:Number(dd)});
              }
              const format = (map: typeof equity) => [...map].map(([name,points]) => ({name,points}));
              setStudyLines((old) => ({...old,[current.id]:{equity:format(equity),drawdown:format(drawdown)}}));
            }).catch((e) => setError(e.message));
          }}>Añadir curvas del estudio</button>}
        <label className={button}>Cargar configuración JSON
          <input type="file" accept=".json" className="max-w-48" onChange={(e) => {
            void e.target.files?.[0]?.text().then((text) => loadConfig(JSON.parse(text))).catch(() => setError("Configuración inválida"));
          }}/>
        </label>
        <label className={button}>Consultar un backtest exportado
          <input type="file" accept=".json" className="max-w-48" onChange={(e) => {
            void e.target.files?.[0]?.text().then((text) => {
              const b = JSON.parse(text) as Backtest;
              if (!b.config || !b.metrics || !b.benchmark || ![b.curve,b.candles,b.orders,b.trades].every(Array.isArray) ||
                  !b.curve.length || !b.candles.length) throw Error("Resultado de backtest inválido");
              setViews((old) => ({...old, Backtesting:undefined}));
              setBacktests((old) => ({...old,imported:{...b,resultId:undefined}}));openBacktest();
            }).catch((e) => setError(e.message));
          }}/>
        </label>
      </div>
      {distribution.length > 0 && current && rankingFor === current.id && <div className="mt-3 space-y-3">
        <Table rows={distribution}/>
        {distribution.filter((row) => row.strategy !== "hold").map((row) => <button key={String(row.strategy)} className={button}
          onClick={() => loadConfig({...current.config, start:current.config.holdout_start, strategy:row.strategy,
            symbol:String(row.scope ?? "").split(" / ").filter(Boolean)[0] ?? (current.config.symbols as string[])[0], params:JSON.parse(String(row.params)), capital:current.config.capital ?? 10000,
            costs:current.config.costs ?? {fee:.0015,slippage_bps:5,allocation:1}})}>
          Abrir {String(row.strategy)} en Backtesting
        </button>)}
      </div>}
    </Card>}
    {section === "Comparador" && <>
      {compared.length > 0 && <Card title="Condiciones de comparación">
        {new Set(compared.map(({config:c,kind}) => JSON.stringify([kind === "Backtesting" ? c.start : c.holdout_start,c.end,c.costs,c.market ?? "spot",c.interval ?? "1d",c.capital ?? 10000]))).size > 1 &&
          <p className="text-sm text-amber-300">Las curvas usan fechas, costes o condiciones distintas. Compara los resultados con esa diferencia en cuenta.</p>}
        <Table rows={compared.map((entry) => ({Experimento:labelOf(entry),Tipo:entry.kind,Activo:String(entry.config.symbol ?? entry.config.symbols),
          Inicio:entry.kind === "Backtesting" ? entry.config.start : entry.config.holdout_start,Fin:entry.config.end,
          Temporalidad:entry.config.interval ?? "1d",Costes:JSON.stringify(entry.config.costs ?? {}),ID:entry.id}))}/>
        <button className={button} onClick={exportCompare}>Exportar comparación CSV</button>
      </Card>}
      {current?.files.includes("report.html") && <iframe title="Informe guardado" sandbox="" className="h-[620px] w-full" src={file(current.id,"report.html")}/>}
      {Object.keys(comparison).length > 0 && <>
        <Card title="Comparación guardada"><Table rows={Object.entries(comparison).map(([id,b]) => ({
          id, activo:b.config.symbol, estrategia:b.config.strategy, inicio:b.config.start, fin:b.config.end,...b.metrics}))}/>
          <button className={button} onClick={() => {setComparison({});setStudyLines({});}}>Limpiar comparación</button>
        </Card>
        <Chart title="Patrimonio comparado" lines={Object.entries(comparison).map(([id,b]) => curveLine(id,b,"equity"))}/>
        <Chart title="Drawdown comparado" lines={Object.entries(comparison).map(([id,b]) => curveLine(id,b,"drawdown"))}/>
      </>}
      {Object.keys(studyLines).length > 0 && <>
        <button className={button} onClick={() => setStudyLines({})}>Quitar curvas de estudios</button>
        <Chart title="Patrimonio de los estudios" lines={Object.values(studyLines).flatMap((data) => data.equity)}/>
        <Chart title="Drawdown de los estudios" lines={Object.values(studyLines).flatMap((data) => data.drawdown)}/>
      </>}
    </>}
  </div>;
}
