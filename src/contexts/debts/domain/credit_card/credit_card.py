import uuid
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from src.shared.domain.aggregate_root import AggregateRoot


@dataclass
class CreditCard(AggregateRoot):
    id: uuid.UUID
    bank_name: str
    credit_limit: Decimal
    cut_day: int
    payment_due_day: int
    color: str
    created_at: datetime

    @classmethod
    def create(
        cls,
        bank_name: str,
        credit_limit: Decimal,
        cut_day: int,
        payment_due_day: int,
        color: str = "#6366f1",
    ) -> "CreditCard":
        return cls(
            id=uuid.uuid4(),
            bank_name=bank_name,
            credit_limit=credit_limit,
            cut_day=cut_day,
            payment_due_day=payment_due_day,
            color=color,
            created_at=datetime.utcnow(),
        )

    def update(
        self,
        bank_name: str,
        credit_limit: Decimal,
        cut_day: int,
        payment_due_day: int,
        color: str,
    ) -> None:
        self.bank_name = bank_name
        self.credit_limit = credit_limit
        self.cut_day = cut_day
        self.payment_due_day = payment_due_day
        self.color = color
