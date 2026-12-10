"""Causal OHLC execution for opt-in stateful strategies."""
from dataclasses import dataclass
from math import floor, isfinite


@dataclass(frozen=True)
class Order:
    action: str  # long, short, close, reverse, protect, cancel
    fraction: float = 1
    stop: float | None = None
    target: float | None = None
    trailing: float | None = None
    clear_protection: bool = False


@dataclass(frozen=True)
class Position:
    side: int
    quantity: float
    entry: float | None
    equity: float
    stop: float | None
    target: float | None
    trailing: float | None
    active_orders: tuple[str, ...] = ()


def simulate_orders(bars, factory, params, start, end, capital, costs, *, market="spot"):
    from .backtest import summarize
    if market not in {"spot", "short_sim"} or not 0 <= start < end - 1 < len(bars):
        raise ValueError("Mercado o fechas inválidos")
    if not isfinite(capital) or capital <= 0 or costs.size_at_signal:
        raise ValueError("Capital inválido o tamaño al cierre incompatible con órdenes avanzadas")
    on_bar = factory(params.copy())
    cash, qty, entry, entry_fee, peak = capital, 0., 0., 0., capital
    side, rejected = 0, 0
    stop = target = trailing = pending = None
    curve, orders, pnls, trades, protection, reasons = [], [], [], [], [], []
    entry_day = None

    def price(raw, direction):
        result = raw * (1 + direction * costs.slippage_bps / 10000) + direction * costs.tick_slippage
        if result <= 0:
            raise ValueError("Precio de ejecución no positivo")
        return result

    def exit_position(raw, fraction, reason):
        nonlocal qty, entry_fee, cash, side, stop, target, trailing
        amount = qty * fraction
        fill = price(raw, -side)
        fee = amount * fill * costs.fee
        pnl = side * amount * (fill - entry) - fee - entry_fee * fraction
        cash += side * amount * fill - fee
        entry_fee *= 1 - fraction
        qty -= amount
        pnls.append(pnl)
        orders.append((bar.day, "sell" if side > 0 else "buy", fill, amount))
        reasons.append(reason)
        trades.append(dict(entry=entry_day, exit=bar.day, entry_price=entry, exit_price=fill,
                           quantity=amount, pnl=pnl, side="long" if side > 0 else "short", reason=reason))
        if fraction == 1:
            side = 0
            stop = target = trailing = None

    def enter(raw, direction, order):
        nonlocal side, qty, cash, entry, entry_fee, stop, target, trailing, rejected, entry_day
        if direction == -1 and market == "spot":
            raise ValueError("Una estrategia spot no puede abrir shorts")
        fill = price(raw, direction)
        units = max(0, cash) * min(order.fraction, costs.allocation, 1-costs.reserve) / (fill*(1+costs.fee))
        if costs.quantity_step:
            units = floor(units / costs.quantity_step) * costs.quantity_step
        if not units:
            rejected += 1
            return
        side, qty, entry, entry_day = direction, units, fill, bar.day
        entry_fee = qty * fill * costs.fee
        cash -= side * qty * fill + entry_fee
        stop, target, trailing = order.stop, order.target, order.trailing
        orders.append((bar.day, "buy" if side > 0 else "sell", fill, qty))
        reasons.append("entry")

    def hit(opening_only=False):
        if not side:
            return
        low, high = (bar.open, bar.open) if opening_only else (bar.low, bar.high)
        stopped = stop is not None and (low <= stop if side > 0 else high >= stop)
        profited = target is not None and (high >= target if side > 0 else low <= target)
        if stopped:
            exit_position(min(bar.open, stop) if side > 0 else max(bar.open, stop), 1, "stop")
        elif profited:
            exit_position(target, 1, "target")

    for i, bar in enumerate(bars[:end]):
        if i >= start:
            hit(opening_only=True)
            if pending:
                action = pending.action
                if action == "close" and side:
                    exit_position(bar.open, pending.fraction, "close")
                elif action == "reverse" and side:
                    direction = -side
                    if direction < 0 and market == "spot":
                        raise ValueError("La reversión a short requiere short_sim")
                    exit_position(bar.open, 1, "reverse")
                    enter(bar.open, direction, pending)
                elif action in {"long", "short"} and not side:
                    enter(bar.open, 1 if action == "long" else -1, pending)
            pending = None
            hit(opening_only=True)
            hit()
        equity = cash + side * qty * bar.close
        active = tuple(label for label, level in (("stop", stop), ("target", target),
                                                   ("trailing", trailing)) if level is not None)
        state = Position(side, qty, entry if side else None, equity, stop, target, trailing, active)
        decision = on_bar(bar, state)
        if i < start:
            continue
        peak = max(peak, equity)
        curve.append((bar.day, equity, 1-equity/peak))
        if decision is not None:
            if not isinstance(decision, Order) or decision.action not in {"long", "short", "close", "reverse", "protect", "cancel"}:
                raise ValueError("Orden avanzada inválida")
            values = (decision.stop, decision.target, decision.trailing)
            if (not isfinite(decision.fraction) or not 0 < decision.fraction <= 1
                    or any(v is not None and (not isfinite(v) or v <= 0) for v in values)
                    or (decision.trailing is not None and decision.trailing >= 1)):
                raise ValueError("Tamaño o niveles de orden inválidos")
            if decision.action == "cancel":
                stop = target = trailing = None
            elif decision.action == "protect":
                if side:
                    stop, target, trailing = values
            else:
                if decision.clear_protection:
                    stop = target = trailing = None
                pending = decision
        if side and trailing:
            candidate = bar.close * (1-side*trailing)
            stop = candidate if stop is None else (max if side > 0 else min)(stop, candidate)
        protection.append((bar.day, stop, target))
    return summarize(bars, start, end, capital, curve, pnls, rejected, qty), curve, orders, trades, protection, reasons
