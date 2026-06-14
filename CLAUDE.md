# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

TraceMoney — a personal finance web app (expenses, income, debts, dashboard). Single-user, no auth, currency is MXN, UI copy is in **Spanish**. The backend lives at the repo root (`src/`), the Next.js frontend in `frontend/`. The repo root is **not** a git repo; `frontend/` is its own git repo.

The canonical spec and architecture rationale is `docs/plans/TraceMoney-MVP-Architecture.md` — read it before adding features or contexts.

## Commands

### Backend (repo root)
```bash
python -m venv .venv && .venv\Scripts\activate     # Windows
pip install -e ".[test,dev]"

alembic upgrade head                                # apply migrations
python scripts/seed_categories.py                   # seed default expense categories (run once after migrating)
uvicorn main:app --reload --port 8000               # API at :8000, Swagger at /docs

# Tests
pytest tests/ -m "not integration"                  # unit tests (no Docker)
pytest tests/ -m integration                        # integration tests (testcontainers spins up real PostgreSQL via Docker)
pytest tests/path/to/test_file.py::test_name        # single test
ruff check . && mypy src                            # lint + typecheck

# After changing a domain/ORM model, generate a migration:
alembic revision --autogenerate -m "description"
```
Note: `tests/` does not exist yet — the suite is unwritten. Migration files in `alembic/versions/*.py` are gitignored.

### Frontend (`frontend/`)
```bash
cd frontend
npm install
npm run dev      # :3000
npm run build
npm run lint     # eslint (flat config, eslint.config.mjs)
```
`NEXT_PUBLIC_API_URL` (in `frontend/.env.local`) points at the backend, default `http://localhost:8000/api/v1`.

> **Frontend version warning** (see `frontend/AGENTS.md`): this uses Next.js 16 + React 19 + Tailwind v4, which have breaking changes vs. older training data. Consult `frontend/node_modules/next/dist/docs/` before writing frontend code. The frontend uses the **root `app/` directory** (not `src/app/`), despite what the architecture doc's tree shows.

## Backend architecture

Clean Architecture + DDD + CQRS, organized by **bounded context** under `src/contexts/`. Active contexts: `expenses`, `income`, `debts`, `analytics` (plus the `shared` kernel and `entrypoints`). `budget` is specced for Phase 2 but not built.

> **Drift warning:** the canonical anatomy below is the **target** convention for all new and refactored code. Most existing contexts predate it — they currently use per-action domain-flat folders (`application/commands/create_expense/create_expense_command.py` + `..._handler.py` colocated), a single `mappers/` layer, `public/events/` & `public/read_queries/` subfolders, no `bootstrap.py`, no outbox, and handlers that open the UoW + publish events themselves. When you touch a context, move it toward the canonical structure; don't blindly copy the old layout.

### Mandatory anatomy of every context

Every bounded context follows this structure. The domain organizes its concepts in **subfolders per aggregate** (not flat).

```
contexts/<name>/
  __init__.py
  domain/
    <aggregate>/                  ← One folder per aggregate root
      <aggregate>.py              ← Aggregate root with all business logic
      value_objects.py            ← Value objects exclusive to this aggregate
      events.py                   ← DomainEvent subclasses (frozen dataclasses) — internal only
      errors.py                   ← DomainError subclasses specific to this aggregate
      repository.py               ← AbstractRepository (ABC) — no infra dependencies
      specification.py            ← Domain specifications (Specification pattern)
      criteria.py                 ← Criteria: groups filters, ordering and pagination (immutable)
  application/
    commands/   <action>_command.py    ← Immutable dataclass, primitive types only
    queries/    <action>_query.py       ← Immutable dataclass with read parameters
    handlers/   <action>_handler.py     ← One per action; uses repo; NEVER commits
    consumers/  on_<event>.py            ← Handlers for integration events from other contexts
    services/   <service>.py             ← Application services (e.g. authorization policies)
  infrastructure/
    persistence/
      models/          <aggregate>_model.py            ← ORM model (inherits shared Base)
      repositories/    <aggregate>_repository.py       ← Write impl — returns aggregates
      query_models/    <aggregate>_read_repository.py  ← Read impl — returns read models directly
  public/
    events.py          ← Stable, versioned integration events (published post-commit via outbox)
    read_models.py     ← Frozen dataclasses for cross-context reads
    services.py        ← Synchronous capability ABCs exposed to other contexts
    errors.py          ← Public error hierarchy caught by entrypoints
  bootstrap.py         ← Assembles this context's CommandBus, QueryBus and handlers
```

### Layer rules

