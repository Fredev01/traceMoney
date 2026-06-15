from src.contexts.debts.application.commands.mark_payments_as_paid_command import (
    MarkPaymentsAsPaidCommand,
)
from src.contexts.debts.domain.installment_plan.errors import DebtNotFoundException
from src.contexts.debts.domain.installment_plan.repository import InstallmentPlanRepository
from src.contexts.debts.domain.installment_plan.value_objects import DebtId


class MarkPaymentsAsPaidHandler:
    def __init__(self, repository: InstallmentPlanRepository) -> None:
        self._repository = repository

    async def handle(self, command: MarkPaymentsAsPaidCommand) -> None:
        plan_id = DebtId.from_string(command.plan_id)
        plan = await self._repository.find_by_id(plan_id)
        if plan is None:
            raise DebtNotFoundException(command.plan_id)
        for payment_id in command.payment_ids:
            plan.mark_payment_as_paid(payment_id, command.paid_amount)
        await self._repository.save(plan)
