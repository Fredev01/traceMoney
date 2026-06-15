from dataclasses import dataclass
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class CreateAccountCommand(Command):
    account_type: str  # DEBITO | CREDITO
    bank_name: str
    color: str = "#6366f1"
    credit_limit: Decimal | None = None
    cut_day: int | None = None
    payment_due_day: int | None = None
