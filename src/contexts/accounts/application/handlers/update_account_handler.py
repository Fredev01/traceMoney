from src.contexts.accounts.application.commands.update_account_command import UpdateAccountCommand
from src.contexts.accounts.domain.account.errors import AccountNotFoundException
from src.contexts.accounts.domain.account.repository import AccountRepository
from src.contexts.accounts.domain.account.value_objects import AccountId


class UpdateAccountHandler:
    def __init__(self, repository: AccountRepository) -> None:
        self._repository = repository

    async def handle(self, command: UpdateAccountCommand) -> None:
        account_id = AccountId.from_string(command.account_id)
        account = await self._repository.find_by_id(account_id)
        if account is None:
            raise AccountNotFoundException(command.account_id)

        account.update(
            bank_name=command.bank_name,
            color=command.color,
            credit_limit=command.credit_limit,
            cut_day=command.cut_day,
            payment_due_day=command.payment_due_day,
        )
        await self._repository.save(account)
