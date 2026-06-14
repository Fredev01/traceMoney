# Editar y Eliminar Planes y Préstamos

**Fecha de implementación:** 2026-06-11  
**Módulo:** Deudas (`src/contexts/debts/` + `frontend/app/deudas/`)

---

## Resumen

Se añadió la capacidad de editar y eliminar tanto planes de compra a meses (`InstallmentPlan`) como préstamos personales (`PersonalLoan`). Los íconos de acción sueltos en las tablas fueron reemplazados por un menú de 3 puntos (kebab menu) contextual por fila.

Adicionalmente se corrigieron dos bugs críticos descubiertos durante el desarrollo:

1. `IntegrityError: null value in column "plan_id"` al marcar cuotas anteriores como pagadas.
2. `ForeignKeyViolationError` al intentar eliminar un plan físicamente.

---

## Reglas de negocio

| Escenario | Eliminación | Edición de campos |
|---|---|---|
| 0 pagos PAGADO | Hard delete físico (cascade a cuotas) | Todos los campos + recalcula cuotas |
| ≥ 1 pago PAGADO | Soft delete → `status = CANCELADO` | Solo `concept` |
| Ya CANCELADO | Error `PLAN_ALREADY_CANCELLED` | Bloqueado |

**Visibilidad post-cancelación:**
- Cuotas PENDIENTE de planes CANCELADOS → ocultas en todas las vistas.
- Cuotas PAGADO de planes CANCELADOS → siguen visibles en Resumen mensual (historial).

Misma lógica aplica para préstamos (`PersonalLoan`).

---

## Cambios de base de datos

### Migración: `7786941d6ec5_add_status_to_plans_and_loans.py`

```sql
ALTER TABLE installment_plans ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'ACTIVO';
ALTER TABLE personal_loans    ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'ACTIVO';
```

> Se usó `server_default='ACTIVO'` en la migración para que filas existentes reciban el valor sin error `NOT NULL`.

---

## Backend

### ORM Models

**`installment_plan_model.py`**
- Agregado `status: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVO")`
- Ya tenía `cascade="all, delete-orphan"` en la relación `payments` (añadido en el fix anterior).

**`personal_loan_model.py`**
- Mismo campo `status`.
- Añadido `cascade="all, delete-orphan"` en la relación `payments`.

---

### Domain

#### `InstallmentPlan`

```python
status: str = field(default="ACTIVO")

@property
def has_paid_payments(self) -> bool:
    return any(p.status.is_paid for p in self.monthly_payments)

def cancel(self) -> None:
    if self.status == "CANCELADO":
        raise PlanAlreadyCancelledException()
    self.status = "CANCELADO"

def update_concept(self, concept: str) -> None:
    self.concept = concept

def update_all(self, concept, total_amount, num_installments,
               interest_rate, purchase_date, cut_day, payment_due_day) -> None:
    if self.has_paid_payments:
        raise PlanHasPaidPaymentsException()
    results = InstallmentCalculator.calculate(...)
    # actualiza todos los campos y reemplaza monthly_payments
```

Errores nuevos en `domain/installment_plan/errors.py`:
- `PlanHasPaidPaymentsException` (code=`PLAN_HAS_PAID_PAYMENTS`)
- `PlanAlreadyCancelledException` (code=`PLAN_ALREADY_CANCELLED`)

#### `PersonalLoan`

Mismo patrón: `status`, `has_paid_payments`, `cancel()`, `update_concept()`, `update_all()`.  
`update_all()` recalcula la tabla de amortización vía `PersonalLoanCalculator`.

Errores nuevos en `domain/personal_loan/errors.py`:
- `LoanHasPaidPaymentsException` (code=`LOAN_HAS_PAID_PAYMENTS`)
- `LoanAlreadyCancelledException` (code=`LOAN_ALREADY_CANCELLED`)

---

### Repository ABCs

`domain/installment_plan/repository.py`:
```python
@abstractmethod
async def delete(self, plan_id: DebtId) -> None: ...
```

`domain/personal_loan/repository.py`:
```python
@abstractmethod
async def delete(self, loan_id: uuid.UUID) -> None: ...
```

---

### Repository Implementations

`SqlAlchemyInstallmentPlanRepository.delete()`:
```python
async def delete(self, plan_id: DebtId) -> None:
    model = await self._session.get(InstallmentPlanModel, str(plan_id.value))
    if model:
        await self._session.delete(model)
        await self._session.flush()
```

> **Importante:** se usa `session.delete(model)` y NO `sqlalchemy.delete()` (bulk SQL). El bulk SQL bypasea el ORM cascade y provoca `ForeignKeyViolationError`. Ver sección de bugs corregidos.

Mismo patrón en `SqlAlchemyPersonalLoanRepository`.

