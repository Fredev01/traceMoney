from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class UpdateExpenseCommand(Command):
    expense_id: str
    amount: Decimal | None = None
    description: str | None = None
    category_id: str | None = None
    tag: str | None = None
    payment_method: str | None = None
    expense_date: date | None = None
    account_id: str | None = None
