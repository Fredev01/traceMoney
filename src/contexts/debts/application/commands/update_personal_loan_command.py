from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class UpdatePersonalLoanCommand:
    loan_id: str
    concept: str
    capital: Decimal | None = None
    cat_anual: Decimal | None = None
    plazo_meses: int | None = None
    loan_date: date | None = None
