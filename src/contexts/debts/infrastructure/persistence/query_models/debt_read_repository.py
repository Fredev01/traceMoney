from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.debts.infrastructure.persistence.models.installment_plan_model import (
    InstallmentPlanModel,
    MonthlyPaymentModel,
)
from src.contexts.debts.infrastructure.persistence.models.credit_card_model import CreditCardModel
from sqlalchemy import or_

from src.contexts.debts.public.read_models import (
    ActivePlanResponse,
    InstallmentDetailResponse,
    MonthDebtSummaryResponse,
    PaymentDetailResponse,
)


class DebtReadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_month(self, year: int, month: int) -> MonthDebtSummaryResponse:
        last_day = monthrange(year, month)[1]
        month_start = date(year, month, 1)
        month_end = date(year, month, last_day)

        stmt = (
            select(InstallmentPlanModel)
            .join(MonthlyPaymentModel, InstallmentPlanModel.id == MonthlyPaymentModel.plan_id)
            .where(MonthlyPaymentModel.due_date >= month_start)
            .where(MonthlyPaymentModel.due_date <= month_end)
            .where(
                or_(
                    InstallmentPlanModel.status == "ACTIVO",
                    MonthlyPaymentModel.status == "PAGADO",
                )
            )
            .distinct()
        )
        result = await self._session.execute(stmt)
        plans = result.scalars().all()

        card_ids = list({p.credit_card_id for p in plans})
        cards: dict[str, str] = {}
        if card_ids:
            card_stmt = select(CreditCardModel).where(CreditCardModel.id.in_(card_ids))
            card_result = await self._session.execute(card_stmt)
            cards = {m.id: m.bank_name for m in card_result.scalars().all()}

        payments = []
        for plan in plans:
            bank_name = cards.get(plan.credit_card_id, "Desconocido")
            for p in plan.payments:
                if p.due_date.year == year and p.due_date.month == month:
                    payments.append(
                        PaymentDetailResponse(
                            payment_id=p.id,
                            plan_id=plan.id,
                            concept=plan.concept,
                            bank_name=bank_name,
                            amount=Decimal(str(p.amount)),
                            due_date=p.due_date,
                            status=p.status,
                            paid_amount=Decimal(str(p.paid_amount)) if p.paid_amount else None,
                            month_number=p.month_number,
                            num_installments=plan.num_installments,
                        )
                    )

        total = sum(p.amount for p in payments)
        return MonthDebtSummaryResponse(year=year, month=month, payments=payments, total=total)

    async def find_all_active(self) -> list[ActivePlanResponse]:
        stmt = (
            select(InstallmentPlanModel)
            .join(MonthlyPaymentModel, InstallmentPlanModel.id == MonthlyPaymentModel.plan_id)
            .where(MonthlyPaymentModel.status == "PENDIENTE")
            .where(InstallmentPlanModel.status == "ACTIVO")
            .distinct()
        )
        result = await self._session.execute(stmt)
        plans = result.scalars().all()

        card_ids = list({p.credit_card_id for p in plans})
        cards: dict[str, str] = {}
        if card_ids:
            card_stmt = select(CreditCardModel).where(CreditCardModel.id.in_(card_ids))
            card_result = await self._session.execute(card_stmt)
            cards = {m.id: m.bank_name for m in card_result.scalars().all()}

        active_plans = []
        for plan in plans:
            bank_name = cards.get(plan.credit_card_id, "Desconocido")
            installments = sorted(
                [
                    InstallmentDetailResponse(
                        payment_id=p.id,
                        month_number=p.month_number,
                        amount=Decimal(str(p.amount)),
                        due_date=p.due_date,
                        status=p.status,
                        paid_amount=Decimal(str(p.paid_amount)) if p.paid_amount else None,
                    )
                    for p in plan.payments
                ],
                key=lambda x: x.month_number,
            )
            active_plans.append(
                ActivePlanResponse(
                    plan_id=plan.id,
                    concept=plan.concept,
                    bank_name=bank_name,
                    total_amount=Decimal(str(plan.total_amount)),
                    num_installments=plan.num_installments,
                    purchase_date=plan.purchase_date,
                    payments=installments,
                    interest_rate=Decimal(str(plan.interest_rate)),
                    credit_card_id=plan.credit_card_id,
                    status=plan.status,
                )
            )

        return active_plans
