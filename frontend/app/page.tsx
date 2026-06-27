"use client";

import { useState, type ReactNode } from "react";

type Mode = "Histórico" | "Demo" | "Real";

const modes: Mode[] = ["Histórico", "Demo", "Real"];

const trades = [
  {
    date: "26 jun 2026 · 14:00",
    action: "Compra",
    price: "61.240,80 €",
    result: "Abierta",
    tone: "buy",
  },
  {
    date: "24 jun 2026 · 09:00",
    action: "Venta",
    price: "60.890,25 €",
    result: "+42,16 €",
    tone: "sell",
  },
  {
    date: "21 jun 2026 · 18:00",
    action: "Compra",
    price: "59.470,10 €",
    result: "—",
    tone: "buy",
  },
  {
    date: "18 jun 2026 · 11:00",
    action: "Venta",
    price: "58.915,40 €",
    result: "-11,28 €",
    tone: "loss",
  },
];

const logs = [
  { time: "14:32:08", message: "Dataset BTC/USDT cargado", tone: "neutral" },
  { time: "14:32:09", message: "Aplicando comisión del 0.1 %", tone: "neutral" },
  { time: "14:32:11", message: "24 operaciones simuladas", tone: "positive" },
  { time: "14:32:11", message: "Prueba finalizada correctamente", tone: "positive" },
];

function Card({
  children,
  className = "",
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <section
      className={`rounded-2xl border border-[#202833] bg-[#0d1219] shadow-[0_16px_50px_rgba(0,0,0,0.18)] ${className}`}
    >
      {children}
    </section>
  );
}

function CardHeader({
  title,
  eyebrow,
  trailing,
}: {
  title: string;
  eyebrow?: string;
  trailing?: ReactNode;
}) {
  return (
    <div className="flex items-start justify-between gap-4 border-b border-[#1b232d] px-5 py-4">
      <div>
        {eyebrow ? (
          <p className="mb-1 text-[10px] font-semibold uppercase tracking-[0.2em] text-slate-500">
            {eyebrow}
          </p>
        ) : null}
        <h2 className="text-sm font-semibold tracking-tight text-slate-100">
          {title}
        </h2>
      </div>
      {trailing}
    </div>
  );
}

function Field({
  label,
  children,
}: {
  label: string;
  children: ReactNode;
}) {
  return (
    <label className="block">
      <span className="mb-2 block text-xs font-medium text-slate-400">
        {label}
      </span>
      {children}
    </label>
  );
}

const controlClass =
  "h-10 w-full rounded-xl border border-[#26313e] bg-[#111820] px-3 text-sm font-medium text-slate-100 outline-none transition placeholder:text-slate-600 hover:border-[#344354] focus:border-cyan-400/60 focus:ring-2 focus:ring-cyan-400/10";

function StatusRow({
  label,
  value,
  tone,
}: {
  label: string;
  value: string;
  tone: "positive" | "warning" | "negative" | "neutral";
}) {
  const toneClasses = {
    positive: "bg-emerald-400",
    warning: "bg-amber-400",
    negative: "bg-rose-400",
    neutral: "bg-slate-500",
  };

  return (
    <div className="flex items-center justify-between gap-4 py-3">
      <span className="text-xs text-slate-400">{label}</span>
      <span className="flex items-center gap-2 text-right text-xs font-medium text-slate-200">
        <span
          className={`h-1.5 w-1.5 shrink-0 rounded-full ${toneClasses[tone]}`}
        />
        {value}
      </span>
    </div>
  );
}

