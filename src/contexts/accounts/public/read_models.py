from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID


@dataclass(frozen=True)
class AccountResponse:
    id: UUID
    account_type: str  # DEBITO | CREDITO
    bank_name: str
    color: str
    credit_limit: Decimal | None
    cut_day: int | None
    payment_due_day: int | None
    created_at: datetime


@dataclass(frozen=True)
class AccountMovementResponse:
    id: UUID
    account_id: UUID
    movement_type: str
    amount: Decimal
    movement_date: date
    note: str | None
    related_account_id: UUID | None


@dataclass(frozen=True)
class AccountStatusResponse:
    id: UUID
    account_type: str
    bank_name: str
    color: str
    # Debit fields
    balance: Decimal | None
    # Credit fields
    credit_limit: Decimal | None
    cut_day: int | None
    payment_due_day: int | None
    current_cycle_charges: Decimal | None
    total_owed: Decimal | None
    available_limit: Decimal | None
    utilization_pct: float | None
    next_payment_amount: Decimal | None
    next_payment_date: date | None
    days_to_cut: int | None
    days_to_payment: int | None
