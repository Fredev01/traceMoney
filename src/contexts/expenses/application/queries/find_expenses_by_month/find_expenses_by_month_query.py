from dataclasses import dataclass
from uuid import UUID

from src.contexts.shared.application.query import Query


@dataclass(frozen=True)
class FindExpensesByMonthQuery(Query):
    year: int
    month: int
    category_id: UUID | None = None
    tag: str | None = None
    payment_method: str | None = None
