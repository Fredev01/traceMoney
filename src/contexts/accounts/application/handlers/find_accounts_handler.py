from src.contexts.accounts.application.queries.find_accounts_query import FindAccountsQuery
from src.contexts.accounts.infrastructure.persistence.query_models.account_read_repository import (
    AccountReadRepository,
)
from src.contexts.accounts.public.read_models import AccountResponse


class FindAccountsHandler:
    def __init__(self, read_repo: AccountReadRepository) -> None:
        self._read_repo = read_repo

    async def handle(self, query: FindAccountsQuery) -> list[AccountResponse]:
        return await self._read_repo.find_all()
