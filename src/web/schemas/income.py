from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class CreateIncomePayload(BaseModel):
    amount: Decimal
    source: str
    income_date: date
    note: str | None = None
    account_id: str | None = None


class UpdateIncomePayload(BaseModel):
    amount: Decimal
    source: str
    income_date: date
    note: str | None = None
    account_id: str | None = None
