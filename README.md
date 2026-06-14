# TraceMoney

App web de finanzas personales — control de gastos, ingresos y deudas.

## Arranque rápido

### Backend

```bash
# 1. Crear entorno virtual e instalar dependencias
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -e ".[test]"

# 2. Copiar variables de entorno
copy .env.example .env
# Editar .env con tu URL de PostgreSQL

# 3. Crear la base de datos y correr migraciones
alembic upgrade head

# 4. Sembrar categorías por defecto
python scripts/seed_categories.py

# 5. Iniciar servidor
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev       # http://localhost:3000
```

### Docs API

`http://localhost:8000/docs` — Swagger UI automático de FastAPI

---

## Arquitectura

- **Backend**: FastAPI + SQLAlchemy async + PostgreSQL
- **Frontend**: Next.js 15 + Tailwind CSS + Zustand + Recharts
- **Patrón**: Clean Architecture + DDD + CQRS
- **Bounded Contexts**: `expenses`, `income`, `debts`, `analytics`

## Tests

```bash
# Unitarios
pytest tests/ -m "not integration"

# Integración (requiere Docker)
pytest tests/ -m integration
```
