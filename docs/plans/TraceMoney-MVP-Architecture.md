# Plan: TraceMoney — App de Finanzas Personales

## Context

El usuario lleva actualmente el control de sus finanzas en hojas de Excel. El objetivo es construir una app web profesional que centralice gastos, ingresos, deudas y ofrezca un dashboard para toma de decisiones financieras. App personal sin autenticación, moneda MXN, interfaz en español. El stack técnico ya fue definido; este documento detalla la especificación funcional completa y la arquitectura de implementación.

---

## Stack Tecnológico Definitivo

### Frontend (`/frontend`)
- **Framework**: Next.js 15 + TypeScript (App Router)
- **Estilos**: Tailwind CSS
- **State Management**: Zustand
- **Gráficas**: **Recharts** — mejor integración con React, TypeScript nativo, composable, SSR-compatible con Next.js, 9M descargas semanales

### Backend (raíz del proyecto, carpeta `src/`)
- **Framework**: FastAPI
- **ORM**: SQLAlchemy 2.x (async)
- **Serialización API**: Pydantic v2 (schemas de entrada/salida en capa de presentación)
- **Modelado de dominio**: Python `dataclasses` puros — Entidades con IDs como `uuid.UUID`, Value Objects (frozen dataclasses), DTOs, Aggregates. **Sin dependencias de SQLAlchemy en el dominio.**
- **Base de datos**: PostgreSQL
- **Migraciones**: Alembic
- **Tests**: `pytest` + `pytest-asyncio` (unitarios); `pytest` + `testcontainers-python` (integración con PostgreSQL real en Docker)

### Patrones de Arquitectura
- **Clean Architecture** + **DDD** completo
- **CQRS**: Commands + Handlers (capa application), Queries + Handlers
- **Patterns**: Repository, Criteria, Specification, Unit of Work
- **Event Bus**: In-memory (fase 1)

---

## Bounded Contexts

| Contexto | Responsabilidad | Lenguaje Ubicuo |
|----------|-----------------|-----------------|
| `expenses` | Registro y gestión de gastos | Gasto, Categoría, Etiqueta, GastoRecurrente |
| `income` | Registro de ingresos | Ingreso, FuenteIngreso |
| `debts` | Tarjetas crédito, préstamos, deudas informales | Deuda, Tarjeta, Cuota, Abono, PlanDePago |
| `budget` | Presupuestos por categoría y global | Presupuesto, LímitePresupuesto, Alerta |
| `analytics` | Dashboard y proyecciones (solo lectura) | Reporte, Balance, Proyección |

---

## Estructura de Carpetas

