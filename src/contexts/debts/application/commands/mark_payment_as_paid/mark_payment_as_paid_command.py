from dataclasses import dataclass
from decimal import Decimal

from src.contexts.shared.application.command import Command


@dataclass(frozen=True)
class MarkPaymentAsPaidCommand(Command):
    plan_id: str
    payment_id: str
    paid_amount: Decimal | None = None
