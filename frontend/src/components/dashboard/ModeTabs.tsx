import type { Mode } from "@/src/lib/types";

const modes: Mode[] = ["Histórico", "Demo", "Real"];

export function ModeTabs({
  mode,
  onModeChange,
}: {
  mode: Mode;
  onModeChange: (mode: Mode) => void;
}) {
  return (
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
            onClick={() => onModeChange(item)}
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
  );
}
