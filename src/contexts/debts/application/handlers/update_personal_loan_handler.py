import uuid

from src.contexts.debts.application.commands.update_personal_loan_command import (
    UpdatePersonalLoanCommand,
)
from src.contexts.debts.domain.personal_loan.errors import PersonalLoanNotFoundException
from src.contexts.debts.domain.personal_loan.repository import PersonalLoanRepository


class UpdatePersonalLoanHandler:
    def __init__(self, repository: PersonalLoanRepository) -> None:
        self._repository = repository

    async def handle(self, command: UpdatePersonalLoanCommand) -> None:
        loan_id = uuid.UUID(command.loan_id)
        loan = await self._repository.find_by_id(loan_id)
        if loan is None:
            raise PersonalLoanNotFoundException(command.loan_id)

        if loan.has_paid_payments:
            loan.update_concept(command.concept)
        else:
            if (
                command.capital is None
                or command.cat_anual is None
                or command.plazo_meses is None
                or command.loan_date is None
            ):
                loan.update_concept(command.concept)
            else:
                loan.update_all(
                    concept=command.concept,
                    capital=command.capital,
                    cat_anual=command.cat_anual,
                    plazo_meses=command.plazo_meses,
                    loan_date=command.loan_date,
                )

        await self._repository.save(loan)
