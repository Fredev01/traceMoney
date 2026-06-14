from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class CreateCreditCardPayload(BaseModel):
    bank_name: str
    credit_limit: Decimal
    cut_day: int
    payment_due_day: int
    color: str = "#6366f1"


class CreateInstallmentPlanPayload(BaseModel):
    credit_card_id: str
    concept: str
    total_amount: Decimal
    num_installments: int
    annual_interest_rate: Decimal = Decimal("0")
    purchase_date: date


class MarkPaymentAsPaidPayload(BaseModel):
    paid_amount: Decimal | None = None


class AddExtraPaymentPayload(BaseModel):
    extra_amount: Decimal


class UpdateCreditCardPayload(BaseModel):
    bank_name: str
    credit_limit: Decimal
    cut_day: int
    payment_due_day: int
    color: str


class CreatePersonalLoanPayload(BaseModel):
    card_id: str
    concept: str
    capital: Decimal
    cat_anual: Decimal
    plazo_meses: int
    loan_date: date


class MarkLoanPaymentAsPaidPayload(BaseModel):
    paid_amount: Decimal | None = None


class BulkMarkPaymentsAsPaidPayload(BaseModel):
    payment_ids: list[str]
    paid_amount: Decimal | None = None


class UpdateInstallmentPlanPayload(BaseModel):
    concept: str
    total_amount: Decimal | None = None
    num_installments: int | None = None
    annual_interest_rate: Decimal | None = None
    purchase_date: date | None = None


class UpdatePersonalLoanPayload(BaseModel):
    concept: str
    capital: Decimal | None = None
    cat_anual: Decimal | None = None
    plazo_meses: int | None = None
    loan_date: date | None = None
