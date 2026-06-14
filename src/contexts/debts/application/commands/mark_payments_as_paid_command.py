from dataclasses import dataclass, field
from decimal import Decimal

from src.shared.application.command import Command


@dataclass(frozen=True)
class MarkPaymentsAsPaidCommand(Command):
    plan_id: str
    payment_ids: tuple[str, ...]
    paid_amount: Decimal | None = None
