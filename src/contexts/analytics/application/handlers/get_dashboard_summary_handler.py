import uuid
from calendar import monthrange
from datetime import date
from decimal import Decimal

from src.contexts.accounts.domain.account.value_objects import AccountType
from src.contexts.accounts.infrastructure.persistence.query_models.account_read_repository import (
    AccountReadRepository,
)
from src.contexts.analytics.application.queries.get_dashboard_summary_query import (
    GetDashboardSummaryQuery,
)
from src.contexts.analytics.public.read_models import (
    CategoryBreakdownItem,
    CreditCardStatusItem,
    DashboardSummaryResponse,
    DebitAccountItem,
    DebtSummaryItem,
    MonthlyBalancePoint,
    TagBreakdownItem,
)
from src.contexts.debts.domain.installment_plan.repository import InstallmentPlanRepository
from src.contexts.expenses.domain.category.repository import CategoryRepository
from src.contexts.expenses.domain.expense.criteria import ExpenseCriteria
from src.contexts.expenses.domain.expense.repository import ExpenseRepository
from src.contexts.income.domain.income.repository import IncomeRepository


class GetDashboardSummaryHandler:
    def __init__(
        self,
        expense_repo: ExpenseRepository,
        category_repo: CategoryRepository,
        income_repo: IncomeRepository,
        plan_repo: InstallmentPlanRepository,
        account_read: AccountReadRepository,
    ) -> None:
        self._expense_repo = expense_repo
        self._category_repo = category_repo
        self._income_repo = income_repo
        self._plan_repo = plan_repo
        self._account_read = account_read

    async def handle(self, query: GetDashboardSummaryQuery) -> DashboardSummaryResponse:
        year, month = query.year, query.month
        today = date.today()

        expenses = await self._expense_repo.find_by_criteria(
            ExpenseCriteria(
                date_from=date(year, month, 1),
                date_to=date(year, month, monthrange(year, month)[1]),
                limit=2000,
            )
        )
        incomes = await self._income_repo.find_by_month(year, month)
        plans = await self._plan_repo.find_by_month(year, month)
        categories = await self._category_repo.find_all()
        cat_map = {str(c.id.value): c for c in categories}

        total_income = sum(i.amount.value for i in incomes)
        total_expenses = sum(e.amount.value for e in expenses)

        # Installment plan payments for the month
        total_debt_payments = Decimal("0")
        for plan in plans:
            for p in plan.monthly_payments:
                if p.due_date.year == year and p.due_date.month == month:
                    total_debt_payments += p.amount

        net_balance = total_income - total_expenses - total_debt_payments

        # Category breakdown
        cat_totals: dict[str, Decimal] = {}
        for e in expenses:
            cid = str(e.category_id.value)
            cat_totals[cid] = cat_totals.get(cid, Decimal("0")) + e.amount.value

        category_breakdown = []
        for cid, total in sorted(cat_totals.items(), key=lambda x: x[1], reverse=True):
            cat = cat_map.get(cid)
            pct = float(total / total_expenses * 100) if total_expenses > 0 else 0.0
            category_breakdown.append(
                CategoryBreakdownItem(
                    category_id=cid,
                    category_name=cat.name if cat else "Sin categoría",
                    total=total,
                    percentage=round(pct, 1),
                    color=cat.color if cat else "#94a3b8",
                )
            )

        tag_totals: dict[str, Decimal] = {}
        for e in expenses:
            tag = e.tag.value.value
            tag_totals[tag] = tag_totals.get(tag, Decimal("0")) + e.amount.value
        tag_breakdown = [
            TagBreakdownItem(
                tag=tag,
                total=total,
                percentage=round(
                    float(total / total_expenses * 100) if total_expenses > 0 else 0, 1
                ),
            )
            for tag, total in tag_totals.items()
        ]

        monthly_history = await self._build_monthly_history(year, month)

        all_active = await self._plan_repo.find_all_active()
        active_debts = []
        for plan in all_active:
            account_status = await self._account_read.find_by_id(
                uuid.UUID(plan.credit_card_id)
            ) if plan.credit_card_id else None
            bank_name = account_status.bank_name if account_status else "Desconocido"
            pending = [p for p in plan.monthly_payments if not p.status.is_paid]
            next_payment = min(pending, key=lambda p: p.due_date) if pending else None
            remaining = sum(p.amount for p in pending)
            paid_pct = (
                float((plan.total_amount - remaining) / plan.total_amount * 100)
                if plan.total_amount > 0
                else 0
            )
            active_debts.append(
                DebtSummaryItem(
                    plan_id=str(plan.id.value),
                    concept=plan.concept,
                    bank_name=bank_name,
                    total_amount=plan.total_amount,
                    remaining_balance=remaining,
                    paid_percentage=round(paid_pct, 1),
                    next_payment_amount=next_payment.amount if next_payment else None,
                    next_payment_date=next_payment.due_date.isoformat() if next_payment else None,
                )
            )

        total_active_debt = sum(d.remaining_balance for d in active_debts)

        # Credit card status per account
        credit_card_status = await self._build_credit_card_status(today)

        # Debit accounts balances
        debit_accounts = await self._build_debit_accounts()

        return DashboardSummaryResponse(
            year=year,
            month=month,
            total_income=total_income,
            total_expenses=total_expenses,
            total_debt_payments=total_debt_payments,
            net_balance=net_balance,
            total_active_debt=total_active_debt,
            category_breakdown=category_breakdown,
            tag_breakdown=tag_breakdown,
            monthly_history=monthly_history,
            active_debts=active_debts,
            credit_card_status=credit_card_status,
            debit_accounts=debit_accounts,
        )

    async def _build_credit_card_status(self, today: date) -> list[CreditCardStatusItem]:
        all_accounts = await self._account_read.find_all()
        result = []
        for acc in all_accounts:
            if acc.account_type != AccountType.CREDITO.value:
                continue
            status = await self._account_read.get_account_status(acc.id, today)
            if status is None or status.credit_limit is None:
                continue
            result.append(
                CreditCardStatusItem(
                    account_id=str(acc.id),
                    bank_name=acc.bank_name,
                    color=acc.color,
                    credit_limit=status.credit_limit,
                    cut_day=status.cut_day or 1,
                    payment_due_day=status.payment_due_day or 1,
                    current_cycle_charges=status.current_cycle_charges or Decimal("0"),
                    total_owed=status.total_owed or Decimal("0"),
                    available_limit=status.available_limit or Decimal("0"),
                    utilization_pct=status.utilization_pct or 0.0,
                    next_payment_amount=status.next_payment_amount or Decimal("0"),
                    next_payment_date=status.next_payment_date,
                    days_to_cut=status.days_to_cut or 0,
                    days_to_payment=status.days_to_payment or 0,
                )
            )
        return result

    async def _build_debit_accounts(self) -> list[DebitAccountItem]:
        all_accounts = await self._account_read.find_all()
        result = []
        for acc in all_accounts:
            if acc.account_type != AccountType.DEBITO.value:
                continue
            balance = await self._account_read.get_debit_balance(acc.id)
            result.append(
                DebitAccountItem(
                    account_id=str(acc.id),
                    bank_name=acc.bank_name,
                    color=acc.color,
                    balance=balance,
                )
            )
        return result

    async def _build_monthly_history(self, year: int, month: int) -> list[MonthlyBalancePoint]:
        points = []
        for i in range(5, -1, -1):
            m = month - i
            y = year
            while m <= 0:
                m += 12
                y -= 1
            expenses = await self._expense_repo.find_by_criteria(
                ExpenseCriteria(
                    date_from=date(y, m, 1),
                    date_to=date(y, m, monthrange(y, m)[1]),
                    limit=2000,
                )
            )
            incomes = await self._income_repo.find_by_month(y, m)
            plans = await self._plan_repo.find_by_month(y, m)
            te = sum(e.amount.value for e in expenses)
            ti = sum(i.amount.value for i in incomes)
            td = Decimal("0")
            for plan in plans:
                for p in plan.monthly_payments:
                    if p.due_date.year == y and p.due_date.month == m:
                        td += p.amount
            points.append(
                MonthlyBalancePoint(
                    year=y, month=m,
                    total_income=ti, total_expenses=te, total_debt_payments=td,
                    net_balance=ti - te - td,
                )
            )
        return points
