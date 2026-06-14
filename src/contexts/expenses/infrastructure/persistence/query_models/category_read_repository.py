import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.expenses.infrastructure.persistence.models.category_model import CategoryModel
from src.contexts.expenses.public.read_models import CategoryResponse


class CategoryReadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all(self) -> list[CategoryResponse]:
        result = await self._session.execute(select(CategoryModel).order_by(CategoryModel.name))
        return [self._to_response(m) for m in result.scalars().all()]

    @staticmethod
    def _to_response(model: CategoryModel) -> CategoryResponse:
        return CategoryResponse(
            id=uuid.UUID(model.id),
            name=model.name,
            parent_id=uuid.UUID(model.parent_id) if model.parent_id else None,
            color=model.color,
        )