---

### Read Repository — filtros de status

**`debt_read_repository.py`**
- `find_all_active()` → añadido `.where(InstallmentPlanModel.status == "ACTIVO")`
- `find_by_month()` → añadido `WHERE (plan.status = 'ACTIVO' OR payment.status = 'PAGADO')`; preserva historial de planes cancelados.
- Mapper de `find_all_active()` → incluye `interest_rate`, `credit_card_id`, `status` en `ActivePlanResponse`.
- Añadido método `find_by_id(loan_id: str) -> LoanDetailResponse | None`.

**`personal_loan_read_repository.py`**
- `find_by_month()` → mismo filtro `OR` para preservar historial.

---

### Read Models — campos nuevos en `public/read_models.py`

`ActivePlanResponse`:
```python
interest_rate: Decimal = Decimal("0")
credit_card_id: str = ""
status: str = "ACTIVO"
```

`LoanDetailResponse` (nuevo):
```python
loan_id: str
concept: str
capital: Decimal
cat_anual: Decimal
plazo_meses: int
loan_date: date
bank_name: str
card_id: str
status: str
```

---

### Commands y Handlers

| Comando | Handler | Descripción |
|---|---|---|
| `CancelInstallmentPlanCommand(plan_id)` | `CancelInstallmentPlanHandler` | Si `has_paid_payments` → soft delete; si no → hard delete |
| `UpdateInstallmentPlanCommand(plan_id, concept, …)` | `UpdateInstallmentPlanHandler` | Inyecta `CreditCardRepository` para obtener `cut_day`/`payment_due_day` |
| `CancelPersonalLoanCommand(loan_id)` | `CancelPersonalLoanHandler` | Misma lógica que planes |
| `UpdatePersonalLoanCommand(loan_id, concept, …)` | `UpdatePersonalLoanHandler` | No necesita card repo (loans usan `loan_date + N meses`) |
| `FindLoanByIdQuery(loan_id)` | `FindLoanByIdHandler` | Devuelve `LoanDetailResponse` para pre-llenar modal de edición |

---

### Bootstrap (`src/contexts/debts/bootstrap.py`)

```python
bus.register(CancelInstallmentPlanCommand, CancelInstallmentPlanHandler(plan_repo))
bus.register(UpdateInstallmentPlanCommand, UpdateInstallmentPlanHandler(plan_repo, card_repo))
bus.register(CancelPersonalLoanCommand, CancelPersonalLoanHandler(loan_repo))
bus.register(UpdatePersonalLoanCommand, UpdatePersonalLoanHandler(loan_repo))
bus.register(FindLoanByIdQuery, FindLoanByIdHandler(loan_read))
```

---

### HTTP Endpoints (`src/web/routes/debts.py`)

| Método | Ruta | Comando/Query | Respuesta |
|---|---|---|---|
| `DELETE` | `/debts/plans/{plan_id}` | `CancelInstallmentPlanCommand` | 204 |
| `PUT` | `/debts/plans/{plan_id}` | `UpdateInstallmentPlanCommand` | 204 |
| `GET` | `/debts/loans/{loan_id}` | `FindLoanByIdQuery` | 200 `LoanDetailResponse` |
| `DELETE` | `/debts/loans/{loan_id}` | `CancelPersonalLoanCommand` | 204 |
| `PUT` | `/debts/loans/{loan_id}` | `UpdatePersonalLoanCommand` | 204 |

Payload `PUT /debts/plans/{plan_id}`:
```python
class UpdateInstallmentPlanPayload(BaseModel):
    concept: str
    total_amount: Decimal | None = None
    num_installments: int | None = None
    annual_interest_rate: Decimal | None = None
    purchase_date: date | None = None
```

Payload `PUT /debts/loans/{loan_id}`:
```python
class UpdatePersonalLoanPayload(BaseModel):
    concept: str
    capital: Decimal | None = None
    cat_anual: Decimal | None = None
    plazo_meses: int | None = None
    loan_date: date | None = None
```

---

## Frontend

### Componente `ActionMenu` — `frontend/components/ui/action-menu.tsx`

Menú de 3 puntos reutilizable. Usa `MoreVertical` de lucide-react. Cierra al hacer clic fuera. Soporta separadores visuales entre ítems.

```typescript
type ActionMenuItem =
  | { separator: true }
  | {
      separator?: false;
      label: string;
      onClick: () => void;
      variant?: "default" | "danger";  // danger = texto rojo
      disabled?: boolean;
    };
```

### Tipos — `frontend/lib/types.ts`

Campos nuevos en `ActivePlan`: `interest_rate`, `credit_card_id`, `status`.  
Interfaces nuevas: `LoanDetail`, `UpdatePlanPayload`, `UpdateLoanPayload`.

