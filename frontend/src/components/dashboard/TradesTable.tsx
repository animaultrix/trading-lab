import { Card, CardHeader } from "@/src/components/dashboard/DashboardCard";
import { trades } from "@/src/lib/mock-data";

export function TradesTable() {
  return (
    <Card className="min-w-0">
      <CardHeader
        title="Operaciones"
        eyebrow="Historial simulado"
        trailing={
          <span className="rounded-md border border-[#26313e] bg-[#111820] px-2 py-1 font-mono text-[9px] text-slate-500">
            4 de 24
          </span>
        }
      />
      <div className="overflow-x-auto">
        <table className="w-full min-w-[620px] border-collapse text-left">
          <thead>
            <tr className="border-b border-[#1b232d] text-[9px] uppercase tracking-[0.14em] text-slate-600">
              <th className="px-5 py-3 font-semibold">Fecha</th>
              <th className="px-5 py-3 font-semibold">Acción</th>
              <th className="px-5 py-3 text-right font-semibold">Precio</th>
              <th className="px-5 py-3 text-right font-semibold">Resultado</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#18212a]">
            {trades.map((trade) => (
              <tr
                key={`${trade.date}-${trade.action}`}
                className="transition hover:bg-white/[0.015]"
              >
                <td className="px-5 py-3.5 text-xs text-slate-500">
                  {trade.date}
                </td>
                <td className="px-5 py-3.5">
                  <span
                    className={`inline-flex rounded-md px-2 py-1 text-[10px] font-bold uppercase tracking-wide ${
                      trade.action === "Compra"
                        ? "bg-emerald-400/10 text-emerald-400"
                        : "bg-rose-400/10 text-rose-400"
                    }`}
                  >
                    {trade.action}
                  </span>
                </td>
                <td className="px-5 py-3.5 text-right font-mono text-xs text-slate-300">
                  {trade.price}
                </td>
                <td
                  className={`px-5 py-3.5 text-right font-mono text-xs font-semibold ${
                    trade.result.startsWith("+")
                      ? "text-emerald-400"
                      : trade.result.startsWith("-")
                        ? "text-rose-400"
                        : "text-slate-500"
                  }`}
                >
                  {trade.result}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}
