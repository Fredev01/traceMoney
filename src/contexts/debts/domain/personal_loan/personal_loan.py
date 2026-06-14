import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from dateutil.relativedelta import relativedelta

from src.shared.domain.aggregate_root import AggregateRoot
from src.contexts.debts.domain.personal_loan.personal_loan_calculator import PersonalLoanCalculator
from src.contexts.debts.domain.personal_loan.loan_payment import LoanPayment
from src.contexts.debts.domain.personal_loan.errors import (
    LoanAlreadyCancelledException,
    LoanHasPaidPaymentsException,
    LoanPaymentNotFoundException,
)


@dataclass
class PersonalLoan(AggregateRoot):
    id: uuid.UUID
    card_id: str
    concept: str
    capital: Decimal
    cat_anual: Decimal
    plazo_meses: int
    loan_date: date
    cuota_mensual: Decimal
    total_pagado: Decimal
    total_intereses: Decimal
    payments: list[LoanPayment] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    status: str = field(default="ACTIVO")

    @classmethod
    def create(
        cls,
        card_id: str,
        concept: str,
        capital: Decimal,
        cat_anual: Decimal,
        plazo_meses: int,
        loan_date: date,
    ) -> "PersonalLoan":
        loan_id = uuid.uuid4()
        result = PersonalLoanCalculator.calculate(capital, cat_anual, plazo_meses)
        payments = [
            LoanPayment.create(
                loan_id=loan_id,
                month_number=row.month_number,
                cuota=row.cuota,
                interes=row.interes,
                abono_capital=row.abono_capital,
                saldo_final=row.saldo_final,
                due_date=loan_date + relativedelta(months=row.month_number),
            )
            for row in result.amortizacion
        ]
        return cls(
            id=loan_id,
            card_id=card_id,
            concept=concept,
            capital=capital,
            cat_anual=cat_anual,
            plazo_meses=plazo_meses,
            loan_date=loan_date,
            cuota_mensual=result.cuota,
            total_pagado=result.total_pagado,
            total_intereses=result.total_intereses,
            payments=payments,
        )

    @property
    def has_paid_payments(self) -> bool:
        return any(p.status == "PAGADO" for p in self.payments)

    def cancel(self) -> None:
        if self.status == "CANCELADO":
            raise LoanAlreadyCancelledException()
        self.status = "CANCELADO"

    def update_concept(self, concept: str) -> None:
        self.concept = concept

    def update_all(
        self,
        concept: str,
        capital: Decimal,
        cat_anual: Decimal,
        plazo_meses: int,
        loan_date: date,
    ) -> None:
        if self.has_paid_payments:
            raise LoanHasPaidPaymentsException()
        result = PersonalLoanCalculator.calculate(capital, cat_anual, plazo_meses)
        self.concept = concept
        self.capital = capital
        self.cat_anual = cat_anual
        self.plazo_meses = plazo_meses
        self.loan_date = loan_date
        self.cuota_mensual = result.cuota
        self.total_pagado = result.total_pagado
        self.total_intereses = result.total_intereses
        self.payments = [
            LoanPayment.create(
                loan_id=self.id,
                month_number=row.month_number,
                cuota=row.cuota,
                interes=row.interes,
                abono_capital=row.abono_capital,
                saldo_final=row.saldo_final,
                due_date=loan_date + relativedelta(months=row.month_number),
            )
            for row in result.amortizacion
        ]

    def mark_payment_as_paid(self, payment_id: str, paid_amount: Decimal | None = None) -> None:
        payment = self._find_payment(payment_id)
        payment.mark_as_paid(paid_amount)

    def _find_payment(self, payment_id: str) -> LoanPayment:
        pid = uuid.UUID(payment_id)
        payment = next((p for p in self.payments if p.id == pid), None)
        if payment is None:
            raise LoanPaymentNotFoundException(payment_id)
        return payment
