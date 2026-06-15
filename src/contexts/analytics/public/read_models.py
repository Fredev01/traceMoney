from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class MonthlyBalancePoint:
    year: int
    month: int
    total_income: Decimal
    total_expenses: Decimal
    total_debt_payments: Decimal
    net_balance: Decimal


@dataclass(frozen=True)
class CategoryBreakdownItem:
    category_id: str
    category_name: str
    total: Decimal
    percentage: float
    color: str


@dataclass(frozen=True)
class TagBreakdownItem:
    tag: str
    total: Decimal
    percentage: float


@dataclass(frozen=True)
class DebtSummaryItem:
    plan_id: str
    concept: str
    bank_name: str
    total_amount: Decimal
    remaining_balance: Decimal
    paid_percentage: float
    next_payment_amount: Decimal | None
    next_payment_date: str | None


@dataclass(frozen=True)
class CreditCardStatusItem:
    account_id: str
    bank_name: str
    color: str
    credit_limit: Decimal
    cut_day: int
    payment_due_day: int
    current_cycle_charges: Decimal
    total_owed: Decimal
    available_limit: Decimal
    utilization_pct: float
    next_payment_amount: Decimal
    next_payment_date: date | None
    days_to_cut: int
    days_to_payment: int


@dataclass(frozen=True)
class DebitAccountItem:
    account_id: str
    bank_name: str
    color: str
    balance: Decimal


@dataclass(frozen=True)
class CashflowPoint:
    year: int
    month: int
    label: str
    installment_payments: Decimal
    loan_payments: Decimal
    credit_charges: Decimal
    fixed_expenses: Decimal
    total_outflow: Decimal


@dataclass(frozen=True)
class DashboardSummaryResponse:
    year: int
    month: int
    total_income: Decimal
    total_expenses: Decimal
    total_debt_payments: Decimal
    net_balance: Decimal
    total_active_debt: Decimal
    category_breakdown: list[CategoryBreakdownItem]
    tag_breakdown: list[TagBreakdownItem]
    monthly_history: list[MonthlyBalancePoint]
    active_debts: list[DebtSummaryItem]
    credit_card_status: list[CreditCardStatusItem]
    debit_accounts: list[DebitAccountItem]