### Store — `frontend/store/debts-store.ts`

Cinco acciones nuevas:

| Acción | API call | Refetch posterior |
|---|---|---|
| `cancelPlan(planId)` | `DELETE /debts/plans/{id}` | `fetchActivePlans` + `fetchByMonth` |
| `updatePlan(planId, data)` | `PUT /debts/plans/{id}` | `fetchActivePlans` + `fetchByMonth` |
| `cancelLoan(loanId)` | `DELETE /debts/loans/{id}` | `fetchLoansByMonth` |
| `updateLoan(loanId, data)` | `PUT /debts/loans/{id}` | `fetchLoansByMonth` |
| `fetchLoanDetail(loanId)` | `GET /debts/loans/{id}` | — (devuelve directamente) |

### Página — `frontend/app/deudas/page.tsx`

`ActionMenu` integrado en las 4 pestañas:

| Pestaña | Ítems del menú |
|---|---|
| **Resumen** (por fila de pago) | Marcar como pagado · Abono extra |
| **Planes** (por plan/acordeón) | Editar · Eliminar |
| **Préstamos** (por fila de pago) | Marcar como pagado · — · Editar préstamo · Eliminar préstamo |
| **Tarjetas** (por tarjeta) | Editar |

Tres modales nuevos:

- **EditPlanModal** — todos los campos si 0 pagos; solo concepto si ≥1 pago (campos financieros deshabilitados con aviso ámbar).
- **EditLoanModal** — carga `LoanDetail` async al abrir; mismas restricciones.
- **CancelConfirmModal** — mensaje diferenciado según `hasPaid`: explica soft delete vs hard delete al usuario.

---

## Bugs corregidos

### Bug 1: `IntegrityError — null value in column "plan_id"`

**Síntoma:** `POST /debts/plans/{id}/payments/bulk-pay` lanzaba `IntegrityError` al marcar cuotas de planes anteriores a la fecha actual.

**Causa raíz:** `SqlAlchemyInstallmentPlanRepository.save()` usaba un patrón delete+flush+add. Sin `cascade="all, delete-orphan"` en la relación, SQLAlchemy intentaba poner `plan_id = NULL` en las filas hijas de `monthly_payments` antes de borrar el padre (comportamiento por defecto de SQLAlchemy para relaciones sin cascade). Pero `plan_id` es `NOT NULL`.

**Fix:**
1. Cambiar `save()` a `session.merge(model)` — el merge actualiza en lugar de recrear.
2. Añadir `cascade="all, delete-orphan"` en `InstallmentPlanModel.payments`.

---

### Bug 2: `ForeignKeyViolationError` al eliminar un plan

**Síntoma:** `DELETE /debts/plans/{id}` lanzaba `ForeignKeyViolationError: Key (id)=(...) is still referenced from table "monthly_payments"`.

**Causa raíz:** El método `delete()` usaba `sqlalchemy.delete()` (bulk SQL):
```python
await self._session.execute(
    delete(InstallmentPlanModel).where(InstallmentPlanModel.id == ...)
)
```
El bulk SQL se ejecuta directamente en la base de datos sin pasar por el ORM, por lo que `cascade="all, delete-orphan"` **no se activa**. La FK en `monthly_payments.plan_id` no tiene `ON DELETE CASCADE` a nivel de base de datos, así que Postgres rechaza el delete.

**Fix:** Usar delete ORM-level:
```python
async def delete(self, plan_id: DebtId) -> None:
    model = await self._session.get(InstallmentPlanModel, str(plan_id.value))
    if model:
        await self._session.delete(model)
        await self._session.flush()
```

`session.delete(model)` pasa por el identity map del ORM, activa el cascade y emite los DELETE de hijos antes del DELETE del padre.

> **Regla general:** Usar `session.delete(model)` para deletes que tengan cascade de hijos. Reservar `sqlalchemy.delete()` (bulk) solo para deletes sin dependencias o cuando se gestiona el orden manualmente.

---

## Checklist de verificación

- [ ] Eliminar plan sin pagos → desaparece de Planes y Resumen.
- [ ] Eliminar plan con pagos → desaparece de Planes y de cuotas pendientes; cuotas PAGADO siguen en Resumen histórico.
- [ ] Editar concepto de plan con pagos → solo cambia nombre.
- [ ] Editar plan sin pagos (cambiar cuotas/monto) → cuotas recalculadas.
- [ ] Mismos 4 casos para préstamos.
- [ ] Menú 3 puntos presente en las 4 pestañas.
- [ ] `GET /debts/plans/active` no devuelve planes CANCELADOS.
- [ ] `GET /debts/month?year=X&month=Y` no devuelve cuotas PENDIENTE de planes CANCELADOS.
