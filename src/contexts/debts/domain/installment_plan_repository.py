from abc import ABC, abstractmethod

from src.contexts.debts.domain.debt_id import DebtId
from src.contexts.debts.domain.installment_plan import InstallmentPlan


class InstallmentPlanRepository(ABC):
    @abstractmethod
    async def save(self, plan: InstallmentPlan) -> None: ...

    @abstractmethod
    async def find_by_id(self, plan_id: DebtId) -> InstallmentPlan | None: ...

    @abstractmethod
    async def find_by_month(self, year: int, month: int) -> list[InstallmentPlan]: ...

    @abstractmethod
    async def find_by_card(self, credit_card_id: str) -> list[InstallmentPlan]: ...

    @abstractmethod
    async def find_all_active(self) -> list[InstallmentPlan]: ...
