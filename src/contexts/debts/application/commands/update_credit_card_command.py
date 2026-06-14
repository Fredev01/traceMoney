from dataclasses import dataclass
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class UpdateCreditCardCommand(Command):
    card_id: str
    bank_name: str
    credit_limit: Decimal
    cut_day: int
    payment_due_day: int
    color: str
