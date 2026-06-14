from dataclasses import dataclass
from decimal import Decimal

from src.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True)
class InstallmentPlanCreatedEvent(DomainEvent):
    concept: str
    total_amount: Decimal


@dataclass(frozen=True)
class ExtraPaymentAppliedEvent(DomainEvent):
    extra_amount: Decimal