```
traceMoney/                          # Raíz del proyecto (backend)
├── src/
│   └── contexts/
│       ├── expenses/
│       │   ├── application/
│       │   │   ├── commands/
│       │   │   │   ├── create_expense/
│       │   │   │   │   ├── create_expense_command.py    # dataclass
│       │   │   │   │   └── create_expense_handler.py
│       │   │   │   ├── update_expense/
│       │   │   │   ├── delete_expense/
│       │   │   │   └── create_recurring_expense/
│       │   │   └── queries/
│       │   │       ├── find_expenses_by_week/
│       │   │       │   ├── find_expenses_by_week_query.py  # dataclass
│       │   │       │   └── find_expenses_by_week_handler.py
│       │   │       └── find_expenses_by_month/
│       │   ├── domain/
│       │   │   ├── expense.py                # Aggregate Root
│       │   │   ├── expense_id.py             # Value Object
│       │   │   ├── expense_amount.py         # Value Object
│       │   │   ├── expense_tag.py            # Value Object (FIJO/VARIABLE/HORMIGA)
│       │   │   ├── payment_method.py         # Value Object
│       │   │   ├── category.py               # Entity
│       │   │   ├── category_id.py            # Value Object
│       │   │   ├── recurring_expense.py      # Entity
│       │   │   ├── expense_repository.py     # Repository interface (abstract)
│       │   │   ├── category_repository.py    # Repository interface (abstract)
│       │   │   ├── expense_criteria.py       # Criteria / Specification
│       │   │   └── exceptions/
│       │   │       ├── invalid_amount_exception.py
│       │   │       └── expense_not_found_exception.py
│       │   ├── infrastructure/
│       │   │   └── persistence/
│       │   │       ├── models/
│       │   │       │   ├── expense_model.py          # SQLAlchemy Table model (ORM)
│       │   │       │   └── category_model.py
│       │   │       ├── repositories/
│       │   │       │   ├── sqlalchemy_expense_repository.py
│       │   │       │   └── sqlalchemy_category_repository.py
│       │   │       └── mappers/
│       │   │           ├── expense_mapper.py          # Entity ↔ Model
│       │   │           └── category_mapper.py
│       │   └── public/
│       │       ├── events/
│       │       │   └── expense_created_event.py    # dataclass, hereda DomainEvent
│       │       ├── read_queries/
│       │       │   └── expense_response.py         # dataclass DTO de lectura
│       │       ├── services/
│       │       └── errors/
│       │
│       ├── income/
│       │   ├── application/
│       │   │   ├── commands/
│       │   │   │   └── create_income/
│       │   │   └── queries/
│       │   │       └── find_income_by_month/
│       │   ├── domain/
│       │   │   ├── income.py                 # Aggregate Root (dataclass)
│       │   │   ├── income_id.py              # Value Object (frozen dataclass, uuid.UUID)
│       │   │   ├── income_amount.py          # Value Object
│       │   │   ├── income_source.py          # Value Object
│       │   │   ├── income_repository.py
│       │   │   └── exceptions/
│       │   ├── infrastructure/
│       │   │   └── persistence/
│       │   │       ├── models/
│       │   │       ├── repositories/
│       │   │       └── mappers/
│       │   └── public/
│       │
│       ├── debts/
│       │   ├── application/
│       │   │   ├── commands/
│       │   │   │   ├── create_credit_card/
│       │   │   │   ├── create_purchase_installment_plan/
│       │   │   │   ├── mark_payment_as_paid/
│       │   │   │   ├── add_extra_payment/        # abono extra → recalcula
│       │   │   │   └── create_informal_debt/
│       │   │   └── queries/
│       │   │       ├── find_debts_by_month/
│       │   │       └── find_debt_projection/
│       │   ├── domain/
│       │   │   ├── credit_card.py            # Aggregate Root (dataclass)
│       │   │   ├── installment_plan.py       # Aggregate Root (compra a meses)
│       │   │   ├── monthly_payment.py        # Entity (cuota mensual)
│       │   │   ├── personal_loan.py          # Aggregate Root
│       │   │   ├── informal_debt.py          # Aggregate Root
│       │   │   ├── debt_id.py                # Value Object (frozen dataclass, uuid.UUID)
│       │   │   ├── interest_rate.py          # Value Object
│       │   │   ├── payment_status.py         # Value Object (PENDIENTE/PAGADO)
│       │   │   ├── installment_calculator.py # Domain Service
│       │   │   ├── debt_repository.py
│       │   │   └── exceptions/
│       │   │       ├── payment_already_paid_exception.py
│       │   │       └── invalid_interest_rate_exception.py
│       │   ├── infrastructure/
│       │   │   └── persistence/
│       │   │       ├── models/
│       │   │       ├── repositories/
│       │   │       └── mappers/
│       │   └── public/
│       │       ├── events/
│       │       │   ├── payment_marked_as_paid_event.py
│       │       │   └── extra_payment_applied_event.py
│       │       └── read_queries/
│       │
│       ├── budget/
│       │   ├── application/
│       │   │   ├── commands/
│       │   │   │   ├── set_monthly_budget/
│       │   │   │   └── set_category_budget/
│       │   │   └── queries/
│       │   │       └── get_budget_status/
│       │   ├── domain/
│       │   │   ├── budget.py                 # Aggregate Root
│       │   │   ├── category_limit.py         # Value Object
│       │   │   ├── budget_alert.py           # Entity
│       │   │   ├── budget_repository.py
│       │   │   └── exceptions/
│       │   ├── infrastructure/
│       │   └── public/
│       │       └── events/
│       │           └── budget_limit_exceeded_event.py
│       │
│       ├── analytics/
│       │   ├── application/
│       │   │   └── queries/
│       │   │       ├── get_dashboard_summary/
│       │   │       ├── get_expense_breakdown/
│       │   │       ├── get_monthly_balance/
│       │   │       └── get_debt_projection/
│       │   ├── domain/
│       │   │   ├── balance_summary.py        # dataclass DTO
│       │   │   └── debt_projection.py        # dataclass DTO
│       │   ├── infrastructure/
│       │   │   └── analytics_query_repository.py  # lectura directa SQL optimizada
│       │   └── public/
│       │       └── read_queries/
│       │
│       ├── entrypoints/                     # Presentación (FastAPI routers)
│       │   ├── __init__.py
│       │   ├── expenses_router.py           # POST /expenses, GET /expenses
│       │   ├── income_router.py
│       │   ├── debts_router.py
│       │   ├── budget_router.py
│       │   └── analytics_router.py
│       │
│       └── shared/
│           ├── domain/
│           │   ├── aggregate_root.py        # Base class con lista de domain events
│           │   ├── entity.py                # Base class
│           │   ├── value_object.py          # Base class (frozen dataclass)
│           │   ├── domain_event.py          # Base class (dataclass)
│           │   └── domain_exception.py      # Base class para excepciones de dominio
│           ├── application/
│           │   ├── command_bus.py           # Despacha commands a handlers
│           │   ├── query_bus.py             # Despacha queries a handlers
│           │   ├── command.py               # Base class (dataclass)
│           │   └── query.py                 # Base class (dataclass)
│           └── infrastructure/
│               ├── event_bus.py             # In-memory event bus
│               ├── unit_of_work.py          # UoW con SQLAlchemy session
│               └── sqlalchemy_criteria.py   # Criteria/Specification base para SQLAlchemy
│
├── main.py                                  # FastAPI app, registra routers
├── alembic/
│   ├── versions/
│   └── env.py
├── pyproject.toml
├── .env
│
└── frontend/                                # Next.js App
    ├── src/
    │   ├── app/
    │   │   ├── layout.tsx
    │   │   ├── page.tsx                     # Dashboard (ruta raíz)
    │   │   ├── gastos/
    │   │   │   └── page.tsx
    │   │   ├── ingresos/
    │   │   │   └── page.tsx
    │   │   ├── deudas/
    │   │   │   └── page.tsx
    │   │   └── configuracion/
    │   │       └── page.tsx
    │   ├── components/
    │   │   ├── ui/                          # Componentes base (shadcn/ui)
    │   │   ├── dashboard/
    │   │   ├── expenses/
    │   │   ├── debts/
    │   │   └── budget/
    │   ├── stores/                          # Zustand stores
    │   │   ├── expenses-store.ts
    │   │   ├── debts-store.ts
    │   │   └── ui-store.ts
    │   └── lib/
    │       ├── api/                         # Clientes HTTP hacia FastAPI
    │       └── utils/
    └── package.json
```

