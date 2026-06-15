# Plan: Estado financiero de tarjetas (crédito + débito) y saldos por medio de pago

## Context

TraceMoney hoy registra gastos con un `payment_method` (EFECTIVO/DEBITO/CREDITO/TRANSFERENCIA) pero **sin vincularlos a una tarjeta concreta**, y solo existe el agregado `CreditCard` dentro del contexto `debts` (límite, día de corte, día de pago) usado para planes a meses y préstamos. No existe ningún concepto de tarjeta de débito, capital ni saldo.

El usuario quiere:
1. Ver el estado financiero de cada tarjeta de crédito (límite disponible, pagos a meses, compras realizadas).
2. Saber cuánto debe en cada tarjeta **antes de la fecha de corte** (cargos del ciclo abierto).
3. Asignar capital a tarjetas de débito; al registrar un gasto (débito o crédito) restar ese monto de la tarjeta correspondiente, aplicando cálculos/validaciones (p. ej. en qué fecha de pago cae un cargo de crédito).
4. En el dashboard, ver el monto del próximo pago de cada tarjeta de crédito.

**Decisiones tomadas:**
- **Contexto `accounts` unificado** que posee tarjetas de débito (con capital/saldo derivado) y de crédito (límite, corte, pago). Se **migra** la `CreditCard` actual de `debts` a `accounts`.
- **Saldo de débito tipo ledger derivado**: capital manual + ingresos abonables + transferencias lógicas entre tarjetas (solo dentro de la app, sin movimientos bancarios reales); los gastos de débito restan. El saldo se **deriva** (nunca se desincroniza al editar/borrar gastos).
- **Crédito: solo acumular cargos** (sin registro de pagos a TDC en esta fase); calcular en qué fecha de pago cae cada cargo reutilizando la lógica existente.
- **4 extras**: alertas de corte/pago próximos, indicador de utilización de crédito, estado de cuenta por tarjeta, proyección de flujo de efectivo.

Resultado esperado: cada gasto/ingreso se asocia a una tarjeta; el sistema calcula saldos de débito, deuda por tarjeta de crédito (antes y al corte), límite disponible, utilización y próximos pagos, y los muestra en el dashboard y en una vista de tarjetas.

---

## Approach general

Se reutiliza al máximo lo existente: la lógica de ciclos de facturación ya vive en `InstallmentCalculator._first_due_date` / `_due_date_for_month` (`src/contexts/debts/domain/installment_plan/installment_calculator.py`). Se extrae a un servicio de dominio compartido para que el cálculo de "en qué fecha de pago cae un cargo" y "ventana del ciclo actual" lo usen tanto `debts` como `analytics`.

División de responsabilidades:
- **`accounts`** (nuevo): CRUD de tarjetas débito/crédito, ledger de movimientos propios (capital, ajustes, transferencias), saldo de débito.
- **`expenses` / `income`**: ganan `account_id` y consultas de lectura agregadas por tarjeta.
- **`analytics`**: compone el panorama por tarjeta para el dashboard y el estado de cuenta.

---

## Phase 1 — Servicio de ciclo de facturación reutilizable

Extraer la lógica de fechas de corte/pago a un servicio de dominio puro reutilizable.

- Nuevo `src/contexts/shared/domain/billing_cycle.py`: funciones `first_due_date(purchase_date, cut_day, payment_due_day)`, `due_date_for_month(...)` y **nuevo** `current_cycle_window(today, cut_day) -> (cycle_start, cut_date)` para calcular "cargos antes del corte".
- Refactorizar `installment_calculator.py` para delegar en este servicio (mantener su API pública intacta).

## Phase 2 — Contexto `accounts` (backend)

Crear `src/contexts/accounts/` siguiendo la anatomía canónica de CLAUDE.md.

- **Domain** `domain/account/`:
  - `account.py` — agregado `Account` con `account_type` (DEBITO/CREDITO), `name`/`bank_name`, `color`. Campos de crédito: `credit_limit`, `cut_day`, `payment_due_day` (nulos para débito). Métodos `create_debit(...)`, `create_credit(...)`, `update(...)`.
  - `value_objects.py` — `AccountId`, `AccountType` (enum). Validación en `__post_init__`.
  - `movement.py` (entidad) — movimiento del ledger con `movement_type` (CAPITAL_INICIAL, AJUSTE_CAPITAL, TRANSFER_IN, TRANSFER_OUT), `amount` (con signo), `date`, `note`, `related_account_id` (para transferencias).
  - `events.py`, `errors.py`, `repository.py`, `criteria.py`.
