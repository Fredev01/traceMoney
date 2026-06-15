from src.contexts.accounts.application.commands.delete_account_command import DeleteAccountCommand
from src.contexts.accounts.domain.account.errors import AccountNotFoundException
from src.contexts.accounts.domain.account.repository import AccountRepository
from src.contexts.accounts.domain.account.value_objects import AccountId


class DeleteAccountHandler:
    def __init__(self, repository: AccountRepository) -> None:
        self._repository = repository

    async def handle(self, command: DeleteAccountCommand) -> None:
        account_id = AccountId.from_string(command.account_id)
        account = await self._repository.find_by_id(account_id)
        if account is None:
            raise AccountNotFoundException(command.account_id)
        await self._repository.delete(account_id)
