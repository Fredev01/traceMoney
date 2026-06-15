from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class CreateExpensePayload(BaseModel):
    amount: Decimal
    description: str
    category_id: str
    tag: str
    payment_method: str
    expense_date: date
    account_id: str | None = None


class UpdateExpensePayload(BaseModel):
    amount: Decimal | None = None
    description: str | None = None
    category_id: str | None = None
    tag: str | None = None
    payment_method: str | None = None
    expense_date: date | None = None
    account_id: str | None = None


class CreateCategoryPayload(BaseModel):
    name: str
    color: str = "#6366f1"
    parent_id: str | None = None


class UpdateCategoryPayload(BaseModel):
    name: str
    color: str
