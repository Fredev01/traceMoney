from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class CreateExpenseCommand(Command):
    amount: Decimal
    description: str
    category_id: str
    tag: str
    payment_method: str
    expense_date: date
    account_id: str | None = None
