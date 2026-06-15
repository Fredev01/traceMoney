from dataclasses import dataclass
from datetime import date, datetime

from src.contexts.income.domain.income_amount import IncomeAmount
from src.contexts.income.domain.income_id import IncomeId
from src.contexts.income.domain.income_source import IncomeSource
from src.contexts.shared.domain.aggregate_root import AggregateRoot


@dataclass
class Income(AggregateRoot):
    id: IncomeId
    amount: IncomeAmount
    source: IncomeSource
    note: str | None
    income_date: date
    created_at: datetime

    @classmethod
    def create(
        cls,
        id: IncomeId,
        amount: IncomeAmount,
        source: IncomeSource,
        income_date: date,
        note: str | None = None,
    ) -> "Income":
        return cls(
            id=id,
            amount=amount,
            source=source,
            note=note,
            income_date=income_date,
            created_at=datetime.utcnow(),
        )
