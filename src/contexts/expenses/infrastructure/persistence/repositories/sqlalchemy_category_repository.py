import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.expenses.domain.category.category import Category
from src.contexts.expenses.domain.category.value_objects import CategoryId
from src.contexts.expenses.domain.category.repository import CategoryRepository
from src.contexts.expenses.infrastructure.persistence.models.category_model import CategoryModel


class SqlAlchemyCategoryRepository(CategoryRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, category: Category) -> None:
        model = self._to_model(category)
        existing = await self._session.get(CategoryModel, str(category.id.value))
        if existing:
            await self._session.merge(model)
        else:
            self._session.add(model)

    async def find_by_id(self, category_id: CategoryId) -> Category | None:
        model = await self._session.get(CategoryModel, str(category_id.value))
        return self._to_entity(model) if model else None

    async def find_all(self) -> list[Category]:
        result = await self._session.execute(select(CategoryModel).order_by(CategoryModel.name))
        return [self._to_entity(m) for m in result.scalars().all()]

    async def delete(self, category_id: CategoryId) -> None:
        stmt = delete(CategoryModel).where(CategoryModel.id == str(category_id.value))
        await self._session.execute(stmt)

    @staticmethod
    def _to_model(category: Category) -> CategoryModel:
        return CategoryModel(
            id=str(category.id.value),
            name=category.name,
            parent_id=str(category.parent_id.value) if category.parent_id else None,
            color=category.color,
            created_at=category.created_at,
        )

    @staticmethod
    def _to_entity(model: CategoryModel) -> Category:
        return Category(
            id=CategoryId(uuid.UUID(model.id)),
            name=model.name,
            parent_id=CategoryId(uuid.UUID(model.parent_id)) if model.parent_id else None,
            color=model.color,
            created_at=model.created_at,
        )
