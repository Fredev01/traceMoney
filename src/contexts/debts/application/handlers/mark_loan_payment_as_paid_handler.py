import uuid

from src.contexts.debts.application.commands.mark_loan_payment_as_paid_command import (
    MarkLoanPaymentAsPaidCommand,
)
from src.contexts.debts.domain.personal_loan.errors import PersonalLoanNotFoundException
from src.contexts.debts.domain.personal_loan.repository import PersonalLoanRepository


class MarkLoanPaymentAsPaidHandler:
    def __init__(self, repository: PersonalLoanRepository) -> None:
        self._repository = repository

    async def handle(self, command: MarkLoanPaymentAsPaidCommand) -> None:
        loan_id = uuid.UUID(command.loan_id)
        loan = await self._repository.find_by_id(loan_id)
        if loan is None:
            raise PersonalLoanNotFoundException(command.loan_id)
        loan.mark_payment_as_paid(command.payment_id, command.paid_amount)
        await self._repository.save(loan)