- **Application** `application/`:
  - `commands/`: `create_account`, `update_account`, `assign_capital` (ajuste/capital inicial), `transfer_between_accounts` (crea par TRANSFER_OUT/TRANSFER_IN). Handlers correspondientes en `handlers/`.
  - `queries/`: `find_accounts`, `get_account_balance` (saldo débito derivado).
- **Infrastructure** `infrastructure/persistence/`:
  - `models/account_model.py` (tabla `accounts`), `models/account_movement_model.py` (tabla `account_movements`).
  - `repositories/account_repository.py` (write), `query_models/account_read_repository.py` (read: saldo derivado = Σ movimientos + Σ ingresos asignados − Σ gastos de débito asignados).
- **Public** `public/`: `read_models.py` (`AccountSummary`), `services.py` (ABC para listar/validar cuentas desde otros contextos), `errors.py`, `events.py`.
- `bootstrap.py` que arma CommandBus/QueryBus del contexto.
- Wire de repos en `src/contexts/shared/infrastructure/dependencies.py`.

> El saldo de débito se **deriva en lectura** (no se almacena un campo mutable), por lo que editar/borrar un gasto recalcula solo.

## Phase 3 — Migrar `CreditCard` de `debts` → `accounts`

- Migración Alembic que crea `accounts` + `account_movements` y **copia** las filas de `credit_cards` a `accounts` con `account_type='CREDITO'` **conservando los mismos `id`**, de modo que `installment_plan.credit_card_id` y `personal_loan.card_id` sigan siendo válidos.
- Actualizar `debts` para depender de `accounts` (vía `public/services.py` de accounts) en lugar de su propio `CreditCardModel`/repo.
- Registrar los nuevos modelos en `alembic/env.py`.

## Phase 4 — Vincular gastos e ingresos a tarjetas

- **Expenses**: agregar `account_id: AccountId | None` al agregado `Expense` (`domain/expense/expense.py`) y a `ExpenseModel`. Requerido cuando `payment_method` ∈ {DEBITO, CREDITO}; nulo para EFECTIVO/TRANSFERENCIA. Actualizar `CreateExpenseCommand`/handler, `UpdateExpenseCommand`/handler y `CreateExpensePayload`/`UpdateExpensePayload` en `expenses_router.py`.
  - **Validación al registrar**:
    - Débito: si el gasto deja el saldo negativo → advertencia no bloqueante (se permite, se marca sobregiro en UI).
    - Crédito: si excede el crédito disponible → advertencia; calcular la fecha de pago del cargo con el servicio de Phase 1.
  - Exponer en `expenses/public/read_models.py` sumas agregadas por tarjeta y por ciclo.
- **Income**: agregar `account_id` **opcional** a `Income`/`IncomeModel` y a `CreateIncomePayload`. Exponer suma de ingresos por cuenta en `income/public/read_models.py`.
- Migración Alembic para las nuevas columnas `account_id` en `expenses` e `incomes`.

## Phase 5 — Analytics: panorama por tarjeta, dashboard y extras

Extender `analytics` — `get_dashboard_summary_handler.py` y nuevos handlers/queries:

- **Por tarjeta de crédito** (nuevo read model `CreditCardStatusItem`):
  - `current_cycle_charges` = Σ gastos CREDITO de la tarjeta en el ciclo abierto → **"cuánto debo antes del corte"**.
  - `total_owed` = Σ cargos de crédito de la tarjeta + Σ saldos pendientes de installment plans.
  - `available_limit` = `credit_limit − total_owed`.
  - `utilization_pct` = `total_owed / credit_limit` con semáforo (**indicador de utilización**).
  - `next_payment_amount` / `next_payment_date` = cuotas de planes + cargos sueltos cuya fecha de pago (Phase 1) cae en el próximo pago → **dashboard "próximo pago por tarjeta"**.
- **Por tarjeta de débito**: `balance` derivado (Phase 2 read repo).
- **Alertas de corte/pago** (extra): días restantes a `cut_day`/`payment_due_day`; marcar las que vencen en ≤ N días.
- **Estado de cuenta por tarjeta** (extra): nuevo endpoint `GET /analytics/cards/{id}/statement` — movimientos del ciclo + cargos del periodo + planes vigentes.
- **Proyección de flujo de efectivo** (extra): nuevo handler que agrega los próximos ~6 meses de egresos (cuotas + cargos + préstamos + gastos fijos).
- Incluir **préstamos personales** en `total_debt_payments` del dashboard (gap conocido: hoy solo cuenta installment plans).

