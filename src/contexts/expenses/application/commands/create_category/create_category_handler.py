from src.contexts.expenses.application.commands.create_category.create_category_command import (
    CreateCategoryCommand,
)
from src.contexts.expenses.domain.category import Category
from src.contexts.expenses.domain.category_id import CategoryId
from src.contexts.expenses.domain.category_repository import CategoryRepository
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class CreateCategoryHandler:
    def __init__(self, repository: CategoryRepository, uow: SqlAlchemyUnitOfWork) -> None:
        self._repository = repository
        self._uow = uow

    async def handle(self, command: CreateCategoryCommand) -> str:
        parent_id = CategoryId.from_string(command.parent_id) if command.parent_id else None
        category = Category.create(
            id=CategoryId.generate(),
            name=command.name,
            color=command.color,
            parent_id=parent_id,
        )
        async with self._uow:
            await self._repository.save(category)
        return str(category.id)
