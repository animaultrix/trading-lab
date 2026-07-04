import { ModeTabs } from "@/src/components/dashboard/ModeTabs";
import type { Mode } from "@/src/lib/types";

export function DashboardHeader({
  mode,
  onModeChange,
}: {
  mode: Mode;
  onModeChange: (mode: Mode) => void;
}) {
  return (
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
          <ModeTabs mode={mode} onModeChange={onModeChange} />
        </div>
      </div>
    </header>
  );
}
