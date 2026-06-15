from src.contexts.debts.application.commands.cancel_installment_plan_command import (
    CancelInstallmentPlanCommand,
)
from src.contexts.debts.domain.installment_plan.errors import DebtNotFoundException
from src.contexts.debts.domain.installment_plan.repository import InstallmentPlanRepository
from src.contexts.debts.domain.installment_plan.value_objects import DebtId


class CancelInstallmentPlanHandler:
    def __init__(self, repository: InstallmentPlanRepository) -> None:
        self._repository = repository

    async def handle(self, command: CancelInstallmentPlanCommand) -> None:
        plan_id = DebtId.from_string(command.plan_id)
        plan = await self._repository.find_by_id(plan_id)
        if plan is None:
            raise DebtNotFoundException(command.plan_id)
        if plan.has_paid_payments:
            plan.cancel()
            await self._repository.save(plan)
        else:
            await self._repository.delete(plan_id)
