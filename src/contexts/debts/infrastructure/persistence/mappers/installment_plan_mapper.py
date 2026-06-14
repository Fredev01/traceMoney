import uuid
from decimal import Decimal

from src.contexts.debts.domain.debt_id import DebtId
from src.contexts.debts.domain.installment_plan import InstallmentPlan
from src.contexts.debts.domain.interest_rate import InterestRate
from src.contexts.debts.domain.monthly_payment import MonthlyPayment
from src.contexts.debts.domain.payment_status import PaymentStatus, PaymentStatusEnum
from src.contexts.debts.infrastructure.persistence.models.installment_plan_model import (
    InstallmentPlanModel,
    MonthlyPaymentModel,
)


class InstallmentPlanMapper:
    @staticmethod
    def to_model(plan: InstallmentPlan) -> InstallmentPlanModel:
        payment_models = [
            MonthlyPaymentModel(
                id=str(p.id),
                plan_id=str(plan.id.value),
                month_number=p.month_number,
                amount=p.amount,
                due_date=p.due_date,
                status=p.status.value.value,
                paid_at=p.paid_at,
                paid_amount=p.paid_amount,
            )
            for p in plan.monthly_payments
        ]
        return InstallmentPlanModel(
            id=str(plan.id.value),
            credit_card_id=plan.credit_card_id,
            concept=plan.concept,
            total_amount=plan.total_amount,
            num_installments=plan.num_installments,
            interest_rate=plan.interest_rate.value,
            purchase_date=plan.purchase_date,
            created_at=plan.created_at,
            payments=payment_models,
        )

    @staticmethod
    def to_entity(model: InstallmentPlanModel) -> InstallmentPlan:
        payments = [
            MonthlyPayment(
                id=uuid.UUID(p.id),
                plan_id=uuid.UUID(p.plan_id),
                month_number=p.month_number,
                amount=Decimal(str(p.amount)),
                due_date=p.due_date,
                status=PaymentStatus(value=PaymentStatusEnum(p.status)),
                paid_at=p.paid_at,
                paid_amount=Decimal(str(p.paid_amount)) if p.paid_amount else None,
            )
            for p in model.payments
        ]
        return InstallmentPlan(
            id=DebtId(uuid.UUID(model.id)),
            credit_card_id=model.credit_card_id,
            concept=model.concept,
            total_amount=Decimal(str(model.total_amount)),
            num_installments=model.num_installments,
            interest_rate=InterestRate(Decimal(str(model.interest_rate))),
            purchase_date=model.purchase_date,
            monthly_payments=payments,
            created_at=model.created_at,
        )
