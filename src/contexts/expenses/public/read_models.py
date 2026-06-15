from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID


@dataclass(frozen=True)
class ExpenseResponse:
    id: UUID
    amount: Decimal
    description: str
    category_id: UUID
    category_name: str | None
    tag: str
    payment_method: str
    expense_date: date
    created_at: datetime
    account_id: UUID | None = None


@dataclass(frozen=True)
class CategoryResponse:
    id: UUID
    name: str
    parent_id: UUID | None
    color: str
