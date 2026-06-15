from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.accounts.application.commands.assign_capital_command import AssignCapitalCommand
from src.contexts.accounts.application.commands.create_account_command import CreateAccountCommand
from src.contexts.accounts.application.commands.delete_account_command import DeleteAccountCommand
from src.contexts.accounts.application.commands.transfer_between_accounts_command import (
    TransferBetweenAccountsCommand,
)
from src.contexts.accounts.application.commands.update_account_command import UpdateAccountCommand
from src.contexts.accounts.application.handlers.assign_capital_handler import AssignCapitalHandler
from src.contexts.accounts.application.handlers.create_account_handler import CreateAccountHandler
from src.contexts.accounts.application.handlers.delete_account_handler import DeleteAccountHandler
from src.contexts.accounts.application.handlers.find_accounts_handler import FindAccountsHandler
from src.contexts.accounts.application.handlers.get_account_movements_handler import (
    GetAccountMovementsHandler,
)
from src.contexts.accounts.application.handlers.get_account_status_handler import (
    GetAccountStatusHandler,
)
from src.contexts.accounts.application.handlers.transfer_between_accounts_handler import (
    TransferBetweenAccountsHandler,
)
from src.contexts.accounts.application.handlers.update_account_handler import UpdateAccountHandler
from src.contexts.accounts.application.queries.find_accounts_query import FindAccountsQuery
from src.contexts.accounts.application.queries.get_account_movements_query import (
    GetAccountMovementsQuery,
)
from src.contexts.accounts.application.queries.get_account_status_query import GetAccountStatusQuery
from src.contexts.accounts.infrastructure.persistence.query_models.account_read_repository import (
    AccountReadRepository,
)
from src.contexts.accounts.infrastructure.persistence.repositories.sqlalchemy_account_repository import (  # noqa: E501
    SqlAlchemyAccountRepository,
)
from src.shared.application.command_bus import CommandBus
from src.shared.application.query_bus import QueryBus
from src.shared.messaging.outbox_writer import OutboxWriter


def register_commands(bus: CommandBus, session: AsyncSession, outbox: OutboxWriter) -> None:  # noqa: ARG001
    account_repo = SqlAlchemyAccountRepository(session)
    bus.register(CreateAccountCommand, CreateAccountHandler(account_repo))
    bus.register(UpdateAccountCommand, UpdateAccountHandler(account_repo))
    bus.register(DeleteAccountCommand, DeleteAccountHandler(account_repo))
    bus.register(AssignCapitalCommand, AssignCapitalHandler(account_repo))
    bus.register(TransferBetweenAccountsCommand, TransferBetweenAccountsHandler(account_repo))


def register_queries(bus: QueryBus, session: AsyncSession) -> None:
    read_repo = AccountReadRepository(session)
    bus.register(FindAccountsQuery, FindAccountsHandler(read_repo))
    bus.register(GetAccountStatusQuery, GetAccountStatusHandler(read_repo))
    bus.register(GetAccountMovementsQuery, GetAccountMovementsHandler(read_repo))
