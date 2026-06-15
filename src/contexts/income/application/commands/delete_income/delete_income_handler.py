from src.contexts.income.application.commands.delete_income.delete_income_command import (
    DeleteIncomeCommand,
)
from src.contexts.income.domain.income_id import IncomeId
from src.contexts.income.domain.income_repository import IncomeRepository
from src.contexts.shared.domain.domain_exception import DomainException
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class DeleteIncomeHandler:
    def __init__(self, repository: IncomeRepository, uow: SqlAlchemyUnitOfWork) -> None:
        self._repository = repository
        self._uow = uow

    async def handle(self, command: DeleteIncomeCommand) -> None:
        income_id = IncomeId.from_string(command.income_id)
        income = await self._repository.find_by_id(income_id)
        if income is None:
            raise DomainException(f"Ingreso '{command.income_id}' no encontrado.", "INCOME_NOT_FOUND")
        async with self._uow:
            await self._repository.delete(income_id)
