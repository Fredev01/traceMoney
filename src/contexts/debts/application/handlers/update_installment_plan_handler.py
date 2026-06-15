import uuid

from src.contexts.debts.application.commands.update_installment_plan_command import (
    UpdateInstallmentPlanCommand,
)
from src.contexts.debts.domain.credit_card.repository import CreditCardRepository
from src.contexts.debts.domain.installment_plan.errors import DebtNotFoundException
from src.contexts.debts.domain.installment_plan.repository import InstallmentPlanRepository
from src.contexts.debts.domain.installment_plan.value_objects import DebtId, InterestRate
from src.shared.domain.domain_exception import DomainException


class UpdateInstallmentPlanHandler:
    def __init__(
        self,
        repository: InstallmentPlanRepository,
        card_repository: CreditCardRepository,
    ) -> None:
        self._repository = repository
        self._card_repository = card_repository

    async def handle(self, command: UpdateInstallmentPlanCommand) -> None:
        plan_id = DebtId.from_string(command.plan_id)
        plan = await self._repository.find_by_id(plan_id)
        if plan is None:
            raise DebtNotFoundException(command.plan_id)

        if plan.has_paid_payments:
            plan.update_concept(command.concept)
        else:
            if (
                command.total_amount is None
                or command.num_installments is None
                or command.annual_interest_rate is None
                or command.purchase_date is None
            ):
                plan.update_concept(command.concept)
            else:
                card = await self._card_repository.find_by_id(uuid.UUID(plan.credit_card_id))
                if card is None:
                    raise DomainException(
                        f"Tarjeta '{plan.credit_card_id}' no encontrada.",
                        "CARD_NOT_FOUND",
                    )
                plan.update_all(
                    concept=command.concept,
                    total_amount=command.total_amount,
                    num_installments=command.num_installments,
                    interest_rate=InterestRate.of(command.annual_interest_rate),
                    purchase_date=command.purchase_date,
                    cut_day=card.cut_day,
                    payment_due_day=card.payment_due_day,
                )

        await self._repository.save(plan)
