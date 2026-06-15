import uuid
from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.debts.domain.installment_plan.installment_plan import InstallmentPlan
from src.contexts.debts.domain.installment_plan.monthly_payment import MonthlyPayment
from src.contexts.debts.domain.installment_plan.repository import InstallmentPlanRepository
from src.contexts.debts.domain.installment_plan.value_objects import (
    DebtId,
    InterestRate,
    PaymentStatus,
    PaymentStatusEnum,
)
from src.contexts.debts.infrastructure.persistence.models.installment_plan_model import (
    InstallmentPlanModel,
    MonthlyPaymentModel,
)


class SqlAlchemyInstallmentPlanRepository(InstallmentPlanRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, plan: InstallmentPlan) -> None:
        model = self._to_model(plan)
        await self._session.merge(model)

    async def find_by_id(self, plan_id: DebtId) -> InstallmentPlan | None:
        model = await self._session.get(InstallmentPlanModel, str(plan_id.value))
        return self._to_entity(model) if model else None

    async def find_by_month(self, year: int, month: int) -> list[InstallmentPlan]:
        last_day = monthrange(year, month)[1]
        month_start = date(year, month, 1)
        month_end = date(year, month, last_day)
        stmt = (
            select(InstallmentPlanModel)
            .join(MonthlyPaymentModel, InstallmentPlanModel.id == MonthlyPaymentModel.plan_id)
            .where(MonthlyPaymentModel.due_date >= month_start)
            .where(MonthlyPaymentModel.due_date <= month_end)
            .distinct()
        )
        result = await self._session.execute(stmt)
        return [self._to_entity(m) for m in result.scalars().all()]

    async def find_by_card(self, credit_card_id: str) -> list[InstallmentPlan]:
        stmt = select(InstallmentPlanModel).where(
            InstallmentPlanModel.credit_card_id == credit_card_id
        )
        result = await self._session.execute(stmt)
        return [self._to_entity(m) for m in result.scalars().all()]

    async def delete(self, plan_id: DebtId) -> None:
        model = await self._session.get(InstallmentPlanModel, str(plan_id.value))
        if model:
            await self._session.delete(model)
            await self._session.flush()

    async def find_all_active(self) -> list[InstallmentPlan]:
        stmt = (
            select(InstallmentPlanModel)
            .join(MonthlyPaymentModel, InstallmentPlanModel.id == MonthlyPaymentModel.plan_id)
            .where(MonthlyPaymentModel.status == "PENDIENTE")
            .distinct()
        )
        result = await self._session.execute(stmt)
        return [self._to_entity(m) for m in result.scalars().all()]

    @staticmethod
    def _to_model(plan: InstallmentPlan) -> InstallmentPlanModel:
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
            status=plan.status,
            payments=payment_models,
        )

    @staticmethod
    def _to_entity(model: InstallmentPlanModel) -> InstallmentPlan:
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
            status=model.status,
        )
