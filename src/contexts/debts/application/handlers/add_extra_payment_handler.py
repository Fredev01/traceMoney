from src.contexts.debts.application.commands.add_extra_payment_command import AddExtraPaymentCommand
from src.contexts.debts.domain.installment_plan.errors import DebtNotFoundException
from src.contexts.debts.domain.installment_plan.repository import InstallmentPlanRepository
from src.contexts.debts.domain.installment_plan.value_objects import DebtId
from src.shared.messaging.outbox_writer import OutboxWriter


class AddExtraPaymentHandler:
    def __init__(self, repository: InstallmentPlanRepository, outbox: OutboxWriter) -> None:
        self._repository = repository
        self._outbox = outbox

    async def handle(self, command: AddExtraPaymentCommand) -> None:
        plan_id = DebtId.from_string(command.plan_id)
        plan = await self._repository.find_by_id(plan_id)
        if plan is None:
            raise DebtNotFoundException(command.plan_id)
        plan.apply_extra_payment(command.extra_amount)
        await self._repository.save(plan)
        self._outbox.add_all(plan.pull_domain_events())
