from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class CreateAccountPayload(BaseModel):
    account_type: str  # DEBITO | CREDITO
    bank_name: str
    color: str = "#6366f1"
    credit_limit: Decimal | None = None
    cut_day: int | None = None
    payment_due_day: int | None = None


class UpdateAccountPayload(BaseModel):
    bank_name: str
    color: str
    credit_limit: Decimal | None = None
    cut_day: int | None = None
    payment_due_day: int | None = None


class AssignCapitalPayload(BaseModel):
    amount: Decimal
    movement_date: date
    note: str | None = None


class TransferPayload(BaseModel):
    target_account_id: str
    amount: Decimal
    transfer_date: date
    note: str | None = None
