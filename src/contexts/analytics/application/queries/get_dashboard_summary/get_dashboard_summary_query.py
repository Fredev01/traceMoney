from dataclasses import dataclass

from src.contexts.shared.application.query import Query


@dataclass(frozen=True)
class GetDashboardSummaryQuery(Query):
    year: int
    month: int
