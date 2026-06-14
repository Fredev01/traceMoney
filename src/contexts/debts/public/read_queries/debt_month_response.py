from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from uuid import UUID


@dataclass(frozen=True)
class PaymentDetailResponse:
    payment_id: UUID
    plan_id: UUID
    concept: str
    bank_name: str
    amount: Decimal
    due_date: date
    status: str
    paid_amount: Decimal | None


@dataclass(frozen=True)
class MonthDebtSummaryResponse:
    year: int
    month: int
    payments: list[PaymentDetailResponse]
    total: Decimal
