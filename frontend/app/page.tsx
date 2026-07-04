"use client";

import { useState } from "react";

import { ConfigPanel } from "@/src/components/dashboard/ConfigPanel";
import { DashboardHeader } from "@/src/components/dashboard/DashboardHeader";
import { LogsPanel } from "@/src/components/dashboard/LogsPanel";
import { MarketChart } from "@/src/components/dashboard/MarketChart";
import { MetricsPanel } from "@/src/components/dashboard/MetricsPanel";
import { RiskPanel } from "@/src/components/dashboard/RiskPanel";
import { StatusPanel } from "@/src/components/dashboard/StatusPanel";
import { StrategyEditor } from "@/src/components/dashboard/StrategyEditor";
import { TradesTable } from "@/src/components/dashboard/TradesTable";
import type { Mode } from "@/src/lib/types";

export default function Home() {
  const [mode, setMode] = useState<Mode>("Histórico");
  const [hasRun, setHasRun] = useState(false);

  return (
    <div className="min-h-screen bg-[#070a0f] text-slate-100">
      <DashboardHeader mode={mode} onModeChange={setMode} />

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
          <ConfigPanel hasRun={hasRun} onRun={() => setHasRun(true)} />

          <div className="min-w-0 space-y-4">
            <StrategyEditor />
            <MarketChart />
          </div>

          <div className="space-y-4">
            <MetricsPanel />
            <RiskPanel />
            <StatusPanel />
          </div>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-[minmax(0,1.75fr)_minmax(300px,0.8fr)]">
          <TradesTable />
          <LogsPanel />
        </div>

        <footer className="mt-5 flex flex-col gap-2 border-t border-[#151c24] pt-4 text-[10px] text-slate-700 sm:flex-row sm:items-center sm:justify-between">
          <p>Trading Lab Prototype · Datos exclusivamente simulados</p>
          <p>Sin conexión a exchanges · Sin órdenes reales</p>
        </footer>
      </main>
    </div>
  );
}
