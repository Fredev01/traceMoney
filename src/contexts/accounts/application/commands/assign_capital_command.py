from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class AssignCapitalCommand(Command):
    account_id: str
    amount: Decimal
    movement_date: date
    note: str | None = None
