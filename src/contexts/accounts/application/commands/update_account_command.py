from dataclasses import dataclass
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class UpdateAccountCommand(Command):
    account_id: str
    bank_name: str
    color: str
    credit_limit: Decimal | None = None
    cut_day: int | None = None
    payment_due_day: int | None = None
