from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class UpdateIncomeCommand(Command):
    income_id: str
    amount: Decimal
    source: str
    income_date: date
    note: str | None = None
    account_id: str | None = None
