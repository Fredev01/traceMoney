from dataclasses import dataclass
from decimal import Decimal

from src.contexts.shared.application.command import Command


@dataclass(frozen=True)
class CreateCreditCardCommand(Command):
    bank_name: str
    credit_limit: Decimal
    cut_day: int
    payment_due_day: int
    color: str = "#6366f1"
