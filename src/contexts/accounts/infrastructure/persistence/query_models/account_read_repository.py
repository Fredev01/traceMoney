import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.accounts.domain.account.value_objects import AccountType
from src.contexts.accounts.infrastructure.persistence.models.account_model import AccountModel
from src.contexts.accounts.infrastructure.persistence.models.account_movement_model import (
    AccountMovementModel,
)
from src.contexts.accounts.public.read_models import (
    AccountMovementResponse,
    AccountResponse,
    AccountStatusResponse,
)
from src.shared.domain.billing_cycle import current_cycle_window, first_due_date


class AccountReadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all(self) -> list[AccountResponse]:
        result = await self._session.execute(select(AccountModel).order_by(AccountModel.bank_name))
        return [self._to_response(m) for m in result.scalars().all()]

    async def find_by_id(self, account_id: uuid.UUID) -> AccountResponse | None:
        model = await self._session.get(AccountModel, str(account_id))
        return self._to_response(model) if model else None

    async def get_movements(self, account_id: uuid.UUID) -> list[AccountMovementResponse]:
        stmt = (
            select(AccountMovementModel)
            .where(AccountMovementModel.account_id == str(account_id))
            .order_by(AccountMovementModel.movement_date.desc())
        )
        result = await self._session.execute(stmt)
        return [
            AccountMovementResponse(
                id=uuid.UUID(m.id),
                account_id=uuid.UUID(m.account_id),
                movement_type=m.movement_type,
                amount=Decimal(str(m.amount)),
                movement_date=m.movement_date,
                note=m.note,
                related_account_id=(
                    uuid.UUID(m.related_account_id) if m.related_account_id else None
                ),
            )
            for m in result.scalars().all()
        ]

    async def get_debit_balance(self, account_id: uuid.UUID) -> Decimal:
        movements_sum = await self._sum_movements(account_id)
        expense_sum = await self._sum_debit_expenses(account_id)
        income_sum = await self._sum_assigned_incomes(account_id)
        return movements_sum + income_sum - expense_sum

    async def _sum_movements(self, account_id: uuid.UUID) -> Decimal:
        stmt = select(func.coalesce(func.sum(AccountMovementModel.amount), 0)).where(
            AccountMovementModel.account_id == str(account_id)
        )
        result = await self._session.execute(stmt)
        val = result.scalar()
        return Decimal(str(val)) if val is not None else Decimal("0")

    async def _sum_debit_expenses(self, account_id: uuid.UUID) -> Decimal:
        from src.contexts.expenses.infrastructure.persistence.models.expense_model import (
            ExpenseModel,
        )
        stmt = select(func.coalesce(func.sum(ExpenseModel.amount), 0)).where(
            ExpenseModel.account_id == str(account_id),
            ExpenseModel.payment_method == "DEBITO",
        )
        result = await self._session.execute(stmt)
        val = result.scalar()
        return Decimal(str(val)) if val is not None else Decimal("0")

    async def _sum_assigned_incomes(self, account_id: uuid.UUID) -> Decimal:
        from src.contexts.income.infrastructure.persistence.models.income_model import IncomeModel
        stmt = select(func.coalesce(func.sum(IncomeModel.amount), 0)).where(
            IncomeModel.account_id == str(account_id)
        )
        result = await self._session.execute(stmt)
        val = result.scalar()
        return Decimal(str(val)) if val is not None else Decimal("0")

    async def get_account_status(
        self,
        account_id: uuid.UUID,
        today: date | None = None,
    ) -> AccountStatusResponse | None:
        model = await self._session.get(AccountModel, str(account_id))
        if model is None:
            return None

        today = today or date.today()

        if model.account_type == AccountType.DEBITO.value:
            balance = await self.get_debit_balance(account_id)
            return AccountStatusResponse(
                id=uuid.UUID(model.id),
                account_type=model.account_type,
                bank_name=model.bank_name,
                color=model.color,
                balance=balance,
                credit_limit=None,
                cut_day=None,
                payment_due_day=None,
                current_cycle_charges=None,
                total_owed=None,
                available_limit=None,
                utilization_pct=None,
                next_payment_amount=None,
                next_payment_date=None,
                days_to_cut=None,
                days_to_payment=None,
            )

        # Credit account
        credit_limit = Decimal(str(model.credit_limit)) if model.credit_limit else Decimal("0")
        cut_day = model.cut_day or 1
        payment_due_day = model.payment_due_day or 1

        cycle_start, cut_date = current_cycle_window(today, cut_day)
        current_cycle_charges = await self._sum_credit_cycle_charges(
            account_id, cycle_start, cut_date
        )
        installment_owed = await self._sum_installment_pending(account_id)
        loan_owed = await self._sum_loan_pending(account_id)
        total_owed = current_cycle_charges + installment_owed + loan_owed
        available_limit = max(Decimal("0"), credit_limit - total_owed)
        utilization_pct = float(total_owed / credit_limit * 100) if credit_limit > 0 else 0.0

        next_payment_date_val = first_due_date(today, cut_day, payment_due_day)
        next_payment_amount = await self._sum_next_payment(
            account_id, next_payment_date_val, today, cut_day, payment_due_day
        )

        days_to_cut = (cut_date - today).days
        days_to_payment = (next_payment_date_val - today).days

        return AccountStatusResponse(
            id=uuid.UUID(model.id),
            account_type=model.account_type,
            bank_name=model.bank_name,
            color=model.color,
            balance=None,
            credit_limit=credit_limit,
            cut_day=cut_day,
            payment_due_day=payment_due_day,
            current_cycle_charges=current_cycle_charges,
            total_owed=total_owed,
            available_limit=available_limit,
            utilization_pct=round(utilization_pct, 1),
            next_payment_amount=next_payment_amount,
            next_payment_date=next_payment_date_val,
            days_to_cut=days_to_cut,
            days_to_payment=days_to_payment,
        )

    async def _sum_credit_cycle_charges(
        self, account_id: uuid.UUID, cycle_start: date, cut_date: date
    ) -> Decimal:
        from src.contexts.expenses.infrastructure.persistence.models.expense_model import (
            ExpenseModel,
        )
        stmt = select(func.coalesce(func.sum(ExpenseModel.amount), 0)).where(
            ExpenseModel.account_id == str(account_id),
            ExpenseModel.payment_method == "CREDITO",
            ExpenseModel.expense_date >= cycle_start,
            ExpenseModel.expense_date <= cut_date,
        )
        result = await self._session.execute(stmt)
        val = result.scalar()
        return Decimal(str(val)) if val is not None else Decimal("0")

    async def _sum_installment_pending(self, account_id: uuid.UUID) -> Decimal:
        from src.contexts.debts.infrastructure.persistence.models.installment_plan_model import (
            InstallmentPlanModel,
            MonthlyPaymentModel,
        )
        stmt = select(func.coalesce(func.sum(MonthlyPaymentModel.amount), 0)).join(
            InstallmentPlanModel, MonthlyPaymentModel.plan_id == InstallmentPlanModel.id
        ).where(
            InstallmentPlanModel.credit_card_id == str(account_id),
            InstallmentPlanModel.status == "ACTIVO",
            MonthlyPaymentModel.status == "PENDIENTE",
        )
        result = await self._session.execute(stmt)
        val = result.scalar()
        return Decimal(str(val)) if val is not None else Decimal("0")

    async def _sum_loan_pending(self, account_id: uuid.UUID) -> Decimal:
        from src.contexts.debts.infrastructure.persistence.models.personal_loan_model import (
            LoanPaymentModel,
            PersonalLoanModel,
        )
        stmt = select(func.coalesce(func.sum(LoanPaymentModel.cuota), 0)).join(
            PersonalLoanModel, LoanPaymentModel.loan_id == PersonalLoanModel.id
        ).where(
            PersonalLoanModel.card_id == str(account_id),
            PersonalLoanModel.status == "ACTIVO",
            LoanPaymentModel.status == "PENDIENTE",
        )
        result = await self._session.execute(stmt)
        val = result.scalar()
        return Decimal(str(val)) if val is not None else Decimal("0")

    async def _sum_next_payment(
        self,
        account_id: uuid.UUID,
        next_payment_date: date,
        today: date,
        cut_day: int,
        payment_due_day: int,
    ) -> Decimal:
        from src.contexts.debts.infrastructure.persistence.models.installment_plan_model import (
            InstallmentPlanModel,
            MonthlyPaymentModel,
        )
        from src.contexts.expenses.infrastructure.persistence.models.expense_model import (
            ExpenseModel,
        )
        from src.shared.domain.billing_cycle import current_cycle_window

        cycle_start, cut_date = current_cycle_window(today, cut_day)

        plan_stmt = select(func.coalesce(func.sum(MonthlyPaymentModel.amount), 0)).join(
            InstallmentPlanModel, MonthlyPaymentModel.plan_id == InstallmentPlanModel.id
        ).where(
            InstallmentPlanModel.credit_card_id == str(account_id),
            InstallmentPlanModel.status == "ACTIVO",
            MonthlyPaymentModel.status == "PENDIENTE",
            MonthlyPaymentModel.due_date == next_payment_date,
        )
        plan_result = await self._session.execute(plan_stmt)
        plan_total = Decimal(str(plan_result.scalar() or 0))

        charge_stmt = select(func.coalesce(func.sum(ExpenseModel.amount), 0)).where(
            ExpenseModel.account_id == str(account_id),
            ExpenseModel.payment_method == "CREDITO",
            ExpenseModel.expense_date >= cycle_start,
            ExpenseModel.expense_date <= cut_date,
        )
        charge_result = await self._session.execute(charge_stmt)
        charge_total = Decimal(str(charge_result.scalar() or 0))

        return plan_total + charge_total

    @staticmethod
    def _to_response(model: AccountModel) -> AccountResponse:
        return AccountResponse(
            id=uuid.UUID(model.id),
            account_type=model.account_type,
            bank_name=model.bank_name,
            color=model.color,
            credit_limit=(
                Decimal(str(model.credit_limit)) if model.credit_limit is not None else None
            ),
            cut_day=model.cut_day,
            payment_due_day=model.payment_due_day,
            created_at=model.created_at,
        )
