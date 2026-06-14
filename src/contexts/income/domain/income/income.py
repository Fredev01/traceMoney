from dataclasses import dataclass
from datetime import date, datetime

from src.shared.domain.aggregate_root import AggregateRoot
from src.contexts.income.domain.income.value_objects import IncomeAmount, IncomeId, IncomeSource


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

    def update(
        self,
        amount: IncomeAmount,
        source: IncomeSource,
        income_date: date,
        note: str | None,
    ) -> None:
        self.amount = amount
        self.source = source
        self.income_date = income_date
        self.note = note
