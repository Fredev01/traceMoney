from dataclasses import dataclass
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class MarkLoanPaymentAsPaidCommand(Command):
    loan_id: str
    payment_id: str
    paid_amount: Decimal | None = None
