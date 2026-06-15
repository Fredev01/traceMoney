from src.contexts.income.application.commands.create_income.create_income_command import (
    CreateIncomeCommand,
)
from src.contexts.income.domain.income import Income
from src.contexts.income.domain.income_amount import IncomeAmount
from src.contexts.income.domain.income_id import IncomeId
from src.contexts.income.domain.income_repository import IncomeRepository
from src.contexts.income.domain.income_source import IncomeSource
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class CreateIncomeHandler:
    def __init__(self, repository: IncomeRepository, uow: SqlAlchemyUnitOfWork) -> None:
        self._repository = repository
        self._uow = uow

    async def handle(self, command: CreateIncomeCommand) -> str:
        income = Income.create(
            id=IncomeId.generate(),
            amount=IncomeAmount.of(command.amount),
            source=IncomeSource.from_string(command.source),
            income_date=command.income_date,
            note=command.note,
        )
        async with self._uow:
            await self._repository.save(income)
        return str(income.id)
