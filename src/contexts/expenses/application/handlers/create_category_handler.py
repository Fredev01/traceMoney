from src.contexts.expenses.application.commands.create_category_command import CreateCategoryCommand
from src.contexts.expenses.domain.category.category import Category
from src.contexts.expenses.domain.category.value_objects import CategoryId
from src.contexts.expenses.domain.category.repository import CategoryRepository


class CreateCategoryHandler:
    def __init__(self, repository: CategoryRepository) -> None:
        self._repository = repository

    async def handle(self, command: CreateCategoryCommand) -> str:
        parent_id = CategoryId.from_string(command.parent_id) if command.parent_id else None
        category = Category.create(
            id=CategoryId.generate(),
            name=command.name,
            color=command.color,
            parent_id=parent_id,
        )
        await self._repository.save(category)
        return str(category.id)
