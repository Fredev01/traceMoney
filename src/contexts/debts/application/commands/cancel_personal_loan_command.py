from dataclasses import dataclass


@dataclass(frozen=True)
class CancelPersonalLoanCommand:
    loan_id: str
