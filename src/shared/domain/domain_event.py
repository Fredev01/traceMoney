from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, kw_only=True)
class DomainEvent:
    aggregate_id: UUID
    occurred_on: datetime = field(default_factory=datetime.utcnow)
