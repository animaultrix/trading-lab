from dataclasses import dataclass
from math import floor, isfinite


@dataclass(frozen=True)
class Costs:
    fee: float = 0.0015
    slippage_bps: float = 5
    reserve: float = 0.01
    tick_slippage: float = 0
    quantity_step: float = 0
    size_at_signal: bool = False
    allocation: float = 1

    def __post_init__(self):
        if not (0 < self.allocation <= 1 and 0 <= self.fee < 1 and 0 <= self.reserve < 1
                and 0 <= self.slippage_bps < 10000
                and all(isfinite(x) and x >= 0 for x in
                        (self.tick_slippage, self.quantity_step))):
            raise ValueError("Invalid execution costs")


def simulate(bars, signal, start, end, capital, costs, *, baseline=False):
    if not (0 <= start < end - 1 < len(bars) and len(signal) == len(bars)
            and isfinite(capital) and capital > 0) or signal[start] is None:
        raise ValueError("Invalid test window, capital, or insufficient warmup")
    cash, quantity, entry_cost, peak = capital, 0.0, 0.0, capital
    pending = (1, None) if baseline else None
    orders, trades, curve = [], [], []
    slip = costs.slippage_bps / 10000
    rejected = 0

    def size(budget, price):
        units = budget * min(costs.allocation, 1 - costs.reserve) / (price * (1 + costs.fee))
        step = costs.quantity_step
        return floor(units / step) * step if step else units

    for i in range(start, end):
        bar = bars[i]
        if pending:
            side, requested = pending
            price = bar.open * (1 + side * slip) + side * costs.tick_slippage
            if price <= 0:
                raise ValueError(f"Slippage produces nonpositive fill on {bar.day}")
            if side > 0:
                units = requested if requested is not None else size(cash, price)
                cost = units * price * (1 + costs.fee)
                if units > 0 and cost <= cash + 1e-8:
                    quantity, entry_cost = units, cost
                    cash = max(0.0, cash - cost)
                    orders.append((bar.day, "buy", price, units))
                else:
                    rejected += 1
            else:
                proceeds = quantity * price * (1 - costs.fee)
                cash += proceeds
                trades.append(proceeds - entry_cost)
                orders.append((bar.day, "sell", price, quantity))
                quantity = 0.0
        equity = cash + quantity * bar.close
        peak = max(peak, equity)
        curve.append((bar.day, equity, 1 - equity / peak))
        pending = None
        if signal[i] == 1 and quantity == 0:
            requested = size(cash, bar.close * (1 + slip) + costs.tick_slippage) if costs.size_at_signal else None
            pending = (1, requested)
        elif signal[i] == -1 and quantity > 0:
            pending = (-1, None)

    return summarize(bars, start, end, capital, curve, trades, rejected, quantity), curve, orders


def summarize(bars, start, end, capital, curve, trades, rejected, quantity):
    drawdown = max(row[2] for row in curve)
    growth = curve[-1][1] / capital
    years = (bars[end - 1].day - bars[start].day).total_seconds() / (365.25 * 86400)
    try:
        cagr = max(0, growth) ** (1 / years) - 1
    except OverflowError:
        cagr = None
    losses = -sum(min(0, pnl) for pnl in trades)
    return {
        "return": growth - 1, "drawdown": drawdown, "cagr": cagr,
        "calmar": cagr / drawdown if drawdown and cagr is not None else None,
        "profit_factor": sum(max(0, pnl) for pnl in trades) / losses if losses else None,
        "trades": len(trades), "rejected": rejected, "open_position": bool(quantity),
    }
