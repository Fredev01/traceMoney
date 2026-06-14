from dataclasses import dataclass


@dataclass
class InstallmentPlanCriteria:
    year: int | None = None
    month: int | None = None
    credit_card_id: str | None = None
    active_only: bool = False
