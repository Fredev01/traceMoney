from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class CreatePersonalLoanCommand(Command):
    card_id: str
    concept: str
    capital: Decimal
    cat_anual: Decimal
    plazo_meses: int
    loan_date: date
