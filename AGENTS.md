# AGENTS.md — Trading Lab

## Project overview

Trading Lab is an experimental application for testing trading strategies.

The project starts as a local/personal prototype, but it should be designed so it can grow into a safer public product later.

The application will eventually support three modes:

* Historical: test strategies with past market data.
* Demo: simulate live/paper trading without real money.
* Real: execute real orders only after strong safety controls exist.

During the prototype phase, do not connect real exchanges, do not use real API keys, and do not execute user-provided strategy code.

## Repository structure

* `frontend/`: Next.js + TypeScript + Tailwind.
* `backend/`: Django + Django REST Framework.
* `engine/`: future Python trading/backtesting engine.
* `docs/`: project notes, API contracts, architecture decisions and planning.

## Working style

* Keep changes small and easy to review.
* Work on one task at a time.
* Prefer simple, readable code over clever code.
* Do not modify unrelated files.
* Do not refactor large areas unless explicitly asked.
* Do not introduce new dependencies unless clearly necessary.
* Inspect the existing code before making assumptions.
* Preserve the existing visual design unless the task is specifically about redesign.
* After every change, explain:

  * files changed
  * what was implemented
  * how to run it
  * how to test it
  * important limitations

## Security rules

This project may eventually deal with trading and exchange API keys, so security matters from the beginning.

* Never store API keys in plain text.
* Never hardcode secrets.
* Never commit `.env` files.
* Never use real exchange credentials in tests or mock data.
* Never execute user-provided Python code directly.
* Never use `eval` or `exec` with user-provided strategy code.
* Treat strategy code as plain text unless a safe sandbox is explicitly implemented later.
* Strategies must not have direct access to API keys.
* Strategies should eventually produce signals such as `BUY`, `SELL` or `HOLD`.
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

* Keep the dark professional trading dashboard style.
* Historical, Demo and Real modes should share the same visual layout.
* The Real mode must look blocked or protected during the prototype.
* Use mock data unless backend integration is explicitly part of the task.
* Keep React components readable and reasonably small.
* Avoid putting the entire dashboard in a single huge `page.tsx`.
* Prefer extracting dashboard sections into components under `src/components/`.
* Keep shared frontend types in a clear place, such as `src/lib/types.ts`.
* Use `NEXT_PUBLIC_API_URL` for browser-side API calls.
* Never put secrets in `NEXT_PUBLIC_` variables. They are exposed to the browser.
* Avoid installing UI libraries for now.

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

* Keep the backend minimal during the prototype.
* Create fake/mock endpoints before real trading logic.
* Treat `strategyCode` only as text.
* Do not execute `strategyCode`.
* Do not connect to Binance, Kraken or any real exchange unless explicitly requested in a future task.
* Do not create authentication until explicitly requested.
* Allow CORS from `http://localhost:3000` during local development.
* Keep API response keys stable and in English, for example `action`, `symbol`, `logs`.
* UI labels may be in Spanish, but API field names should remain consistent.

Useful commands:

```bash
cd backend
source .venv/bin/activate
python manage.py runserver
python manage.py test
```

## Planning and task documents

Task-specific details should not live permanently in this file.

Use `docs/` for temporary or evolving project information, such as:

* `docs/api-contracts.md`
* `docs/jira-plan.md`
* `docs/current-task.md`
* `docs/security-strategy-runner.md`

`AGENTS.md` should contain durable project rules. Specific endpoint examples, Jira tickets or sprint goals should go in documentation files or task prompts.
