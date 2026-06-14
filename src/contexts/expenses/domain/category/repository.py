from abc import ABC, abstractmethod

from src.contexts.expenses.domain.category.category import Category
from src.contexts.expenses.domain.category.value_objects import CategoryId


class CategoryRepository(ABC):
    @abstractmethod
    async def save(self, category: Category) -> None: ...

    @abstractmethod
    async def find_by_id(self, category_id: CategoryId) -> Category | None: ...

    @abstractmethod
    async def find_all(self) -> list[Category]: ...

    @abstractmethod
    async def delete(self, category_id: CategoryId) -> None: ...
