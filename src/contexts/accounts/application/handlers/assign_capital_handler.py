from src.contexts.accounts.application.commands.assign_capital_command import AssignCapitalCommand
from src.contexts.accounts.domain.account.errors import AccountNotFoundException
from src.contexts.accounts.domain.account.repository import AccountRepository
from src.contexts.accounts.domain.account.value_objects import AccountId, AccountType
from src.shared.domain.domain_exception import DomainException


class AssignCapitalHandler:
    def __init__(self, repository: AccountRepository) -> None:
        self._repository = repository

    async def handle(self, command: AssignCapitalCommand) -> None:
        account_id = AccountId.from_string(command.account_id)
        account = await self._repository.find_by_id(account_id)
        if account is None:
            raise AccountNotFoundException(command.account_id)
        if account.account_type != AccountType.DEBITO:
            raise DomainException(
                "Solo se puede asignar capital a tarjetas de débito.",
                "DEBIT_ONLY",
            )

        movement_type = "CAPITAL_INICIAL" if not account.movements else "AJUSTE_CAPITAL"
        account.add_movement(
            movement_type=movement_type,
            amount=command.amount,
            movement_date=command.movement_date,
            note=command.note,
        )
        await self._repository.save(account)
