import uuid
from abc import ABC, abstractmethod

from src.contexts.debts.domain.personal_loan.personal_loan import PersonalLoan


class PersonalLoanRepository(ABC):
    @abstractmethod
    async def save(self, loan: PersonalLoan) -> None: ...

    @abstractmethod
    async def find_by_id(self, loan_id: uuid.UUID) -> PersonalLoan | None: ...

    @abstractmethod
    async def delete(self, loan_id: uuid.UUID) -> None: ...
