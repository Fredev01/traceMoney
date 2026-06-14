from dataclasses import dataclass
from datetime import date

from src.contexts.shared.application.query import Query


@dataclass(frozen=True)
class FindExpensesByWeekQuery(Query):
    week_start: date
    week_end: date
