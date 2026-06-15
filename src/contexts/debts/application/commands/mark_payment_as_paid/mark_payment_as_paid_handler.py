from src.contexts.debts.application.commands.mark_payment_as_paid.mark_payment_as_paid_command import (
    MarkPaymentAsPaidCommand,
)
from src.contexts.debts.domain.debt_id import DebtId
from src.contexts.debts.domain.exceptions.debt_not_found_exception import DebtNotFoundException
from src.contexts.debts.domain.installment_plan_repository import InstallmentPlanRepository
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class MarkPaymentAsPaidHandler:
    def __init__(self, repository: InstallmentPlanRepository, uow: SqlAlchemyUnitOfWork) -> None:
        self._repository = repository
        self._uow = uow

    async def handle(self, command: MarkPaymentAsPaidCommand) -> None:
        plan_id = DebtId.from_string(command.plan_id)
        plan = await self._repository.find_by_id(plan_id)
        if plan is None:
            raise DebtNotFoundException(command.plan_id)

        plan.mark_payment_as_paid(command.payment_id, command.paid_amount)
        async with self._uow:
            await self._repository.save(plan)
