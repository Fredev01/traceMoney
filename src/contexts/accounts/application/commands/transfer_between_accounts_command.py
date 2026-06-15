from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class TransferBetweenAccountsCommand(Command):
    source_account_id: str
    target_account_id: str
    amount: Decimal
    transfer_date: date
    note: str | None = None
