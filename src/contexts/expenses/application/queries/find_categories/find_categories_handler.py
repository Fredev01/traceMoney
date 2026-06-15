from src.contexts.expenses.application.queries.find_categories.find_categories_query import (
    FindCategoriesQuery,
)
from src.contexts.expenses.domain.category_repository import CategoryRepository
from src.contexts.expenses.public.read_queries.category_response import CategoryResponse


class FindCategoriesHandler:
    def __init__(self, repository: CategoryRepository) -> None:
        self._repository = repository

    async def handle(self, query: FindCategoriesQuery) -> list[CategoryResponse]:
        categories = await self._repository.find_all()
        return [
            CategoryResponse(
                id=c.id.value,
                name=c.name,
                parent_id=c.parent_id.value if c.parent_id else None,
                color=c.color,
            )
            for c in categories
        ]
