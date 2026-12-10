"use client";

import { useState } from "react";
import { DashboardHeader } from "@/src/components/dashboard/DashboardHeader";
import { ResearchWorkspace, sections, type Section } from "@/src/components/dashboard/ResearchWorkspace";
import type { Mode } from "@/src/lib/types";

export default function Home() {
  const [mode, setMode] = useState<Mode>("Histórico");
  const [section, setSection] = useState<Section>("Backtesting");

  return <div className="min-h-screen bg-[#070a0f] text-slate-100">
    <DashboardHeader mode={mode} onModeChange={setMode}/>
    <main className="mx-auto max-w-[1600px] px-4 py-6 sm:px-6 lg:px-8">
      {mode === "Histórico" && <nav aria-label="Secciones de Histórico" className="mb-5 flex flex-wrap gap-2">
        {sections.map((item) => <button key={item} type="button" aria-pressed={section === item}
          onClick={() => setSection(item)} className={`rounded-lg border px-3 py-2 text-sm ${
            section === item ? "border-cyan-400/40 bg-cyan-400/10 text-cyan-200" : "border-slate-800 text-slate-400"
          }`}>{item}</button>)}
      </nav>}
      <div hidden={mode !== "Histórico"}>
        <ResearchWorkspace section={section} openBacktest={() => setSection("Backtesting")} openResearch={() => setSection("Investigación")}/>
      </div>
      {mode !== "Histórico" && <p className="rounded-xl border border-slate-800 bg-[#0d1219] p-5 text-slate-300">
        {mode === "Real" ? "Trading real bloqueado." : "El modo Demo está pendiente."}
      </p>}
    </main>
  </div>;
}
