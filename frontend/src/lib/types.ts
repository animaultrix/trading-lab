export type Mode = "Histórico" | "Demo" | "Real";

export type StatusTone = "positive" | "warning" | "negative" | "neutral";

export type Trade = {
  date: string;
  action: "Compra" | "Venta";
  price: string;
  result: string;
  tone: "buy" | "sell" | "loss";
};

export type LogEntry = {
  time: string;
  message: string;
  tone: "neutral" | "positive";
};
