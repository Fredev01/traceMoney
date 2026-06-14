from decimal import Decimal

from src.contexts.debts.application.queries.find_debts_by_month.find_debts_by_month_query import FindDebtsByMonthQuery
from src.contexts.debts.domain.installment_plan_repository import InstallmentPlanRepository
from src.contexts.debts.domain.credit_card_repository import CreditCardRepository
from src.contexts.debts.public.read_queries.debt_month_response import (
    MonthDebtSummaryResponse,
    PaymentDetailResponse,
)


class FindDebtsByMonthHandler:
    def __init__(
        self,
        plan_repository: InstallmentPlanRepository,
        card_repository: CreditCardRepository,
    ) -> None:
        self._plan_repo = plan_repository
        self._card_repo = card_repository

    async def handle(self, query: FindDebtsByMonthQuery) -> MonthDebtSummaryResponse:
        plans = await self._plan_repo.find_by_month(query.year, query.month)
        cards = await self._card_repo.find_all()
        card_map = {str(c.id): c for c in cards}

        payments = []
        for plan in plans:
            card = card_map.get(plan.credit_card_id)
            bank_name = card.bank_name if card else "Desconocido"
            for p in plan.monthly_payments:
                if p.due_date.year == query.year and p.due_date.month == query.month:
                    payments.append(
                        PaymentDetailResponse(
                            payment_id=p.id,
                            plan_id=plan.id.value,
                            concept=plan.concept,
                            bank_name=bank_name,
                            amount=p.amount,
                            due_date=p.due_date,
                            status=p.status.value.value,
                            paid_amount=p.paid_amount,
                        )
                    )

        total = sum(p.amount for p in payments)
        return MonthDebtSummaryResponse(
            year=query.year, month=query.month, payments=payments, total=total
        )
