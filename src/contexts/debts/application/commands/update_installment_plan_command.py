from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class UpdateInstallmentPlanCommand:
    plan_id: str
    concept: str
    total_amount: Decimal | None = None
    num_installments: int | None = None
    annual_interest_rate: Decimal | None = None
    purchase_date: date | None = None