function SimulatedChart() {
  const candles = [
    [65, 178, 130, 154, true],
    [105, 160, 108, 136, true],
    [145, 172, 136, 158, false],
    [185, 152, 98, 126, true],
    [225, 136, 92, 112, true],
    [265, 128, 102, 120, false],
    [305, 148, 112, 138, false],
    [345, 142, 94, 112, true],
    [385, 126, 78, 98, true],
    [425, 116, 86, 108, false],
    [465, 134, 96, 122, false],
    [505, 142, 114, 130, false],
    [545, 138, 90, 104, true],
    [585, 112, 70, 90, true],
    [625, 104, 76, 96, false],
    [665, 116, 84, 108, false],
    [705, 126, 92, 100, true],
    [745, 108, 72, 86, true],
    [785, 96, 62, 78, true],
    [825, 88, 54, 66, true],
  ] as const;

  return (
    <div className="relative overflow-hidden rounded-xl border border-[#1d2732] bg-[#090e14]">
      <div className="flex items-center justify-between border-b border-[#17202a] px-4 py-3">
        <div className="flex items-center gap-3">
          <span className="text-xs font-semibold text-slate-200">BTC/USDT</span>
          <span className="rounded-md bg-[#17212b] px-2 py-1 text-[10px] font-semibold text-slate-500">
            1H
          </span>
        </div>
        <div className="text-right">
          <p className="font-mono text-sm font-semibold text-slate-100">
            62.118,40
          </p>
          <p className="text-[10px] font-medium text-emerald-400">+1.28 %</p>
        </div>
      </div>
      <svg
        viewBox="0 0 900 310"
        role="img"
        aria-label="Gráfico simulado de BTC/USDT con marcadores de compra y venta"
        className="block h-auto min-h-56 w-full"
      >
        <defs>
          <linearGradient id="chartFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#22d3ee" stopOpacity="0.18" />
            <stop offset="100%" stopColor="#22d3ee" stopOpacity="0" />
          </linearGradient>
        </defs>

        {[45, 95, 145, 195, 245].map((y) => (
          <line
            key={`h-${y}`}
            x1="35"
            y1={y}
            x2="865"
            y2={y}
            stroke="#1b2631"
            strokeWidth="1"
            strokeDasharray="3 5"
          />
        ))}
        {[65, 225, 385, 545, 705, 865].map((x) => (
          <line
            key={`v-${x}`}
            x1={x}
            y1="24"
            x2={x}
            y2="260"
            stroke="#151f29"
            strokeWidth="1"
          />
        ))}

        <path
          d="M35 214 C95 198, 125 205, 175 174 S260 144, 305 170 S400 112, 455 144 S535 160, 575 114 S675 139, 725 104 S805 78, 865 54 L865 260 L35 260 Z"
          fill="url(#chartFill)"
        />

        {candles.map(([x, high, low, close, up], index) => {
          const bodyTop = Math.min(close, high + 14);
          const bodyHeight = Math.max(8, Math.abs(close - (high + 14)));
          const color = up ? "#34d399" : "#fb7185";

          return (
            <g key={`${x}-${index}`} opacity="0.56">
              <line
                x1={x}
                y1={low}
                x2={x}
                y2={high}
                stroke={color}
                strokeWidth="2"
              />
              <rect
                x={x - 5}
                y={bodyTop}
                width="10"
                height={bodyHeight}
                rx="2"
                fill={color}
              />
            </g>
          );
        })}

        <path
          d="M35 214 C95 198, 125 205, 175 174 S260 144, 305 170 S400 112, 455 144 S535 160, 575 114 S675 139, 725 104 S805 78, 865 54"
          fill="none"
          stroke="#67e8f9"
          strokeWidth="3"
          strokeLinecap="round"
          strokeLinejoin="round"
        />

        <g transform="translate(183 174)">
          <circle r="8" fill="#090e14" stroke="#34d399" strokeWidth="3" />
          <path d="M0 4 V-4 M-3 -1 L0 -4 L3 -1" stroke="#34d399" />
          <rect x="-25" y="14" width="50" height="21" rx="7" fill="#123127" />
          <text
            x="0"
            y="28"
            textAnchor="middle"
            fill="#6ee7b7"
            fontSize="10"
            fontWeight="700"
          >
            COMPRA
          </text>
        </g>

        <g transform="translate(456 144)">
          <circle r="8" fill="#090e14" stroke="#fb7185" strokeWidth="3" />
          <path d="M0 -4 V4 M-3 1 L0 4 L3 1" stroke="#fb7185" />
          <rect x="-22" y="-36" width="44" height="21" rx="7" fill="#3b1821" />
          <text
            x="0"
            y="-22"
            textAnchor="middle"
            fill="#fda4af"
            fontSize="10"
            fontWeight="700"
          >
            VENTA
          </text>
        </g>

        <g transform="translate(708 104)">
          <circle r="8" fill="#090e14" stroke="#34d399" strokeWidth="3" />
          <path d="M0 4 V-4 M-3 -1 L0 -4 L3 -1" stroke="#34d399" />
          <rect x="-25" y="14" width="50" height="21" rx="7" fill="#123127" />
          <text
            x="0"
            y="28"
            textAnchor="middle"
            fill="#6ee7b7"
            fontSize="10"
            fontWeight="700"
          >
            COMPRA
          </text>
        </g>

        <text x="35" y="286" fill="#64748b" fontSize="10">
          18 JUN
        </text>
        <text x="235" y="286" fill="#64748b" fontSize="10">
          20 JUN
        </text>
        <text x="435" y="286" fill="#64748b" fontSize="10">
          22 JUN
        </text>
        <text x="635" y="286" fill="#64748b" fontSize="10">
          24 JUN
        </text>
        <text x="815" y="286" fill="#64748b" fontSize="10">
          26 JUN
        </text>
      </svg>
    </div>
  );
}

