import type { ReactNode } from "react";

import { Card, CardHeader } from "@/src/components/dashboard/DashboardCard";

const controlClass =
  "h-10 w-full rounded-xl border border-[#26313e] bg-[#111820] px-3 text-sm font-medium text-slate-100 outline-none transition placeholder:text-slate-600 hover:border-[#344354] focus:border-cyan-400/60 focus:ring-2 focus:ring-cyan-400/10";

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="mb-2 block text-xs font-medium text-slate-400">
        {label}
      </span>
      {children}
    </label>
  );
}

export function ConfigPanel({
  hasRun,
  onRun,
}: {
  hasRun: boolean;
  onRun: () => void;
}) {
  return (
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
          onClick={onRun}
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
  );
}