---

## Especificación Funcional (por módulo)

### Módulo 1: Gastos

**Formulario** — campos:
- Monto (requerido, MXN)
- Fecha (default = hoy, editable)
- Descripción / concepto
- Método de pago: Efectivo | Débito | Crédito | Transferencia
- Categoría + Subcategoría (predefinidas + personalizables)
- Etiqueta: `FIJO` | `VARIABLE` | `HORMIGA`

**Gastos recurrentes**: definir una vez (nombre, monto, día del mes, categoría), se generan automáticamente como registros PENDIENTE cada mes

**Vistas**: Toggle semanal ↔ mensual, filtros por categoría/etiqueta/método, búsqueda por descripción

---

### Módulo 2: Ingresos

Formulario simple: monto, fuente (enum personalizable), fecha, nota opcional

---

### Módulo 3: Deudas

**3A — Tarjetas de Crédito + Compras MSI**
- Catálogo de tarjetas: banco, límite, fecha de corte, fecha límite de pago
- Registro de compra: tarjeta, concepto, monto total, # meses, fecha de compra, tasa de interés (0% para MSI o % anual)
- `InstallmentCalculator` (Domain Service): genera las cuotas mensuales automáticamente
- Flujo híbrido: ajuste manual de monto por cuota + abono extra con recálculo automático
- Status por cuota: PENDIENTE → PAGADO, con historial

