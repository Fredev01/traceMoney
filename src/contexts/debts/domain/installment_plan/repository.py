from abc import ABC, abstractmethod

from src.contexts.debts.domain.installment_plan.installment_plan import InstallmentPlan
from src.contexts.debts.domain.installment_plan.value_objects import DebtId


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

    @abstractmethod
    async def delete(self, plan_id: DebtId) -> None: ...
