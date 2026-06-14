from dataclasses import dataclass
from decimal import Decimal

from src.contexts.shared.application.command import Command


@dataclass(frozen=True)
class AddExtraPaymentCommand(Command):
    plan_id: str
    extra_amount: Decimal