**3B — Préstamos Personales**: flujo idéntico a tarjetas

**3C — Deudas Informales**: tipo (debo/me deben), persona, monto, descripción, pagos parciales, estado

**Vista resumen** (equivalente al Excel actual): tabla por mes → banco/concepto → monto → status

---

### Módulo 4: Dashboard

| Sección | Contenido | Componente Recharts |
|---------|-----------|---------------------|
| Resumen general | Balance mes actual, ahorro neto, deuda total activa | Cards/KPIs |
| Breakdown de gastos | Distribución por categoría, top 5 | `PieChart` + `BarChart` |
| Balance mes a mes | Ingresos vs Gastos vs Pagos (12 meses) | `ComposedChart` |
| Proyección de deudas | Evolución del saldo por deuda | `AreaChart` |
| Presupuesto | Progreso global + por categoría | `RadialBarChart` + barras de progreso |

Colores de alertas: verde (<70%) → amarillo (70-90%) → rojo (>90%)

---

### Módulo 5: Configuración

- CRUD de categorías y subcategorías
- CRUD de tarjetas (catálogo)
- Configuración de presupuestos (global + por categoría)
- Gestión de gastos recurrentes

---

### Exportación (Fase 2)

- Excel/CSV: datos filtrados por rango de fechas
- PDF: reporte mensual/anual con gráficas

---

## DDD — Elementos Clave

### Shared Kernel (`shared/domain/`)

```python
# value_object.py
@dataclass(frozen=True)
class ValueObject: ...

# domain_event.py
@dataclass(frozen=True)
class DomainEvent:
    occurred_on: datetime
    aggregate_id: uuid.UUID

# aggregate_root.py
@dataclass
class AggregateRoot:
    _domain_events: list[DomainEvent] = field(default_factory=list)
    def record(self, event: DomainEvent): ...
    def pull_domain_events(self) -> list[DomainEvent]: ...
```

### Entities + Value Objects (Python puro, sin ORM)

```python
# expenses/domain/expense_id.py
@dataclass(frozen=True)
class ExpenseId(ValueObject):
    value: uuid.UUID

    @classmethod
    def generate(cls) -> "ExpenseId":
        return cls(value=uuid.uuid4())

    @classmethod
    def from_string(cls, value: str) -> "ExpenseId":
        return cls(value=uuid.UUID(value))

# expenses/domain/expense.py
@dataclass
class Expense(AggregateRoot):
    id: ExpenseId
    amount: ExpenseAmount          # Value Object
    description: str
    category_id: CategoryId        # Value Object
    tag: ExpenseTag                # Value Object (enum FIJO/VARIABLE/HORMIGA)
    payment_method: PaymentMethod  # Value Object (enum)
    date: date
    created_at: datetime

    @classmethod
    def create(cls, ...) -> "Expense":
        expense = cls(...)
        expense.record(ExpenseCreatedEvent(...))
        return expense
```

### Mapper Pattern (Infraestructura)

```python
# expenses/infrastructure/persistence/mappers/expense_mapper.py
class ExpenseMapper:
    @staticmethod
    def to_model(expense: Expense) -> ExpenseModel:        # Entity → ORM Model (write)
        return ExpenseModel(
            id=str(expense.id.value),
            amount=expense.amount.value,
            tag=expense.tag.value,
            ...
        )

    @staticmethod
    def to_entity(model: ExpenseModel) -> Expense:         # ORM Model → Entity (read)
        return Expense(
            id=ExpenseId(uuid.UUID(model.id)),
            amount=ExpenseAmount(Decimal(model.amount)),
            tag=ExpenseTag(model.tag),
            ...
        )
```

