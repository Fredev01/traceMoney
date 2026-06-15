from dataclasses import dataclass
from decimal import Decimal

from src.contexts.shared.domain.domain_event import DomainEvent


@dataclass(frozen=True)
class ExpenseCreatedEvent(DomainEvent):
    amount: Decimal
    description: str
    tag: str
