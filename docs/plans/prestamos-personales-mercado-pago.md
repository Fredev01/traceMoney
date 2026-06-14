# Plan: Préstamos Personales Mercado Pago en sección Deudas

## Context

El usuario quiere una **nueva sección "Préstamos"** dentro de la página de Deudas para registrar y rastrear préstamos personales de Mercado Pago. Es conceptualmente distinto a las compras a MSI (`InstallmentPlan`):

- Los préstamos personales usan **CAT** (Costo Anual Total) como tasa, no `annual_interest_rate`
- Requieren guardar la **tabla de amortización completa** (interes, abono_capital, saldo_final por mes)
- No están ligados a una compra, sino a un préstamo en efectivo
- La tarjeta "Mercado Pago" se crea vía la UI existente de tarjetas

El `InstallmentCalculator` existente (`domain/installment_plan/installment_calculator.py`) usa la misma fórmula PMT pero:
1. Espera `annual_rate` como porcentaje (e.g., `71.22`, divide por 100 internamente)
2. Solo guarda el monto mensual, sin desglose de interés/capital por mes

Por eso se crea un nuevo agregado `PersonalLoan` con su propio calculador.

---

## Parte 1 — Backend

### 1.1 Nuevo dominio: `src/contexts/debts/domain/personal_loan/`

**`personal_loan_calculator.py`** — Calculador puro (sin dependencias):
```python
# cat_anual en decimal, e.g. 0.7122 para 71.22%
# tasa_mensual = cat_anual / 12
# cuota = capital × [r × (1+r)^n] / [(1+r)^n - 1]
# Retorna LoanCalculationResult con cuota, totalPagado, totalIntereses, amortizacion[]
```

**`personal_loan.py`** — Aggregate root:
```python
@dataclass
class PersonalLoan(AggregateRoot):
    id: UUID
    card_id: str
    concept: str
    capital: Decimal
    cat_anual: Decimal       # decimal, e.g. 0.7122
    plazo_meses: int
    loan_date: date
    cuota_mensual: Decimal   # calculado en create()
    total_pagado: Decimal
    total_intereses: Decimal
    payments: list[LoanPayment]
    created_at: datetime

    @classmethod
    def create(cls, card_id, concept, capital, cat_anual, plazo_meses, loan_date) -> "PersonalLoan":
        # Calcula cuota + amortización via PersonalLoanCalculator
        # Crea LoanPayment por cada mes con due_date = loan_date + relativedelta(months=i+1)
```

**`loan_payment.py`** — Entity (no es AggregateRoot):
```python
@dataclass
class LoanPayment:
    id: UUID
    loan_id: UUID
    month_number: int
    cuota: Decimal
    interes: Decimal
    abono_capital: Decimal
    saldo_final: Decimal
    due_date: date
    status: str              # PENDIENTE | PAGADO
    paid_at: datetime | None
    paid_amount: Decimal | None

    def mark_as_paid(self, paid_amount=None) -> None: ...
```

**`repository.py`** — ABC:
```python
class PersonalLoanRepository(ABC):
    @abstractmethod
    async def save(self, loan: PersonalLoan) -> None: ...
    @abstractmethod
    async def find_by_id(self, loan_id: UUID) -> PersonalLoan | None: ...
```

**`errors.py`**: `PersonalLoanNotFoundException`, `LoanPaymentNotFoundException`

---

### 1.2 Application layer (archivos flat, sin subdirectorios)

```
src/contexts/debts/application/commands/
    create_personal_loan_command.py      # card_id, concept, capital, cat_anual, plazo_meses, loan_date
    mark_loan_payment_as_paid_command.py # loan_id, payment_id, paid_amount?

src/contexts/debts/application/handlers/
    create_personal_loan_handler.py      # PersonalLoan.create() → repo.save() → retorna loan_id
    mark_loan_payment_as_paid_handler.py # repo.find_by_id → payment.mark_as_paid → repo.save
    find_personal_loans_by_month_handler.py

src/contexts/debts/application/queries/
    find_personal_loans_by_month_query.py  # year: int, month: int
```

Handlers siguen el mismo patrón que `create_installment_plan_handler.py` — nunca hacen commit.

---

### 1.3 Infrastructure

**ORM models** (`infrastructure/persistence/models/`):

`personal_loan_model.py` → tabla `personal_loans`:
- id, card_id (FK credit_cards.id), concept, capital, cat_anual, plazo_meses, loan_date
- cuota_mensual, total_pagado, total_intereses, created_at
- Relación: `payments` → list[LoanPaymentModel] (lazy="selectin")

