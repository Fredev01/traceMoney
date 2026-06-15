import uuid
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from src.contexts.debts.domain.exceptions.payment_already_paid_exception import (
    PaymentAlreadyPaidException,
)
from src.contexts.debts.domain.payment_status import PaymentStatus
from src.contexts.shared.domain.entity import Entity


@dataclass
class MonthlyPayment(Entity):
    id: uuid.UUID
    plan_id: uuid.UUID
    month_number: int
    amount: Decimal
    due_date: date
    status: PaymentStatus
    paid_at: datetime | None
    paid_amount: Decimal | None

    @classmethod
    def create(
        cls,
        plan_id: uuid.UUID,
        month_number: int,
        amount: Decimal,
        due_date: date,
    ) -> "MonthlyPayment":
        return cls(
            id=uuid.uuid4(),
            plan_id=plan_id,
            month_number=month_number,
            amount=amount,
            due_date=due_date,
            status=PaymentStatus.pendiente(),
            paid_at=None,
            paid_amount=None,
        )

    def mark_as_paid(self, paid_amount: Decimal | None = None) -> None:
        if self.status.is_paid:
            raise PaymentAlreadyPaidException(str(self.id))
        self.status = PaymentStatus.pagado()
        self.paid_at = datetime.utcnow()
        self.paid_amount = paid_amount if paid_amount is not None else self.amount

    def adjust_amount(self, new_amount: Decimal) -> None:
        self.amount = new_amount
