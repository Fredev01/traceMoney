from abc import ABC, abstractmethod

from src.contexts.accounts.domain.account.account import Account
from src.contexts.accounts.domain.account.value_objects import AccountId


class AccountRepository(ABC):
    @abstractmethod
    async def save(self, account: Account) -> None: ...

    @abstractmethod
    async def find_by_id(self, account_id: AccountId) -> Account | None: ...

    @abstractmethod
    async def find_all(self) -> list[Account]: ...

    @abstractmethod
    async def delete(self, account_id: AccountId) -> None: ...
