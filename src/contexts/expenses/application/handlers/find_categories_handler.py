from typing import Protocol

from src.contexts.expenses.application.queries.find_categories_query import FindCategoriesQuery
from src.contexts.expenses.public.read_models import CategoryResponse


class CategoryReadRepository(Protocol):
    async def find_all(self) -> list[CategoryResponse]: ...


class FindCategoriesHandler:
    def __init__(self, repository: CategoryReadRepository) -> None:
        self._repository = repository

    async def handle(self, query: FindCategoriesQuery) -> list[CategoryResponse]:
        return await self._repository.find_all()
