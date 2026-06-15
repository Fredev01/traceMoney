from src.contexts.debts.application.commands.create_installment_plan.create_installment_plan_command import (
    CreateInstallmentPlanCommand,
)
from src.contexts.debts.domain.installment_plan import InstallmentPlan
from src.contexts.debts.domain.installment_plan_repository import InstallmentPlanRepository
from src.contexts.debts.domain.interest_rate import InterestRate
from src.contexts.shared.infrastructure.event_bus import InMemoryEventBus
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class CreateInstallmentPlanHandler:
    def __init__(
        self,
        repository: InstallmentPlanRepository,
        uow: SqlAlchemyUnitOfWork,
        event_bus: InMemoryEventBus,
    ) -> None:
        self._repository = repository
        self._uow = uow
        self._event_bus = event_bus

    async def handle(self, command: CreateInstallmentPlanCommand) -> str:
        plan = InstallmentPlan.create(
            credit_card_id=command.credit_card_id,
            concept=command.concept,
            total_amount=command.total_amount,
            num_installments=command.num_installments,
            interest_rate=InterestRate.of(command.annual_interest_rate),
            purchase_date=command.purchase_date,
        )
        async with self._uow:
            await self._repository.save(plan)
        await self._event_bus.publish_all(plan.pull_domain_events())
        return str(plan.id)
