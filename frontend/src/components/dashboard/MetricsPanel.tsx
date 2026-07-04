import { Card, CardHeader } from "@/src/components/dashboard/DashboardCard";

export function MetricsPanel() {
  return (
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
  );
}
