import { Card, CardHeader } from "@/src/components/dashboard/DashboardCard";
import { logs } from "@/src/lib/mock-data";

export function LogsPanel() {
  return (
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
  );
}
