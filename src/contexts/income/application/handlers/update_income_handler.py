import uuid

from src.contexts.income.application.commands.update_income_command import UpdateIncomeCommand
from src.contexts.income.domain.income.errors import IncomeNotFoundException
from src.contexts.income.domain.income.repository import IncomeRepository
from src.contexts.income.domain.income.value_objects import IncomeAmount, IncomeId, IncomeSource


class UpdateIncomeHandler:
    def __init__(self, repository: IncomeRepository) -> None:
        self._repository = repository

    async def handle(self, command: UpdateIncomeCommand) -> None:
        income_id = IncomeId.from_string(command.income_id)
        income = await self._repository.find_by_id(income_id)
        if income is None:
            raise IncomeNotFoundException(command.income_id)
        account_id = uuid.UUID(command.account_id) if command.account_id else None
        income.update(
            amount=IncomeAmount.of(command.amount),
            source=IncomeSource.from_string(command.source),
            income_date=command.income_date,
            note=command.note,
            account_id=account_id,
        )
        await self._repository.save(income)