Routers afectados: `src/contexts/entrypoints/analytics_router.py` (nuevos endpoints `/analytics/cards/status`, `/analytics/cards/{id}/statement`, `/analytics/cashflow`).

## Phase 6 — Frontend (Next.js 16 / `frontend/app/`)

- **Navegación** (`components/layout/Sidebar.tsx`): nuevo ítem **"Tarjetas"** (`/tarjetas`).
- **Nueva página `app/tarjetas/page.tsx`**:
  - Gestión de tarjetas débito (asignar/ajustar capital, ver saldo) y crédito (límite, corte, pago, color).
  - Transferencias lógicas entre tarjetas.
  - Estado de cuenta por tarjeta (cargos del ciclo, total a cortar, planes vigentes, utilización).
- **`app/gastos/page.tsx`**: selector de tarjeta en el formulario, requerido cuando método = DEBITO/CREDITO; mostrar saldo/límite disponible y advertencia de sobregiro.
- **`app/ingresos/page.tsx`**: selector opcional de tarjeta de débito para abonar.
- **`app/page.tsx` (dashboard)**: nuevos widgets — "Próximo pago por tarjeta de crédito", "Saldo de tarjetas de débito", alertas de corte/pago, barras de utilización. Reutilizar `components/ui/KpiCard.tsx`.
- **`lib/types.ts`** / **`lib/api.ts`** / **`store/`**: tipos `Account`, `AccountMovement`, `CreditCardStatus`, `CashflowPoint`; nuevo `store/accounts-store.ts`; métodos API para `/accounts`, `/analytics/cards/...`.

## Phase 7 — Seed / docs

- Script/seed opcional para cuentas de ejemplo con capital inicial.
- Actualizar `docs/plans/TraceMoney-MVP-Architecture.md` con el nuevo contexto `accounts`.

---

## Archivos críticos

| Área | Archivos |
|---|---|
| Reuso clave | `src/contexts/debts/domain/installment_plan/installment_calculator.py` → delegar en nuevo `shared/domain/billing_cycle.py` |
| Nuevo contexto | `src/contexts/accounts/**` (anatomía completa) |
| Expenses | `domain/expense/expense.py`, `infrastructure/persistence/models/expense_model.py`, `entrypoints/expenses_router.py` |
| Income | equivalentes de expenses |
| Dashboard | `analytics/application/handlers/get_dashboard_summary_handler.py`, `analytics/public/read_models.py`, `entrypoints/analytics_router.py` |
| DI / migraciones | `shared/infrastructure/dependencies.py`, `alembic/env.py`, `alembic/versions/` |
| Frontend | `app/tarjetas/page.tsx` (nuevo), `app/gastos/page.tsx`, `app/ingresos/page.tsx`, `app/page.tsx`, `Sidebar.tsx`, `lib/types.ts`, `lib/api.ts`, `store/accounts-store.ts` |

## Decisiones de diseño

- Saldo de débito **derivado** (no mutable) para evitar desincronización.
- Validaciones de débito/crédito **no bloqueantes** (advertencia en UI).
- Crédito sin pagos de TDC: el saldo acumulado solo crece en esta fase.
- Transferencias **lógicas** (par de movimientos en el ledger; sin efecto bancario real).

---

## Verification

1. `alembic upgrade head` — nuevas tablas; verificar que `installment_plan`/`personal_loan` resuelven tarjeta tras migración.
2. `ruff check . && mypy src` limpios.
3. `pytest tests/ -m "not integration"` — tests para `billing_cycle.current_cycle_window`, saldo derivado y fecha de pago de cargo de crédito.
4. **Swagger `/docs`**: crear TDD + asignar capital → saldo = capital; gasto débito → saldo baja; gasto crédito → `cards/status` refleja cargo y fecha de pago correcta.
5. **Frontend** (`npm run dev` + `npm run lint`): alta de tarjetas en `/tarjetas`, selector en gastos/ingresos con validación, widgets en dashboard, estado de cuenta.
6. **E2E manual**: capital $10,000 débito → gasto $3,000 (saldo $7,000); compra $5,000 crédito → aparece en "antes de corte" y baja límite; dashboard muestra próximo pago con fecha calculada.
