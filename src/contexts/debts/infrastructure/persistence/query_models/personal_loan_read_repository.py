from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.debts.infrastructure.persistence.models.personal_loan_model import (
    LoanPaymentModel,
    PersonalLoanModel,
)
from src.contexts.debts.infrastructure.persistence.models.credit_card_model import CreditCardModel
from src.contexts.debts.public.read_models import (
    LoanDetailResponse,
    LoanPaymentDetailResponse,
    MonthLoanSummaryResponse,
)


class PersonalLoanReadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_month(self, year: int, month: int) -> MonthLoanSummaryResponse:
        last_day = monthrange(year, month)[1]
        month_start = date(year, month, 1)
        month_end = date(year, month, last_day)

        stmt = (
            select(PersonalLoanModel)
            .join(LoanPaymentModel, PersonalLoanModel.id == LoanPaymentModel.loan_id)
            .where(LoanPaymentModel.due_date >= month_start)
            .where(LoanPaymentModel.due_date <= month_end)
            .where(
                or_(
                    PersonalLoanModel.status == "ACTIVO",
                    LoanPaymentModel.status == "PAGADO",
                )
            )
            .distinct()
        )
        result = await self._session.execute(stmt)
        loans = result.scalars().all()

        card_ids = list({loan.card_id for loan in loans})
        cards: dict[str, str] = {}
        if card_ids:
            card_stmt = select(CreditCardModel).where(CreditCardModel.id.in_(card_ids))
            card_result = await self._session.execute(card_stmt)
            cards = {m.id: m.bank_name for m in card_result.scalars().all()}

        payments = []
        for loan in loans:
            bank_name = cards.get(loan.card_id, "Desconocido")
            for p in loan.payments:
                if p.due_date.year == year and p.due_date.month == month:
                    payments.append(
                        LoanPaymentDetailResponse(
                            payment_id=p.id,
                            loan_id=loan.id,
                            concept=loan.concept,
                            bank_name=bank_name,
                            month_number=p.month_number,
                            cuota=Decimal(str(p.cuota)),
                            interes=Decimal(str(p.interes)),
                            abono_capital=Decimal(str(p.abono_capital)),
                            saldo_final=Decimal(str(p.saldo_final)),
                            due_date=p.due_date,
                            status=p.status,
                            paid_amount=Decimal(str(p.paid_amount)) if p.paid_amount else None,
                        )
                    )

        total = sum(p.cuota for p in payments)
        return MonthLoanSummaryResponse(year=year, month=month, payments=payments, total=total)

    async def find_by_id(self, loan_id: str) -> LoanDetailResponse | None:
        loan = await self._session.get(PersonalLoanModel, loan_id)
        if loan is None:
            return None
        card = await self._session.get(CreditCardModel, loan.card_id)
        bank_name = card.bank_name if card else "Desconocido"
        return LoanDetailResponse(
            loan_id=loan.id,
            concept=loan.concept,
            capital=Decimal(str(loan.capital)),
            cat_anual=Decimal(str(loan.cat_anual)),
            plazo_meses=loan.plazo_meses,
            loan_date=loan.loan_date,
            bank_name=bank_name,
            card_id=loan.card_id,
            status=loan.status,
        )
