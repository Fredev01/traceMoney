from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID


@dataclass(frozen=True)
class IncomeResponse:
    id: UUID
    amount: Decimal
    source: str
    note: str | None
    income_date: date
    created_at: datetime
    account_id: UUID | None = None