`loan_payment_model.py` → tabla `loan_payments`:
- id, loan_id (FK personal_loans.id), month_number, cuota, interes, abono_capital, saldo_final
- due_date, status, paid_at, paid_amount

**Write repository** (`repositories/sqlalchemy_personal_loan_repository.py`):
Implementa `PersonalLoanRepository`. Patrón idéntico a `sqlalchemy_installment_plan_repository.py`.

**Read repository** (`query_models/personal_loan_read_repository.py`):
Retorna `list[LoanPaymentDetailResponse]` filtrado por mes/año. Query directa (no carga agregado).

---

### 1.4 Public read models (`src/contexts/debts/public/read_models.py`)

Agregar (frozen dataclasses):
```python
@dataclass(frozen=True)
class LoanPaymentDetailResponse:
    payment_id: str
    loan_id: str
    concept: str
    bank_name: str
    month_number: int
    cuota: Decimal
    interes: Decimal
    abono_capital: Decimal
    saldo_final: Decimal
    due_date: date
    status: str
    paid_amount: Decimal | None

@dataclass(frozen=True)
class MonthLoanSummaryResponse:
    year: int
    month: int
    payments: list[LoanPaymentDetailResponse]
    total: Decimal
```

---

### 1.5 Bootstrap — `src/contexts/debts/bootstrap.py`

Agregar registros en `register_commands()` y `register_queries()`:
```python
from src.contexts.debts.application.commands.create_personal_loan_command import CreatePersonalLoanCommand
from src.contexts.debts.application.commands.mark_loan_payment_as_paid_command import MarkLoanPaymentAsPaidCommand
from src.contexts.debts.application.queries.find_personal_loans_by_month_query import FindPersonalLoansByMonthQuery
# ... handlers e infra correspondientes

bus.register(CreatePersonalLoanCommand, CreatePersonalLoanHandler(loan_repo))
bus.register(MarkLoanPaymentAsPaidCommand, MarkLoanPaymentAsPaidHandler(loan_repo))
bus.register(FindPersonalLoansByMonthQuery, FindPersonalLoansByMonthHandler(loan_read))
```

Agregar `SqlAlchemyPersonalLoanRepository` y `PersonalLoanReadRepository` a las dependencias.

---

### 1.6 Web schemas — `src/web/schemas/debts.py`

```python
class CreatePersonalLoanPayload(BaseModel):
    card_id: str
    concept: str
    capital: Decimal
    cat_anual: Decimal      # decimal 0-1, e.g. 0.7122
    plazo_meses: int
    loan_date: date

class MarkLoanPaymentAsPaidPayload(BaseModel):
    paid_amount: Decimal | None = None
```

---

### 1.7 Routes — `src/web/routes/debts.py`

Nuevos endpoints:
```python
@router.post("/loans", status_code=201)
async def create_personal_loan(payload, bus=Depends(get_command_bus)):
    loan_id = await bus.dispatch(CreatePersonalLoanCommand(**payload.model_dump()))
    return {"id": loan_id}

@router.get("/loans/month")
async def get_loans_by_month(year: int, month: int, bus=Depends(get_query_bus)):
    return await bus.dispatch(FindPersonalLoansByMonthQuery(year=year, month=month))

@router.post("/loans/{loan_id}/payments/{payment_id}/pay", status_code=204)
async def mark_loan_payment_as_paid(loan_id, payment_id, payload, bus=Depends(get_command_bus)):
    ...
```

---

### 1.8 Migración Alembic

Después de añadir los modelos ORM y registrarlos en `alembic/env.py`:
```bash
alembic revision --autogenerate -m "add personal loans and loan payments tables"
alembic upgrade head
```

---

## Parte 2 — Frontend

### 2.1 Calculador: `frontend/lib/loan-calculator.ts`

Port directo del JS de referencia del spec:
```typescript
export interface AmortizationRow {
  mes: number; saldoInicial: number; interes: number;
  abonoCapital: number; cuota: number; saldoFinal: number;
}
export interface LoanCalculation {
  cuota: number; totalPagado: number; totalIntereses: number;
  amortizacion: AmortizationRow[];
}
export function calcularPrestamo(capital: number, catAnual: number, plazoMeses: number): LoanCalculation
// catAnual en decimal (0.7122 para 71.22%)
```

### 2.2 Tipos: `frontend/lib/types.ts`

```typescript
interface LoanPaymentDetail {
  payment_id: string; loan_id: string; concept: string; bank_name: string;
  month_number: number; cuota: number; interes: number;
  abono_capital: number; saldo_final: number;
  due_date: string; status: "PENDIENTE" | "PAGADO"; paid_amount: number | null;
}
interface MonthLoanSummary {
  year: number; month: number; payments: LoanPaymentDetail[]; total: number;
}
```

