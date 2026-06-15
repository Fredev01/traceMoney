import uuid

from src.contexts.debts.application.commands.cancel_personal_loan_command import (
    CancelPersonalLoanCommand,
)
from src.contexts.debts.domain.personal_loan.errors import PersonalLoanNotFoundException
from src.contexts.debts.domain.personal_loan.repository import PersonalLoanRepository


class CancelPersonalLoanHandler:
    def __init__(self, repository: PersonalLoanRepository) -> None:
        self._repository = repository

    async def handle(self, command: CancelPersonalLoanCommand) -> None:
        loan_id = uuid.UUID(command.loan_id)
        loan = await self._repository.find_by_id(loan_id)
        if loan is None:
            raise PersonalLoanNotFoundException(command.loan_id)
        if loan.has_paid_payments:
            loan.cancel()
            await self._repository.save(loan)
        else:
            await self._repository.delete(loan_id)
