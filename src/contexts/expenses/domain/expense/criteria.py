from dataclasses import dataclass
from datetime import date
from uuid import UUID


@dataclass
class ExpenseCriteria:
    category_id: UUID | None = None
    tag: str | None = None
    payment_method: str | None = None
    date_from: date | None = None
    date_to: date | None = None
    order_by: str = "expense_date"
    order: str = "DESC"
    limit: int = 100
    offset: int = 0
