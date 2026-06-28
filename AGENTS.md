# AGENTS.md — Trading Lab

## Project overview

Trading Lab is an experimental application for testing trading strategies.

The project starts as a local/personal prototype but should be designed so it can grow into a safer public product later.

The app will eventually support three modes:

* Historical: test strategies with past market data.
* Demo: simulate live/paper trading without real money.
* Real: execute real orders only after strong safety controls exist.

At the current stage, this is only a prototype. Do not connect real exchanges, do not use real API keys, and do not execute user-provided strategy code.

## Repository structure

* `frontend/`: Next.js + TypeScript + Tailwind.
* `backend/`: Django + Django REST Framework.
* `engine/`: future Python trading/backtesting engine.
* `docs/`: optional project notes and architecture decisions.

## General rules

* Keep changes small and easy to review.
* Work on one task at a time.
* Prefer simple, readable code over clever code.
* Do not introduce new dependencies unless they are clearly necessary.
* Explain what files were changed after each task.
* Include commands to run or test the change.
* Do not modify unrelated files.
* Do not refactor large areas unless explicitly asked.

## Security rules

This project may eventually deal with trading and exchange API keys, so security matters from the beginning.

* Never store API keys in plain text.
* Never hardcode secrets.
* Never commit `.env` files.
* Never use real exchange credentials in tests or mock data.
* Never execute user-provided Python code directly.
* Treat strategy code as plain text unless a safe sandbox is explicitly implemented later.
* Strategies must not have direct access to API keys.
* Strategies should only produce signals such as BUY, SELL, HOLD.
* A separate risk/order layer should decide whether an order is allowed.
* Real trading must remain blocked during the prototype phase.

## Frontend rules

The frontend is in `frontend/`.

Technology:

* Next.js
* TypeScript
* Tailwind CSS
* App Router

Guidelines:

* Keep the current dark professional trading dashboard style.
* Historical, Demo and Real modes should share the same visual layout.
* The Real mode should look blocked or protected during the prototype.
* Use mock data unless explicitly asked to connect the backend.
* Keep components readable and reasonably small.
* Avoid installing UI libraries for now.
* If data comes from the backend, use `NEXT_PUBLIC_API_URL`.

Useful commands:

```bash
cd frontend
npm run dev
npm run lint
```

## Backend rules

The backend is in `backend/`.

Technology:

* Python
* Django
* Django REST Framework
* django-cors-headers
* SQLite for the first prototype
* PostgreSQL later

Guidelines:

* Keep the backend minimal at this stage.
* Create fake endpoints before real trading logic.
* `strategyCode` must be accepted only as text.
* Do not execute `strategyCode`.
* Do not connect to Binance, Kraken or any real exchange yet.
* Do not create authentication until explicitly requested.
* Allow CORS from `http://localhost:3000` during local development.

Useful commands:

```bash
cd backend
source .venv/bin/activate
python manage.py runserver
python manage.py test
```

## Current prototype goal

The immediate goal is:

1. Keep the existing visual Next.js dashboard.
2. Create a fake Django endpoint:
   `POST /api/backtest/fake/`
3. Let the frontend call that endpoint when clicking "Ejecutar prueba".
4. Return mock metrics, mock trades and mock logs.
5. Show those results in the frontend.

No real trading yet.

## Expected fake endpoint behavior

Endpoint:

```txt
POST /api/backtest/fake/
```

Request body example:

```json
{
  "mode": "historical",
  "exchange": "Binance",
  "symbol": "BTC/USDT",
  "timeframe": "1h",
  "capital": 1000,
  "risk": 1,
  "commission": 0.1,
  "strategyCode": "if sma20 > sma50: buy(0.10)"
}
```

Response body example:

```json
{
  "status": "completed",
  "profitPercent": 8.4,
  "maxDrawdown": -3.2,
  "tradesCount": 24,
  "winRate": 58,
  "trades": [
    {
      "date": "2026-06-01 10:00",
      "action": "BUY",
      "symbol": "BTC/USDT",
      "price": 65000,
      "result": "+1.2%"
    }
  ],
  "logs": [
    "Backtest fake iniciado",
    "Estrategia recibida como texto",
    "No se ha ejecutado código real",
    "Resultado simulado generado correctamente"
  ]
}
```

## How to respond after making changes

After every change, summarize:

* Files changed.
* What was implemented.
* How to run it.
* How to test it.
* Any important limitations.

