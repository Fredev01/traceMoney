import uuid

from src.contexts.debts.application.commands.create_installment_plan_command import (
    CreateInstallmentPlanCommand,
)
from src.contexts.debts.domain.credit_card.repository import CreditCardRepository
from src.contexts.debts.domain.installment_plan.installment_plan import InstallmentPlan
from src.contexts.debts.domain.installment_plan.repository import InstallmentPlanRepository
from src.contexts.debts.domain.installment_plan.value_objects import InterestRate
from src.shared.domain.domain_exception import DomainException
from src.shared.messaging.outbox_writer import OutboxWriter


class CreateInstallmentPlanHandler:
    def __init__(
        self,
        repository: InstallmentPlanRepository,
        outbox: OutboxWriter,
        card_repository: CreditCardRepository,
    ) -> None:
        self._repository = repository
        self._outbox = outbox
        self._card_repository = card_repository

    async def handle(self, command: CreateInstallmentPlanCommand) -> str:
        card = await self._card_repository.find_by_id(uuid.UUID(command.credit_card_id))
        if card is None:
            raise DomainException(
                f"Tarjeta '{command.credit_card_id}' no encontrada.",
                "CARD_NOT_FOUND",
            )
        plan = InstallmentPlan.create(
            credit_card_id=command.credit_card_id,
            concept=command.concept,
            total_amount=command.total_amount,
            num_installments=command.num_installments,
            interest_rate=InterestRate.of(command.annual_interest_rate),
            purchase_date=command.purchase_date,
            cut_day=card.cut_day,
            payment_due_day=card.payment_due_day,
        )
        await self._repository.save(plan)
        self._outbox.add_all(plan.pull_domain_events())
        return str(plan.id)
