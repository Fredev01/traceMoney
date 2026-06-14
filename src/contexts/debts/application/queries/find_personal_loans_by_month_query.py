from dataclasses import dataclass

from src.shared.application.query import Query


@dataclass(frozen=True)
class FindPersonalLoansByMonthQuery(Query):
    year: int
    month: int
