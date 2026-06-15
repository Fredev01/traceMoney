from src.contexts.accounts.application.commands.transfer_between_accounts_command import (
    TransferBetweenAccountsCommand,
)
from src.contexts.accounts.domain.account.errors import AccountNotFoundException
from src.contexts.accounts.domain.account.repository import AccountRepository
from src.contexts.accounts.domain.account.value_objects import AccountId, AccountType
from src.shared.domain.domain_exception import DomainException


class TransferBetweenAccountsHandler:
    def __init__(self, repository: AccountRepository) -> None:
        self._repository = repository

    async def handle(self, command: TransferBetweenAccountsCommand) -> None:
        source_id = AccountId.from_string(command.source_account_id)
        target_id = AccountId.from_string(command.target_account_id)

        source = await self._repository.find_by_id(source_id)
        if source is None:
            raise AccountNotFoundException(command.source_account_id)
        target = await self._repository.find_by_id(target_id)
        if target is None:
            raise AccountNotFoundException(command.target_account_id)

        if source.account_type != AccountType.DEBITO:
            raise DomainException("Transferencias solo aplican a débito.", "DEBIT_ONLY")
        if target.account_type != AccountType.DEBITO:
            raise DomainException("Transferencias solo aplican a débito.", "DEBIT_ONLY")

        note = command.note or f"Transferencia a {target.bank_name}"
        source.add_movement(
            movement_type="TRANSFER_OUT",
            amount=-command.amount,
            movement_date=command.transfer_date,
            note=note,
            related_account_id=target_id.value,
        )
        target.add_movement(
            movement_type="TRANSFER_IN",
            amount=command.amount,
            movement_date=command.transfer_date,
            note=f"Transferencia de {source.bank_name}",
            related_account_id=source_id.value,
        )
        await self._repository.save(source)
        await self._repository.save(target)
