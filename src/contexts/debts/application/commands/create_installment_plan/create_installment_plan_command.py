from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.contexts.shared.application.command import Command


@dataclass(frozen=True)
class CreateInstallmentPlanCommand(Command):
    credit_card_id: str
    concept: str
    total_amount: Decimal
    num_installments: int
    annual_interest_rate: Decimal
    purchase_date: date
