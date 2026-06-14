import uuid
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.debts.domain.personal_loan.personal_loan import PersonalLoan
from src.contexts.debts.domain.personal_loan.loan_payment import LoanPayment
from src.contexts.debts.domain.personal_loan.repository import PersonalLoanRepository
from src.contexts.debts.infrastructure.persistence.models.personal_loan_model import (
    LoanPaymentModel,
    PersonalLoanModel,
)


class SqlAlchemyPersonalLoanRepository(PersonalLoanRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, loan: PersonalLoan) -> None:
        model = self._to_model(loan)
        await self._session.merge(model)

    async def delete(self, loan_id: uuid.UUID) -> None:
        model = await self._session.get(PersonalLoanModel, str(loan_id))
        if model:
            await self._session.delete(model)
            await self._session.flush()

    async def find_by_id(self, loan_id: uuid.UUID) -> PersonalLoan | None:
        model = await self._session.get(PersonalLoanModel, str(loan_id))
        return self._to_entity(model) if model else None

    @staticmethod
    def _to_model(loan: PersonalLoan) -> PersonalLoanModel:
        payment_models = [
            LoanPaymentModel(
                id=str(p.id),
                loan_id=str(loan.id),
                month_number=p.month_number,
                cuota=p.cuota,
                interes=p.interes,
                abono_capital=p.abono_capital,
                saldo_final=p.saldo_final,
                due_date=p.due_date,
                status=p.status,
                paid_at=p.paid_at,
                paid_amount=p.paid_amount,
            )
            for p in loan.payments
        ]
        return PersonalLoanModel(
            id=str(loan.id),
            card_id=loan.card_id,
            concept=loan.concept,
            capital=loan.capital,
            cat_anual=loan.cat_anual,
            plazo_meses=loan.plazo_meses,
            loan_date=loan.loan_date,
            cuota_mensual=loan.cuota_mensual,
            total_pagado=loan.total_pagado,
            total_intereses=loan.total_intereses,
            created_at=loan.created_at,
            status=loan.status,
            payments=payment_models,
        )

    @staticmethod
    def _to_entity(model: PersonalLoanModel) -> PersonalLoan:
        payments = [
            LoanPayment(
                id=uuid.UUID(p.id),
                loan_id=uuid.UUID(p.loan_id),
                month_number=p.month_number,
                cuota=Decimal(str(p.cuota)),
                interes=Decimal(str(p.interes)),
                abono_capital=Decimal(str(p.abono_capital)),
                saldo_final=Decimal(str(p.saldo_final)),
                due_date=p.due_date,
                status=p.status,
                paid_at=p.paid_at,
                paid_amount=Decimal(str(p.paid_amount)) if p.paid_amount else None,
            )
            for p in model.payments
        ]
        return PersonalLoan(
            id=uuid.UUID(model.id),
            card_id=model.card_id,
            concept=model.concept,
            capital=Decimal(str(model.capital)),
            cat_anual=Decimal(str(model.cat_anual)),
            plazo_meses=model.plazo_meses,
            loan_date=model.loan_date,
            cuota_mensual=Decimal(str(model.cuota_mensual)),
            total_pagado=Decimal(str(model.total_pagado)),
            total_intereses=Decimal(str(model.total_intereses)),
            payments=payments,
            created_at=model.created_at,
            status=model.status,
        )