export default function Home() {
  const [mode, setMode] = useState<Mode>("Histórico");
  const [hasRun, setHasRun] = useState(false);

  return (
    <div className="min-h-screen bg-[#070a0f] text-slate-100">
      <header className="border-b border-[#1b232c] bg-[#090d13]/95">
        <div className="mx-auto flex max-w-[1600px] flex-col gap-5 px-4 py-5 sm:px-6 lg:flex-row lg:items-center lg:justify-between lg:px-8">
          <div className="flex items-center gap-3.5">
            <div className="relative flex h-11 w-11 items-center justify-center overflow-hidden rounded-xl border border-cyan-300/20 bg-[#101b23] shadow-[inset_0_0_20px_rgba(34,211,238,0.05)]">
              <svg
                width="24"
                height="24"
                viewBox="0 0 24 24"
                fill="none"
                aria-hidden="true"
              >
                <path
                  d="M4 16.5L8.4 11L12 14L19.5 5.5"
                  stroke="#67e8f9"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
                <path d="M16 5.5H19.5V9" stroke="#67e8f9" strokeWidth="2" />
                <path d="M4 20H20" stroke="#475569" strokeWidth="1.5" />
              </svg>
            </div>
            <div>
              <div className="flex flex-wrap items-center gap-2.5">
                <h1 className="text-lg font-semibold tracking-[-0.025em] text-white">
                  Trading Lab
                </h1>
                <span className="rounded-full border border-cyan-400/20 bg-cyan-400/8 px-2 py-0.5 text-[9px] font-bold uppercase tracking-[0.16em] text-cyan-300">
                  Prototype
                </span>
              </div>
              <p className="mt-0.5 text-xs text-slate-500">
                Strategy testing workspace
              </p>
            </div>
          </div>

          <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
            <div className="flex items-center gap-2 text-[10px] font-medium text-slate-500 sm:mr-2">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 shadow-[0_0_10px_rgba(52,211,153,0.7)]" />
              Entorno simulado
            </div>
            <nav
              aria-label="Selector de modo"
              className="grid grid-cols-3 rounded-xl border border-[#222c37] bg-[#0d131a] p-1"
            >
              {modes.map((item) => {
                const isActive = mode === item;
                return (
                  <button
                    key={item}
                    type="button"
                    aria-pressed={isActive}
                    onClick={() => setMode(item)}
                    className={`relative min-w-0 rounded-lg px-4 py-2 text-xs font-semibold transition sm:min-w-24 ${
                      isActive
                        ? "bg-[#1b2732] text-white shadow-sm ring-1 ring-white/5"
                        : "text-slate-500 hover:bg-white/[0.03] hover:text-slate-300"
                    }`}
                  >
                    {item}
                    {isActive ? (
                      <span className="absolute inset-x-5 -bottom-1 h-px bg-cyan-300" />
                    ) : null}
                  </button>
                );
              })}
            </nav>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-[1600px] px-4 py-6 sm:px-6 lg:px-8">
        <div className="mb-4 flex flex-col justify-between gap-3 sm:flex-row sm:items-end">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-cyan-400/70">
              Workspace / BTC Momentum
            </p>
            <h2 className="mt-1 text-xl font-semibold tracking-tight text-slate-100">
              Prueba de estrategia
            </h2>
          </div>
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <span>Modo activo</span>
            <span className="rounded-md border border-[#26313e] bg-[#10161e] px-2.5 py-1 font-semibold text-slate-300">
              {mode}
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 items-start gap-4 xl:grid-cols-[minmax(230px,0.78fr)_minmax(0,1.85fr)_minmax(250px,0.88fr)]">
          <Card>
            <CardHeader title="Configuración" eyebrow="Backtest 01" />
            <div className="space-y-4 p-5">
              <Field label="Exchange">
                <select className={controlClass} defaultValue="Binance">
                  <option>Binance</option>
                </select>
              </Field>
              <Field label="Par">
                <select className={controlClass} defaultValue="BTC/USDT">
                  <option>BTC/USDT</option>
                </select>
              </Field>
              <Field label="Timeframe">
                <select className={controlClass} defaultValue="1h">
                  <option>1h</option>
                </select>
              </Field>

              <div className="h-px bg-[#1b232d]" />

              <Field label="Capital inicial">
                <div className="relative">
                  <input
                    className={`${controlClass} pr-9 font-mono`}
                    defaultValue="1000"
                    inputMode="decimal"
                  />
                  <span className="pointer-events-none absolute inset-y-0 right-3 flex items-center text-xs font-medium text-slate-500">
                    €
                  </span>
                </div>
              </Field>
              <Field label="Riesgo por operación">
                <div className="relative">
                  <input
                    className={`${controlClass} pr-9 font-mono`}
                    defaultValue="1"
                    inputMode="decimal"
                  />
                  <span className="pointer-events-none absolute inset-y-0 right-3 flex items-center text-xs font-medium text-slate-500">
                    %
                  </span>
                </div>
              </Field>
              <Field label="Comisión">
                <div className="relative">
                  <input
                    className={`${controlClass} pr-9 font-mono`}
                    defaultValue="0.1"
                    inputMode="decimal"
                  />
                  <span className="pointer-events-none absolute inset-y-0 right-3 flex items-center text-xs font-medium text-slate-500">
                    %
                  </span>
                </div>
              </Field>

              <button
                type="button"
                onClick={() => setHasRun(true)}
                className="mt-1 flex h-11 w-full items-center justify-center gap-2 rounded-xl bg-cyan-300 text-sm font-bold text-[#061013] shadow-[0_10px_28px_rgba(34,211,238,0.12)] transition hover:bg-cyan-200 focus:outline-none focus:ring-2 focus:ring-cyan-200/40 focus:ring-offset-2 focus:ring-offset-[#0d1219] active:translate-y-px"
              >
                <svg
                  width="15"
                  height="15"
                  viewBox="0 0 16 16"
                  fill="none"
                  aria-hidden="true"
                >
                  <path d="M4 2.75L13 8L4 13.25V2.75Z" fill="currentColor" />
                </svg>
                Ejecutar prueba
              </button>
              <p
                aria-live="polite"
                className={`min-h-4 text-center text-[10px] ${
                  hasRun ? "text-emerald-400" : "text-slate-600"
                }`}
              >
                {hasRun
                  ? "Resultado mock actualizado"
                  : "Se usarán únicamente datos simulados"}
              </p>
            </div>
          </Card>

          <div className="min-w-0 space-y-4">
            <Card>
              <CardHeader
                title="Estrategia"
                eyebrow="Editor"
                trailing={
                  <div className="flex items-center gap-2">
                    <span className="rounded-md border border-[#24303b] bg-[#111820] px-2 py-1 text-[9px] font-semibold uppercase tracking-wider text-slate-500">
                      Python-like
                    </span>
                    <span className="flex items-center gap-1.5 text-[10px] text-slate-500">
                      <span className="h-1.5 w-1.5 rounded-full bg-amber-400" />
                      Sin ejecutar
                    </span>
                  </div>
                }
              />
              <div className="p-4">
                <div className="overflow-hidden rounded-xl border border-[#1d2732] bg-[#080d13]">
                  <div className="flex items-center justify-between border-b border-[#18212b] px-4 py-2">
                    <div className="flex gap-1.5">
                      <span className="h-2 w-2 rounded-full bg-[#394451]" />
                      <span className="h-2 w-2 rounded-full bg-[#394451]" />
                      <span className="h-2 w-2 rounded-full bg-[#394451]" />
                    </div>
                    <span className="font-mono text-[9px] text-slate-600">
                      strategy.tl
                    </span>
                  </div>
                  <div className="grid grid-cols-[36px_1fr]">
                    <div className="select-none border-r border-[#18212b] py-4 text-right font-mono text-xs leading-7 text-slate-700">
                      <span className="block pr-3">1</span>
                      <span className="block pr-3">2</span>
                      <span className="block pr-3">3</span>
                      <span className="block pr-3">4</span>
                    </div>
                    <textarea
                      aria-label="Código de estrategia"
                      spellCheck={false}
                      defaultValue={`if sma20 > sma50:\n    buy(0.10)\nelse:\n    hold()`}
                      className="min-h-36 w-full resize-none bg-transparent px-4 py-4 font-mono text-[13px] leading-7 text-cyan-100 outline-none placeholder:text-slate-700"
                    />
                  </div>
                </div>
              </div>
            </Card>

            <Card>
              <CardHeader
                title="Gráfico simulado"
                eyebrow="Market preview"
                trailing={
                  <div className="hidden items-center gap-4 text-[10px] text-slate-500 sm:flex">
                    <span className="flex items-center gap-1.5">
                      <span className="h-2 w-2 rounded-full bg-emerald-400" />
                      Compra
                    </span>
                    <span className="flex items-center gap-1.5">
                      <span className="h-2 w-2 rounded-full bg-rose-400" />
                      Venta
                    </span>
                  </div>
                }
              />
              <div className="p-4">
                <SimulatedChart />
              </div>
            </Card>
          </div>

          <div className="space-y-4">
            <Card>
              <CardHeader title="Métricas" eyebrow="Resultado" />
              <div className="grid grid-cols-2 gap-px overflow-hidden rounded-b-2xl bg-[#1b232d]">
                <div className="bg-[#0d1219] p-4">
                  <p className="text-[10px] uppercase tracking-wider text-slate-500">
                    Rentabilidad
                  </p>
                  <p className="mt-2 font-mono text-xl font-semibold text-emerald-400">
                    +8.4 %
                  </p>
                </div>
                <div className="bg-[#0d1219] p-4">
                  <p className="text-[10px] uppercase tracking-wider text-slate-500">
                    Drawdown máx.
                  </p>
                  <p className="mt-2 font-mono text-xl font-semibold text-rose-400">
                    -3.2 %
                  </p>
                </div>
                <div className="bg-[#0d1219] p-4">
                  <p className="text-[10px] uppercase tracking-wider text-slate-500">
                    Operaciones
                  </p>
                  <p className="mt-2 font-mono text-xl font-semibold text-slate-100">
                    24
                  </p>
                </div>
                <div className="bg-[#0d1219] p-4">
                  <p className="text-[10px] uppercase tracking-wider text-slate-500">
                    Win rate
                  </p>
                  <p className="mt-2 font-mono text-xl font-semibold text-slate-100">
                    58 %
                  </p>
                </div>
              </div>
            </Card>

            <Card>
              <CardHeader title="Control de riesgo" eyebrow="Seguridad" />
              <div className="divide-y divide-[#1b232d] px-5">
                <StatusRow
                  label="API keys"
                  value="No configuradas"
                  tone="neutral"
                />
                <StatusRow
                  label="Trading real"
                  value="Bloqueado"
                  tone="negative"
                />
                <StatusRow
                  label="Sandbox"
                  value="Pendiente"
                  tone="warning"
                />
              </div>
              <div className="mx-5 mb-5 mt-1 rounded-xl border border-amber-400/15 bg-amber-400/[0.04] p-3">
                <p className="text-[10px] leading-relaxed text-amber-200/60">
                  Las órdenes reales permanecen desactivadas en este prototipo.
                </p>
              </div>
            </Card>

            <Card>
              <CardHeader title="Estado" eyebrow="Módulos" />
              <div className="divide-y divide-[#1b232d] px-5">
                <StatusRow
                  label="Histórico"
                  value="Disponible"
                  tone="positive"
                />
                <StatusRow
                  label="Demo"
                  value="Próximamente"
                  tone="warning"
                />
                <StatusRow
                  label="Real"
                  value="Bloqueado"
                  tone="negative"
                />
              </div>
            </Card>
          </div>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-[minmax(0,1.75fr)_minmax(300px,0.8fr)]">
          <Card className="min-w-0">
            <CardHeader
              title="Operaciones"
              eyebrow="Historial simulado"
              trailing={
                <span className="rounded-md border border-[#26313e] bg-[#111820] px-2 py-1 font-mono text-[9px] text-slate-500">
                  4 de 24
                </span>
              }
            />
            <div className="overflow-x-auto">
              <table className="w-full min-w-[620px] border-collapse text-left">
                <thead>
                  <tr className="border-b border-[#1b232d] text-[9px] uppercase tracking-[0.14em] text-slate-600">
                    <th className="px-5 py-3 font-semibold">Fecha</th>
                    <th className="px-5 py-3 font-semibold">Acción</th>
                    <th className="px-5 py-3 text-right font-semibold">
                      Precio
                    </th>
                    <th className="px-5 py-3 text-right font-semibold">
                      Resultado
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#18212a]">
                  {trades.map((trade) => (
                    <tr
                      key={`${trade.date}-${trade.action}`}
                      className="transition hover:bg-white/[0.015]"
                    >
                      <td className="px-5 py-3.5 text-xs text-slate-500">
                        {trade.date}
                      </td>
                      <td className="px-5 py-3.5">
                        <span
                          className={`inline-flex rounded-md px-2 py-1 text-[10px] font-bold uppercase tracking-wide ${
                            trade.action === "Compra"
                              ? "bg-emerald-400/10 text-emerald-400"
                              : "bg-rose-400/10 text-rose-400"
                          }`}
                        >
                          {trade.action}
                        </span>
                      </td>
                      <td className="px-5 py-3.5 text-right font-mono text-xs text-slate-300">
                        {trade.price}
                      </td>
                      <td
                        className={`px-5 py-3.5 text-right font-mono text-xs font-semibold ${
                          trade.result.startsWith("+")
                            ? "text-emerald-400"
                            : trade.result.startsWith("-")
                              ? "text-rose-400"
                              : "text-slate-500"
                        }`}
                      >
                        {trade.result}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>

          <Card>
            <CardHeader
              title="Logs"
              eyebrow="Ejecución"
              trailing={
                <span className="flex items-center gap-1.5 text-[10px] font-medium text-emerald-400">
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                  Completa
                </span>
              }
            />
            <div className="space-y-3 p-5 font-mono">
              {logs.map((log) => (
                <div
                  key={`${log.time}-${log.message}`}
                  className="grid grid-cols-[62px_1fr] gap-3 text-[10px] leading-5"
                >
                  <span className="text-slate-700">{log.time}</span>
                  <span
                    className={
                      log.tone === "positive"
                        ? "text-emerald-300/75"
                        : "text-slate-500"
                    }
                  >
                    <span className="mr-2 text-slate-700">›</span>
                    {log.message}
                  </span>
                </div>
              ))}
              <div className="flex items-center gap-2 pt-1 text-[10px] text-cyan-400/60">
                <span className="h-3 w-1 animate-pulse bg-cyan-400/60" />
                Esperando nueva ejecución
              </div>
            </div>
          </Card>
        </div>

        <footer className="mt-5 flex flex-col gap-2 border-t border-[#151c24] pt-4 text-[10px] text-slate-700 sm:flex-row sm:items-center sm:justify-between">
          <p>Trading Lab Prototype · Datos exclusivamente simulados</p>
          <p>Sin conexión a exchanges · Sin órdenes reales</p>
        </footer>
      </main>
    </div>
  );
}
