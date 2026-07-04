import type { LogEntry, Trade } from "@/src/lib/types";

export const trades: Trade[] = [
  {
    date: "26 jun 2026 · 14:00",
    action: "Compra",
    price: "61.240,80 €",
    result: "Abierta",
    tone: "buy",
  },
  {
    date: "24 jun 2026 · 09:00",
    action: "Venta",
    price: "60.890,25 €",
    result: "+42,16 €",
    tone: "sell",
  },
  {
    date: "21 jun 2026 · 18:00",
    action: "Compra",
    price: "59.470,10 €",
    result: "—",
    tone: "buy",
  },
  {
    date: "18 jun 2026 · 11:00",
    action: "Venta",
    price: "58.915,40 €",
    result: "-11,28 €",
    tone: "loss",
  },
];

export const logs: LogEntry[] = [
  { time: "14:32:08", message: "Dataset BTC/USDT cargado", tone: "neutral" },
  { time: "14:32:09", message: "Aplicando comisión del 0.1 %", tone: "neutral" },
  { time: "14:32:11", message: "24 operaciones simuladas", tone: "positive" },
  {
    time: "14:32:11",
    message: "Prueba finalizada correctamente",
    tone: "positive",
  },
];
