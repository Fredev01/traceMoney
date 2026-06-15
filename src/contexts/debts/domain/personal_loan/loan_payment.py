import uuid
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from src.contexts.debts.domain.personal_loan.errors import LoanPaymentAlreadyPaidException
from src.shared.domain.entity import Entity


@dataclass
class LoanPayment(Entity):
    id: uuid.UUID
    loan_id: uuid.UUID
    month_number: int
    cuota: Decimal
    interes: Decimal
    abono_capital: Decimal
    saldo_final: Decimal
    due_date: date
    status: str
    paid_at: datetime | None
    paid_amount: Decimal | None

    @classmethod
    def create(
        cls,
        loan_id: uuid.UUID,
        month_number: int,
        cuota: Decimal,
        interes: Decimal,
        abono_capital: Decimal,
        saldo_final: Decimal,
        due_date: date,
    ) -> "LoanPayment":
        return cls(
            id=uuid.uuid4(),
            loan_id=loan_id,
            month_number=month_number,
            cuota=cuota,
            interes=interes,
            abono_capital=abono_capital,
            saldo_final=saldo_final,
            due_date=due_date,
            status="PENDIENTE",
            paid_at=None,
            paid_amount=None,
        )

    def mark_as_paid(self, paid_amount: Decimal | None = None) -> None:
        if self.status == "PAGADO":
            raise LoanPaymentAlreadyPaidException(str(self.id))
        self.status = "PAGADO"
        self.paid_at = datetime.utcnow()
        self.paid_amount = paid_amount if paid_amount is not None else self.cuota
