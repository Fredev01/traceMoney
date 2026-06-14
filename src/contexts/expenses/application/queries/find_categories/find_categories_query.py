from dataclasses import dataclass

from src.contexts.shared.application.query import Query


@dataclass(frozen=True)
class FindCategoriesQuery(Query):
    pass
