import { Card, CardHeader } from "@/src/components/dashboard/DashboardCard";
import { StatusRow } from "@/src/components/dashboard/StatusRow";

export function RiskPanel() {
  return (
    <Card>
      <CardHeader title="Control de riesgo" eyebrow="Seguridad" />
      <div className="divide-y divide-[#1b232d] px-5">
        <StatusRow
          label="API keys"
          value="No configuradas"
          tone="neutral"
        />
        <StatusRow label="Trading real" value="Bloqueado" tone="negative" />
        <StatusRow label="Sandbox" value="Pendiente" tone="warning" />
      </div>
      <div className="mx-5 mb-5 mt-1 rounded-xl border border-amber-400/15 bg-amber-400/[0.04] p-3">
        <p className="text-[10px] leading-relaxed text-amber-200/60">
          Las órdenes reales permanecen desactivadas en este prototipo.
        </p>
      </div>
    </Card>
  );
}
