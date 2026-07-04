import { Card, CardHeader } from "@/src/components/dashboard/DashboardCard";

export function StrategyEditor() {
  return (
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
  );
}
