from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID


@dataclass(frozen=True)
class LoanPaymentDetailResponse:
    payment_id: str
    loan_id: str
    concept: str
    bank_name: str
    month_number: int
    cuota: Decimal
    interes: Decimal
    abono_capital: Decimal
    saldo_final: Decimal
    due_date: date
    status: str
    paid_amount: Decimal | None


@dataclass(frozen=True)
class MonthLoanSummaryResponse:
    year: int
    month: int
    payments: list[LoanPaymentDetailResponse]
    total: Decimal


@dataclass(frozen=True)
class CreditCardResponse:
    id: UUID
    bank_name: str
    credit_limit: Decimal
    cut_day: int
    payment_due_day: int
    color: str
    created_at: datetime


@dataclass(frozen=True)
class PaymentDetailResponse:
    payment_id: str
    plan_id: str
    concept: str
    bank_name: str
    amount: Decimal
    due_date: date
    status: str
    paid_amount: Decimal | None
    month_number: int = 0
    num_installments: int = 0


@dataclass(frozen=True)
class MonthDebtSummaryResponse:
    year: int
    month: int
    payments: list[PaymentDetailResponse]
    total: Decimal


@dataclass(frozen=True)
class InstallmentDetailResponse:
    payment_id: str
    month_number: int
    amount: Decimal
    due_date: date
    status: str
    paid_amount: Decimal | None


@dataclass(frozen=True)
class ActivePlanResponse:
    plan_id: str
    concept: str
    bank_name: str
    total_amount: Decimal
    num_installments: int
    purchase_date: date
    payments: list[InstallmentDetailResponse]
    interest_rate: Decimal = Decimal("0")
    credit_card_id: str = ""
    status: str = "ACTIVO"


@dataclass(frozen=True)
class LoanDetailResponse:
    loan_id: str
    concept: str
    capital: Decimal
    cat_anual: Decimal
    plazo_meses: int
    loan_date: date
    bank_name: str
    card_id: str
    status: str
