from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from src.contexts.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True)
class InstallmentPlanCreatedEvent(DomainEvent):
    concept: str
    total_amount: Decimal
