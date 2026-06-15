import uuid

from src.contexts.accounts.application.queries.get_account_status_query import GetAccountStatusQuery
from src.contexts.accounts.infrastructure.persistence.query_models.account_read_repository import (
    AccountReadRepository,
)
from src.contexts.accounts.public.read_models import AccountStatusResponse


class GetAccountStatusHandler:
    def __init__(self, read_repo: AccountReadRepository) -> None:
        self._read_repo = read_repo

    async def handle(self, query: GetAccountStatusQuery) -> AccountStatusResponse | None:
        return await self._read_repo.get_account_status(uuid.UUID(query.account_id))
