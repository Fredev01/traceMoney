from src.contexts.expenses.application.commands.update_category_command import UpdateCategoryCommand
from src.contexts.expenses.domain.category.value_objects import CategoryId
from src.contexts.expenses.domain.category.repository import CategoryRepository
from src.contexts.expenses.domain.category.errors import CategoryNotFoundException


class UpdateCategoryHandler:
    def __init__(self, repository: CategoryRepository) -> None:
        self._repository = repository

    async def handle(self, command: UpdateCategoryCommand) -> None:
        category_id = CategoryId.from_string(command.category_id)
        category = await self._repository.find_by_id(category_id)
        if category is None:
            raise CategoryNotFoundException(command.category_id)
        category.update(name=command.name, color=command.color)
        await self._repository.save(category)
