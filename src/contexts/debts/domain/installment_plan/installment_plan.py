from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from src.contexts.debts.domain.installment_plan.errors import (
    DebtNotFoundException,
    PlanAlreadyCancelledException,
    PlanHasPaidPaymentsException,
)
from src.contexts.debts.domain.installment_plan.installment_calculator import InstallmentCalculator
from src.contexts.debts.domain.installment_plan.monthly_payment import MonthlyPayment
from src.contexts.debts.domain.installment_plan.value_objects import DebtId, InterestRate
from src.shared.domain.aggregate_root import AggregateRoot


@dataclass
class InstallmentPlan(AggregateRoot):
    id: DebtId
    credit_card_id: str
    concept: str
    total_amount: Decimal
    num_installments: int
    interest_rate: InterestRate
    purchase_date: date
    monthly_payments: list[MonthlyPayment] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    status: str = field(default="ACTIVO")

    @classmethod
    def create(
        cls,
        credit_card_id: str,
        concept: str,
        total_amount: Decimal,
        num_installments: int,
        interest_rate: InterestRate,
        purchase_date: date,
        cut_day: int,
        payment_due_day: int,
    ) -> "InstallmentPlan":
        from src.contexts.debts.domain.installment_plan.events import InstallmentPlanCreatedEvent

        plan_id = DebtId.generate()
        results = InstallmentCalculator.calculate(
            total_amount=total_amount,
            num_installments=num_installments,
            annual_interest_rate=interest_rate.value,
            start_date=purchase_date,
            cut_day=cut_day,
            payment_due_day=payment_due_day,
        )
        payments = [
            MonthlyPayment.create(
                plan_id=plan_id.value,
                month_number=r.month_number,
                amount=r.amount,
                due_date=r.due_date,
            )
            for r in results
        ]
        plan = cls(
            id=plan_id,
            credit_card_id=credit_card_id,
            concept=concept,
            total_amount=total_amount,
            num_installments=num_installments,
            interest_rate=interest_rate,
            purchase_date=purchase_date,
            monthly_payments=payments,
        )
        plan.record(
            InstallmentPlanCreatedEvent(
                aggregate_id=plan_id.value,
                concept=concept,
                total_amount=total_amount,
            )
        )
        return plan

    @property
    def has_paid_payments(self) -> bool:
        return any(p.status.is_paid for p in self.monthly_payments)

    def cancel(self) -> None:
        if self.status == "CANCELADO":
            raise PlanAlreadyCancelledException()
        self.status = "CANCELADO"

    def update_concept(self, concept: str) -> None:
        self.concept = concept

    def update_all(
        self,
        concept: str,
        total_amount: Decimal,
        num_installments: int,
        interest_rate: InterestRate,
        purchase_date: date,
        cut_day: int,
        payment_due_day: int,
    ) -> None:
        if self.has_paid_payments:
            raise PlanHasPaidPaymentsException()
        results = InstallmentCalculator.calculate(
            total_amount=total_amount,
            num_installments=num_installments,
            annual_interest_rate=interest_rate.value,
            start_date=purchase_date,
            cut_day=cut_day,
            payment_due_day=payment_due_day,
        )
        self.concept = concept
        self.total_amount = total_amount
        self.num_installments = num_installments
        self.interest_rate = interest_rate
        self.purchase_date = purchase_date
        self.monthly_payments = [
            MonthlyPayment.create(
                plan_id=self.id.value,
                month_number=r.month_number,
                amount=r.amount,
                due_date=r.due_date,
            )
            for r in results
        ]

    def mark_payment_as_paid(self, payment_id: str, paid_amount: Decimal | None = None) -> None:
        payment = self._find_payment(payment_id)
        payment.mark_as_paid(paid_amount)

    def adjust_payment_amount(self, payment_id: str, new_amount: Decimal) -> None:
        payment = self._find_payment(payment_id)
        payment.adjust_amount(new_amount)

    def apply_extra_payment(self, extra_amount: Decimal) -> None:
        from src.contexts.debts.domain.installment_plan.events import ExtraPaymentAppliedEvent

        pending = [p for p in self.monthly_payments if not p.status.is_paid]
        if not pending:
            return

        updated = InstallmentCalculator.recalculate_after_extra_payment(
            pending_amounts=[p.amount for p in pending],
            pending_dates=[p.due_date for p in pending],
            extra_amount=extra_amount,
            annual_interest_rate=self.interest_rate.value,
        )
        for i, payment in enumerate(pending):
            if i < len(updated):
                payment.adjust_amount(updated[i].amount)
            else:
                payment.adjust_amount(Decimal("0"))

        self.record(ExtraPaymentAppliedEvent(aggregate_id=self.id.value, extra_amount=extra_amount))

    @property
    def remaining_balance(self) -> Decimal:
        return sum(p.amount for p in self.monthly_payments if not p.status.is_paid)

    @property
    def is_fully_paid(self) -> bool:
        return all(p.status.is_paid for p in self.monthly_payments)

    def _find_payment(self, payment_id: str) -> MonthlyPayment:
        import uuid
        pid = uuid.UUID(payment_id)
        payment = next((p for p in self.monthly_payments if p.id == pid), None)
        if payment is None:
            raise DebtNotFoundException(payment_id)
        return payment
