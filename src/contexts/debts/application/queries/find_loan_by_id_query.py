from dataclasses import dataclass


@dataclass(frozen=True)
class FindLoanByIdQuery:
    loan_id: str
