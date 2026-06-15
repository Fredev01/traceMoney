from src.contexts.income.application.commands.delete_income_command import DeleteIncomeCommand
from src.contexts.income.domain.income.errors import IncomeNotFoundException
from src.contexts.income.domain.income.repository import IncomeRepository
from src.contexts.income.domain.income.value_objects import IncomeId


class DeleteIncomeHandler:
    def __init__(self, repository: IncomeRepository) -> None:
        self._repository = repository

    async def handle(self, command: DeleteIncomeCommand) -> None:
        income_id = IncomeId.from_string(command.income_id)
        income = await self._repository.find_by_id(income_id)
        if income is None:
            raise IncomeNotFoundException(command.income_id)
        await self._repository.delete(income_id)
