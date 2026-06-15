from src.contexts.accounts.application.commands.create_account_command import CreateAccountCommand
from src.contexts.accounts.domain.account.account import Account
from src.contexts.accounts.domain.account.errors import InvalidAccountTypeException
from src.contexts.accounts.domain.account.repository import AccountRepository
from src.contexts.accounts.domain.account.value_objects import AccountType


class CreateAccountHandler:
    def __init__(self, repository: AccountRepository) -> None:
        self._repository = repository

    async def handle(self, command: CreateAccountCommand) -> str:
        try:
            account_type = AccountType(command.account_type)
        except ValueError:
            raise InvalidAccountTypeException(command.account_type)

        if account_type == AccountType.DEBITO:
            account = Account.create_debit(bank_name=command.bank_name, color=command.color)
        else:
            if (
                command.credit_limit is None
                or command.cut_day is None
                or command.payment_due_day is None
            ):
                from src.shared.domain.domain_exception import DomainException

                raise DomainException(
                    "Para TDC se requieren: credit_limit, cut_day, payment_due_day.",
                    "CREDIT_FIELDS_REQUIRED",
                )
            account = Account.create_credit(
                bank_name=command.bank_name,
                color=command.color,
                credit_limit=command.credit_limit,
                cut_day=command.cut_day,
                payment_due_day=command.payment_due_day,
            )

        await self._repository.save(account)
        return str(account.id)
