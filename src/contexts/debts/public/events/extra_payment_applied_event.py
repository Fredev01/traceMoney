from dataclasses import dataclass
from decimal import Decimal

from src.contexts.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True)
class ExtraPaymentAppliedEvent(DomainEvent):
    extra_amount: Decimal
