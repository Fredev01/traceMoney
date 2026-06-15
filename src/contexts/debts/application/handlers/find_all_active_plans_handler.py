from typing import Protocol

from src.contexts.debts.application.queries.find_all_active_plans_query import (
    FindAllActivePlansQuery,
)
from src.contexts.debts.public.read_models import ActivePlanResponse


class ActivePlansReadRepositoryProtocol(Protocol):
    async def find_all_active(self) -> list[ActivePlanResponse]: ...


class FindAllActivePlansHandler:
    def __init__(self, repository: ActivePlansReadRepositoryProtocol) -> None:
        self._repository = repository

    async def handle(self, query: FindAllActivePlansQuery) -> list[ActivePlanResponse]:
        return await self._repository.find_all_active()
