from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.income.application.commands.create_income_command import CreateIncomeCommand
from src.contexts.income.application.commands.delete_income_command import DeleteIncomeCommand
from src.contexts.income.application.commands.update_income_command import UpdateIncomeCommand
from src.contexts.income.application.handlers.create_income_handler import CreateIncomeHandler
from src.contexts.income.application.handlers.delete_income_handler import DeleteIncomeHandler
from src.contexts.income.application.handlers.find_income_by_month_handler import (
    FindIncomeByMonthHandler,
)
from src.contexts.income.application.handlers.update_income_handler import UpdateIncomeHandler
from src.contexts.income.application.queries.find_income_by_month_query import (
    FindIncomeByMonthQuery,
)
from src.contexts.income.infrastructure.persistence.query_models.income_read_repository import (
    IncomeReadRepository,
)
from src.contexts.income.infrastructure.persistence.repositories.sqlalchemy_income_repository import (
    SqlAlchemyIncomeRepository,
)
from src.shared.application.command_bus import CommandBus
from src.shared.application.query_bus import QueryBus
from src.shared.messaging.outbox_writer import OutboxWriter


def register_commands(bus: CommandBus, session: AsyncSession, outbox: OutboxWriter) -> None:  # noqa: ARG001
    income_repo = SqlAlchemyIncomeRepository(session)
    bus.register(CreateIncomeCommand, CreateIncomeHandler(income_repo))
    bus.register(UpdateIncomeCommand, UpdateIncomeHandler(income_repo))
    bus.register(DeleteIncomeCommand, DeleteIncomeHandler(income_repo))


def register_queries(bus: QueryBus, session: AsyncSession) -> None:
    income_read = IncomeReadRepository(session)
    bus.register(FindIncomeByMonthQuery, FindIncomeByMonthHandler(income_read))
