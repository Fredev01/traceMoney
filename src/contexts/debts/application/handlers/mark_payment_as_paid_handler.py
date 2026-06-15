from src.contexts.debts.application.commands.mark_payment_as_paid_command import (
    MarkPaymentAsPaidCommand,
)
from src.contexts.debts.domain.installment_plan.errors import DebtNotFoundException
from src.contexts.debts.domain.installment_plan.repository import InstallmentPlanRepository
from src.contexts.debts.domain.installment_plan.value_objects import DebtId


class MarkPaymentAsPaidHandler:
    def __init__(self, repository: InstallmentPlanRepository) -> None:
        self._repository = repository

    async def handle(self, command: MarkPaymentAsPaidCommand) -> None:
        plan_id = DebtId.from_string(command.plan_id)
        plan = await self._repository.find_by_id(plan_id)
        if plan is None:
            raise DebtNotFoundException(command.plan_id)
        plan.mark_payment_as_paid(command.payment_id, command.paid_amount)
        await self._repository.save(plan)
