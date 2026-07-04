import { Card, CardHeader } from "@/src/components/dashboard/DashboardCard";
import { StatusRow } from "@/src/components/dashboard/StatusRow";

export function StatusPanel() {
  return (
    <Card>
      <CardHeader title="Estado" eyebrow="Módulos" />
      <div className="divide-y divide-[#1b232d] px-5">
        <StatusRow
          label="Histórico"
          value="Disponible"
          tone="positive"
        />
        <StatusRow label="Demo" value="Próximamente" tone="warning" />
        <StatusRow label="Real" value="Bloqueado" tone="negative" />
      </div>
    </Card>
  );
}
