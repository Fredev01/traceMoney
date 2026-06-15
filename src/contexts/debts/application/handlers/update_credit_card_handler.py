import uuid

from src.contexts.debts.application.commands.update_credit_card_command import (
    UpdateCreditCardCommand,
)
from src.contexts.debts.domain.credit_card.repository import CreditCardRepository
from src.shared.domain.domain_exception import DomainException


class UpdateCreditCardHandler:
    def __init__(self, repository: CreditCardRepository) -> None:
        self._repository = repository

    async def handle(self, command: UpdateCreditCardCommand) -> None:
        card_id = uuid.UUID(command.card_id)
        card = await self._repository.find_by_id(card_id)
        if card is None:
            raise DomainException(f"Tarjeta '{command.card_id}' no encontrada.", "CARD_NOT_FOUND")
        card.update(
            bank_name=command.bank_name,
            credit_limit=command.credit_limit,
            cut_day=command.cut_day,
            payment_due_day=command.payment_due_day,
            color=command.color,
        )
        await self._repository.save(card)
