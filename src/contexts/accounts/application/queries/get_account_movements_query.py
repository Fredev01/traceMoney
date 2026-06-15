from dataclasses import dataclass

from src.shared.application.query import Query


@dataclass(frozen=True)
class GetAccountMovementsQuery(Query):
    account_id: str
