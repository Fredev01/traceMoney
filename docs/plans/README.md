# Planes de Desarrollo — TraceMoney

## Documentos

### [TraceMoney-MVP-Architecture.md](./TraceMoney-MVP-Architecture.md)
Plan completo del MVP de TraceMoney. Incluye:
- Especificación funcional completa (5 módulos principales)
- Stack tecnológico definitivo (Frontend: Next.js + Zustand + Recharts; Backend: FastAPI + SQLAlchemy + PostgreSQL)
- Arquitectura DDD con Clean Architecture
- Patrones: CQRS, Repository, Criteria, Specification, Unit of Work
- Estructura de carpetas por Bounded Context
- Priorización MVP vs Fase 2
- Tests: unitarios (pytest) + integración (testcontainers-python)

### [prestamos-personales-mercado-pago.md](./prestamos-personales-mercado-pago.md)
Implementación del agregado `PersonalLoan` (2026-06-10). Tablas `personal_loans` y `loan_payments`, cálculo CAT con fórmula PMT, tabla de amortización en frontend.

### [reglas-prestamo-mercado-pago.md](./reglas-prestamo-mercado-pago.md)
Especificación de reglas de negocio y cálculo financiero para préstamos Mercado Pago. Fórmula PMT, ejemplo numérico, diferencia con MSI.

### [editar-eliminar-planes-prestamos.md](./editar-eliminar-planes-prestamos.md)
Implementación de edición y eliminación de planes y préstamos (2026-06-11). Incluye:
- Soft delete (`status = CANCELADO`) vs hard delete según historial de pagos
- Migración `status` en `installment_plans` y `personal_loans`
- 4 comandos + 1 query nuevos en el contexto `debts`
- Menú de 3 puntos (`ActionMenu`) en las 4 pestañas de Deudas
- Modales de edición con campos condicionales (bloqueados si hay pagos)
- Fix: `IntegrityError null plan_id` al marcar cuotas (→ `session.merge`)
- Fix: `ForeignKeyViolationError` al eliminar (→ `session.delete` ORM vs bulk SQL)