### CQRS — Application Layer

```python
# Command (dataclass inmutable)
@dataclass(frozen=True)
class CreateExpenseCommand:
    amount: Decimal
    description: str
    category_id: str               # str UUID recibido desde la API
    tag: str                       # FIJO | VARIABLE | HORMIGA
    payment_method: str
    date: date

# Handler
class CreateExpenseHandler:
    def __init__(self, repo: ExpenseRepository, uow: UnitOfWork, bus: EventBus): ...
    async def handle(self, command: CreateExpenseCommand) -> None: ...

# Query (dataclass inmutable)
@dataclass(frozen=True)
class FindExpensesByWeekQuery:
    week_start: date
    week_end: date

# Handler devuelve DTOs (dataclasses)
class FindExpensesByWeekHandler:
    async def handle(self, query: FindExpensesByWeekQuery) -> list[ExpenseResponse]: ...
```

### Unit of Work

```python
class UnitOfWork:
    async def __aenter__(self) -> "UnitOfWork": ...
    async def __aexit__(self, *args): ...
    async def commit(self): ...
    async def rollback(self): ...
```

### Criteria / Specification

```python
@dataclass
class ExpenseCriteria:
    category_id: uuid.UUID | None = None
    tag: str | None = None
    date_from: date | None = None
    date_to: date | None = None
    payment_method: str | None = None
    order_by: str = "date"
    order: str = "DESC"
    limit: int = 50
    offset: int = 0
```

### Verificación del Stack de Tests

```python
# test_create_expense_handler.py (unitario)
def test_create_expense_creates_domain_event():
    repo = FakeExpenseRepository()
    uow = FakeUnitOfWork()
    bus = FakeEventBus()
    handler = CreateExpenseHandler(repo, uow, bus)
    command = CreateExpenseCommand(amount=Decimal("150.00"), ...)
    handler.handle(command)
    assert len(bus.published_events) == 1
    assert isinstance(bus.published_events[0], ExpenseCreatedEvent)

# test_sqlalchemy_expense_repository.py (integración — requiere Docker)
@pytest.mark.integration
async def test_save_and_find_expense(pg_session):  # fixture de testcontainers
    repo = SqlAlchemyExpenseRepository(pg_session)
    expense = Expense.create(...)
    await repo.save(expense)
    found = await repo.find_by_id(expense.id)
    assert found.id == expense.id
```

---

## Priorización — MVP vs Fase 2

### MVP
1. Shared kernel (base DDD + event bus + unit of work + command/query bus)
2. `expenses` context completo (CRUD + categorías)
3. `debts` context — tarjetas de crédito + MSI (flujo completo)
4. `income` context (simple)
5. `analytics` context — queries del dashboard básico
6. Frontend: formulario gastos, vista deudas, dashboard secciones 1-3
7. `entrypoints` — routers REST

### Fase 2
8. Gastos recurrentes automáticos
9. `budget` context (presupuesto + alertas)
10. Préstamos personales y deudas informales (3B, 3C)
11. Dashboard completo (secciones 4-5)
12. Exportación Excel/PDF

---

## Verificación

1. **Domain**: Tests unitarios de `InstallmentCalculator` con compras MSI a 6 y 12 meses
2. **Repository**: Tests de integración con PostgreSQL para `SqlAlchemyExpenseRepository`
3. **Handler**: Tests unitarios mockeando repositorio y bus (verificar que el comando crea el aggregate y dispara eventos)
4. **API**: Tests de endpoints con `httpx.AsyncClient` + base de datos en memoria
5. **Frontend E2E**: Registrar un gasto → verificar que aparece en vista semanal → verificar que el dashboard actualiza el balance del mes
6. **Deudas flujo completo**: Crear compra a 6 meses → verificar 6 cuotas generadas → marcar 1 como pagada → hacer abono extra → verificar recálculo de cuotas restantes
