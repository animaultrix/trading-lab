import type { StatusTone } from "@/src/lib/types";

export function StatusRow({
  label,
  value,
  tone,
}: {
  label: string;
  value: string;
  tone: StatusTone;
}) {
  const toneClasses: Record<StatusTone, string> = {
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
