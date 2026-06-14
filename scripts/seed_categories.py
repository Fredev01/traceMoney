"""Seed default categories. Run: python scripts/seed_categories.py"""
import asyncio
import uuid
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.shared.infrastructure.settings import settings
from src.contexts.expenses.infrastructure.persistence.models.category_model import CategoryModel

CATEGORIES = [
    ("Alimentación", "#f59e0b", [("Despensa", "#f59e0b"), ("Restaurantes", "#f59e0b"), ("Antojos", "#f59e0b")]),
    ("Transporte", "#3b82f6", [("Gasolina", "#3b82f6"), ("Uber/Taxi", "#3b82f6"), ("Mantenimiento auto", "#3b82f6")]),
    ("Hogar", "#8b5cf6", [("Renta", "#8b5cf6"), ("Servicios", "#8b5cf6"), ("Limpieza", "#8b5cf6")]),
    ("Salud", "#10b981", [("Médico", "#10b981"), ("Farmacia", "#10b981"), ("Gym", "#10b981")]),
    ("Entretenimiento", "#ec4899", [("Streaming", "#ec4899"), ("Salidas", "#ec4899"), ("Viajes", "#ec4899")]),
    ("Educación", "#06b6d4", [("Cursos", "#06b6d4"), ("Libros", "#06b6d4")]),
    ("Ropa y Personal", "#f97316", []),
    ("Otros", "#6b7280", []),
]


async def seed():
    engine = create_async_engine(settings.database_url)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        result = await session.execute(select(func.count()).select_from(CategoryModel))
        if result.scalar() > 0:
            print("Categorías ya sembradas, saltando.")
            await engine.dispose()
            return
        for name, color, children in CATEGORIES:
            parent_id = str(uuid.uuid4())
            now = datetime.utcnow()
            parent = CategoryModel(id=parent_id, name=name, parent_id=None, color=color, created_at=now)
            session.add(parent)
            for child_name, child_color in children:
                child = CategoryModel(id=str(uuid.uuid4()), name=child_name, parent_id=parent_id, color=child_color, created_at=now)
                session.add(child)
        await session.commit()
    await engine.dispose()
    print("Categorías sembradas correctamente.")


if __name__ == "__main__":
    asyncio.run(seed())
