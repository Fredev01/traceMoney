from dataclasses import dataclass


@dataclass
class IncomeCriteria:
    year: int | None = None
    month: int | None = None
    order_by: str = "income_date"
    order: str = "DESC"
    limit: int = 100
    offset: int = 0
