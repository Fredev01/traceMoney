from src.contexts.debts.application.commands.create_credit_card.create_credit_card_command import (
    CreateCreditCardCommand,
)
from src.contexts.debts.domain.credit_card import CreditCard
from src.contexts.debts.domain.credit_card_repository import CreditCardRepository
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class CreateCreditCardHandler:
    def __init__(self, repository: CreditCardRepository, uow: SqlAlchemyUnitOfWork) -> None:
        self._repository = repository
        self._uow = uow

    async def handle(self, command: CreateCreditCardCommand) -> str:
        card = CreditCard.create(
            bank_name=command.bank_name,
            credit_limit=command.credit_limit,
            cut_day=command.cut_day,
            payment_due_day=command.payment_due_day,
            color=command.color,
        )
        async with self._uow:
            await self._repository.save(card)
        return str(card.id)
