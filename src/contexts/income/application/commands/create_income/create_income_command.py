from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.contexts.shared.application.command import Command


@dataclass(frozen=True)
class CreateIncomeCommand(Command):
    amount: Decimal
    source: str
    income_date: date
    note: str | None = None
