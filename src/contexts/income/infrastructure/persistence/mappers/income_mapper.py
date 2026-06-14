import uuid
from decimal import Decimal

from src.contexts.income.domain.income import Income
from src.contexts.income.domain.income_id import IncomeId
from src.contexts.income.domain.income_amount import IncomeAmount
from src.contexts.income.domain.income_source import IncomeSource
from src.contexts.income.infrastructure.persistence.models.income_model import IncomeModel


class IncomeMapper:
    @staticmethod
    def to_model(income: Income) -> IncomeModel:
        return IncomeModel(
            id=str(income.id.value),
            amount=income.amount.value,
            source=income.source.value,
            note=income.note,
            income_date=income.income_date,
            created_at=income.created_at,
        )

    @staticmethod
    def to_entity(model: IncomeModel) -> Income:
        return Income(
            id=IncomeId(uuid.UUID(model.id)),
            amount=IncomeAmount(Decimal(str(model.amount))),
            source=IncomeSource(model.source),
            note=model.note,
            income_date=model.income_date,
            created_at=model.created_at,
        )
