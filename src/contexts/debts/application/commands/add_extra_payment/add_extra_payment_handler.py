from src.contexts.debts.application.commands.add_extra_payment.add_extra_payment_command import (
    AddExtraPaymentCommand,
)
from src.contexts.debts.domain.debt_id import DebtId
from src.contexts.debts.domain.exceptions.debt_not_found_exception import DebtNotFoundException
from src.contexts.debts.domain.installment_plan_repository import InstallmentPlanRepository
from src.contexts.shared.infrastructure.event_bus import InMemoryEventBus
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class AddExtraPaymentHandler:
    def __init__(
        self,
        repository: InstallmentPlanRepository,
        uow: SqlAlchemyUnitOfWork,
        event_bus: InMemoryEventBus,
    ) -> None:
        self._repository = repository
        self._uow = uow
        self._event_bus = event_bus

    async def handle(self, command: AddExtraPaymentCommand) -> None:
        plan_id = DebtId.from_string(command.plan_id)
        plan = await self._repository.find_by_id(plan_id)
        if plan is None:
            raise DebtNotFoundException(command.plan_id)

        plan.apply_extra_payment(command.extra_amount)
        async with self._uow:
            await self._repository.save(plan)
        await self._event_bus.publish_all(plan.pull_domain_events())