- **`domain/<aggregate>/`** — Pure Python `dataclasses`, **zero SQLAlchemy**. The aggregate root is the consistency boundary, holds all business logic, and accumulates domain events. Value objects are immutable (frozen) with validation in `__post_init__`. Repository ABCs import only from the kernel and the same aggregate. Domain `events.py` are **internal** — never exported outside the context (cross-context communication goes through `public/events.py`). `specification.py` expresses filtering rules as domain objects; `criteria.py` groups specs + ordering + pagination, immutably.
- **`application/`** — CQRS, one handler per action under `handlers/`. Commands and queries are immutable dataclasses carrying **primitive types only**. Handlers receive command/query + repo (injected) and **never commit** — the Unit of Work is owned and committed by `entrypoints/`. `consumers/on_<event>.py` react to integration events from other contexts. `services/` holds application services (e.g. authorization policies).
- **`infrastructure/persistence/`** — `models/` are SQLAlchemy models, **never exposed outside infra**. `repositories/` is the **write** side (loads/saves aggregates, publishes integration events via `shared.messaging.OutboxWriter` — the outbox pattern). `query_models/` is the **read** side: read repositories that return `public/read_models.py` projections directly, bypassing aggregates.
- **`public/`** — the **only** surface other contexts may import. `events.py` (stable, versioned integration events, published post-commit via the outbox), `read_models.py` (immutable projections for cross-context reads), `services.py` (synchronous capability ABCs), `errors.py` (public error hierarchy that entrypoints catch). Never reach into another context's `domain/` or `infrastructure/`.
- **`bootstrap.py`** — wires the context's `CommandBus`/`QueryBus` to its handlers, so `entrypoints/` and consumers dispatch through the bus rather than instantiating handlers directly.

### Pattern → location quick reference

| Pattern | Location |
|---|---|
| Aggregate | `domain/<aggregate>/<aggregate>.py` |
| Value Objects | `domain/<aggregate>/value_objects.py` (validate in `__post_init__`) |
| Domain Events (internal) | `domain/<aggregate>/events.py` — never leave the context |
| Repository ABC | `domain/<aggregate>/repository.py` — kernel + same-aggregate imports only |
| Specification / Criteria | `domain/<aggregate>/specification.py`, `criteria.py` |
| Commands / Queries | `application/commands/`, `application/queries/` — immutable, primitives only |
| Handlers | `application/handlers/` — one per action, never commits |
| Consumers | `application/consumers/on_<event>.py` |
| ORM Models | `infrastructure/persistence/models/` — never leave infra |
| Write Repository | `infrastructure/persistence/repositories/` — returns aggregates |
| Read Repository | `infrastructure/persistence/query_models/` — returns read models |
| Outbox | `shared.messaging.OutboxWriter`, called inside write repositories |
| Unit of Work | Injected from `entrypoints/`; handlers never commit |
| Integration Events | `public/events.py` — versioned, post-commit via outbox |
| Read Models | `public/read_models.py` — immutable cross-context projections |

`entrypoints/` holds FastAPI routers (one per context), registered in `main.py` under `/api/v1`. Routers own the Unit of Work (commit/rollback around handler dispatch), define Pydantic request `*Payload` models, dispatch via the context's bus, and translate the `public/errors.py` hierarchy → `HTTPException` (422 for validation, 404 when the error code ends in `NOT_FOUND`).

### Shared kernel (`src/contexts/shared/`)
- `domain/` — base classes: `AggregateRoot` (records/pulls domain events), `Entity`, `ValueObject`, `DomainEvent`, `DomainException` (carries `.message` + `.code`).
- `infrastructure/` —
  - `database.py`: async engine, `AsyncSessionFactory`, `Base` (DeclarativeBase — ORM models inherit this), `get_session` dependency.
  - `dependencies.py`: FastAPI DI providers (`get_uow`, `get_*_repo`, `get_event_bus`). The event bus is a module-level singleton. **New repos must be wired here.**
  - `unit_of_work.py`: `SqlAlchemyUnitOfWork` — async context manager that commits on success, rolls back on exception.
  - `event_bus.py`, `sqlalchemy_criteria.py`, `settings.py` (pydantic-settings, reads `.env`). The outbox lives under `shared.messaging` (`OutboxWriter`).

### Adding a feature (canonical flow)
1. Domain: aggregate, value objects, events, errors, repository ABC, specification/criteria under `<context>/domain/<aggregate>/`.
2. Application: `*_command.py`/`*_query.py` + matching `handlers/*_handler.py` (handler never commits).
3. Infrastructure: ORM model in `models/`, write repo in `repositories/` (publish integration events via `OutboxWriter`), read repo in `query_models/`.
4. Public: declare cross-context integration events in `public/events.py`, read projections in `public/read_models.py`, surfaced errors in `public/errors.py`.
5. Register the model's import in `alembic/env.py` (models are only discovered if imported there) and `alembic revision --autogenerate`.
6. Wire handlers into the context's `bootstrap.py` and the repo provider in `shared/infrastructure/dependencies.py`.
7. Add/extend the router in `entrypoints/`, which owns the UoW and dispatches through the bus.

## Frontend architecture

Next.js App Router. Routes under `frontend/app/` (`gastos`, `ingresos`, `deudas`, `configuracion`, plus `/` dashboard). `lib/api.ts` is the HTTP client to the backend, `lib/types.ts` shared types, `lib/utils.ts` helpers. State in Zustand stores under `store/`. UI in `components/` (`ui/`, `layout/`). Charts via Recharts, styling via Tailwind v4.
