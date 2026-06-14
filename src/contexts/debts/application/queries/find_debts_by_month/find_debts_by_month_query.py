from dataclasses import dataclass

from src.contexts.shared.application.query import Query


@dataclass(frozen=True)
class FindDebtsByMonthQuery(Query):
    year: int
    month: int