### 2.3 Store: `frontend/store/debts-store.ts`

Agregar al estado y acciones:
```typescript
loanSummary: MonthLoanSummary | null;
fetchLoansByMonth: (year: number, month: number) => Promise<void>;
createLoan: (data: CreatePersonalLoanPayload) => Promise<void>;
markLoanPaymentAsPaid: (loanId: string, paymentId: string, paidAmount?: number) => Promise<void>;
```

### 2.4 Nuevas tabs en `frontend/app/deudas/page.tsx`

Agregar dos tabs al array de navegación existente:

**Tab "nuevo-prestamo"** — Formulario de préstamo personal:
- Tarjeta (select desde `cards`, buscará Mercado Pago)
- Concepto (texto)
- Capital (number, en MXN)
- CAT anual % (number, e.g., 71.22)
- Plazo en meses (number)
- Fecha del préstamo (date)
- **Preview en tiempo real** (reacciona a cambios del form, sin submit):
  - Cuota mensual: `calcularPrestamo(capital, cat/100, plazo).cuota`
  - Total a pagar / Total intereses
  - Tabla de amortización plegable (acordeón)
- Submit → `createLoan({..., cat_anual: cat/100})` → switch a tab "prestamos"

**Tab "prestamos"** — Resumen mensual de pagos:
- Mismo selector año/mes que tab "resumen"
- Tabla: Banco | Concepto | Mes | Vence | Interés | Cuota | Estado | Acción
- Acción: marcar como pagado (misma lógica que `markAsPaid` de InstallmentPlan)
- Total del mes en tarjeta resumen

---

## Archivos creados / modificados

**Backend — nuevos:**
```
src/contexts/debts/domain/personal_loan/personal_loan_calculator.py
src/contexts/debts/domain/personal_loan/personal_loan.py
src/contexts/debts/domain/personal_loan/loan_payment.py
src/contexts/debts/domain/personal_loan/repository.py
src/contexts/debts/domain/personal_loan/errors.py
src/contexts/debts/application/commands/create_personal_loan_command.py
src/contexts/debts/application/commands/mark_loan_payment_as_paid_command.py
src/contexts/debts/application/handlers/create_personal_loan_handler.py
src/contexts/debts/application/handlers/mark_loan_payment_as_paid_handler.py
src/contexts/debts/application/handlers/find_personal_loans_by_month_handler.py
src/contexts/debts/application/queries/find_personal_loans_by_month_query.py
src/contexts/debts/infrastructure/persistence/models/personal_loan_model.py
src/contexts/debts/infrastructure/persistence/models/loan_payment_model.py
src/contexts/debts/infrastructure/persistence/repositories/sqlalchemy_personal_loan_repository.py
src/contexts/debts/infrastructure/persistence/query_models/personal_loan_read_repository.py
```

**Backend — modificados:**
```
src/contexts/debts/public/read_models.py       — nuevos read models
src/contexts/debts/bootstrap.py                — registrar comandos/queries
src/web/routes/debts.py                        — 3 nuevos endpoints
src/web/schemas/debts.py                       — 2 nuevos payloads
alembic/env.py                                 — importar nuevos modelos ORM
alembic/versions/xxxx_add_personal_loans.py    — nueva migración (generada)
```

**Frontend — nuevos:**
```
frontend/lib/loan-calculator.ts
```

**Frontend — modificados:**
```
frontend/lib/types.ts
frontend/store/debts-store.ts
frontend/app/deudas/page.tsx
```

---

## Verificación

1. **Migración**: `alembic upgrade head` — tablas `personal_loans` y `loan_payments` creadas
2. **Backend endpoints** (Swagger en `/docs`):
   - `POST /api/v1/debts/loans` con body `{ card_id, concept, capital: 500, cat_anual: 0.7122, plazo_meses: 3, loan_date }` → 201 + id
   - `GET /api/v1/debts/loans/month?year=2026&month=6` → lista de pagos del mes
   - `POST /api/v1/debts/loans/{id}/payments/{pid}/pay` → 204
3. **Calculadora** (unit test mental): `calcularPrestamo(500, 0.7122, 3)` → cuota ≈ 185.20, totalIntereses ≈ 55.60
4. **Frontend** (`npm run dev`):
   - Agregar tarjeta "Mercado Pago" en tab tarjetas
   - Tab "nuevo-prestamo": ingresar $500, 71.22%, 3 meses → preview muestra $185.20/mes → guardar
   - Tab "préstamos": aparece el pago de junio 2026 con estado PENDIENTE → marcar como pagado
