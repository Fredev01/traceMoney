import uuid

from src.contexts.accounts.application.queries.get_account_movements_query import (
    GetAccountMovementsQuery,
)
from src.contexts.accounts.infrastructure.persistence.query_models.account_read_repository import (
    AccountReadRepository,
)
from src.contexts.accounts.public.read_models import AccountMovementResponse


class GetAccountMovementsHandler:
    def __init__(self, read_repo: AccountReadRepository) -> None:
        self._read_repo = read_repo

    async def handle(self, query: GetAccountMovementsQuery) -> list[AccountMovementResponse]:
        return await self._read_repo.get_movements(uuid.UUID(query.account_id))
