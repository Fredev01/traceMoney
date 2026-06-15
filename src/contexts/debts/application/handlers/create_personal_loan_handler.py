from src.contexts.debts.application.commands.create_personal_loan_command import (
    CreatePersonalLoanCommand,
)
from src.contexts.debts.domain.personal_loan.personal_loan import PersonalLoan
from src.contexts.debts.domain.personal_loan.repository import PersonalLoanRepository


class CreatePersonalLoanHandler:
    def __init__(self, repository: PersonalLoanRepository) -> None:
        self._repository = repository

    async def handle(self, command: CreatePersonalLoanCommand) -> str:
        loan = PersonalLoan.create(
            card_id=command.card_id,
            concept=command.concept,
            capital=command.capital,
            cat_anual=command.cat_anual,
            plazo_meses=command.plazo_meses,
            loan_date=command.loan_date,
        )
        await self._repository.save(loan)
        return str(loan.id)
