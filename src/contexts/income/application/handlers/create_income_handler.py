import uuid

from src.contexts.income.application.commands.create_income_command import CreateIncomeCommand
from src.contexts.income.domain.income.income import Income
from src.contexts.income.domain.income.repository import IncomeRepository
from src.contexts.income.domain.income.value_objects import IncomeAmount, IncomeId, IncomeSource


class CreateIncomeHandler:
    def __init__(self, repository: IncomeRepository) -> None:
        self._repository = repository

    async def handle(self, command: CreateIncomeCommand) -> str:
        account_id = uuid.UUID(command.account_id) if command.account_id else None
        income = Income.create(
            id=IncomeId.generate(),
            amount=IncomeAmount.of(command.amount),
            source=IncomeSource.from_string(command.source),
            income_date=command.income_date,
            note=command.note,
            account_id=account_id,
        )
        await self._repository.save(income)
        return str(income.id)
