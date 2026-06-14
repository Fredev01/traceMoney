from abc import ABC, abstractmethod
from datetime import date

from src.contexts.income.domain.income import Income
from src.contexts.income.domain.income_id import IncomeId


class IncomeRepository(ABC):
    @abstractmethod
    async def save(self, income: Income) -> None: ...

    @abstractmethod
    async def find_by_id(self, income_id: IncomeId) -> Income | None: ...

    @abstractmethod
    async def find_by_month(self, year: int, month: int) -> list[Income]: ...

    @abstractmethod
    async def delete(self, income_id: IncomeId) -> None: ...
