from dataclasses import dataclass


@dataclass(frozen=True)
class CancelInstallmentPlanCommand:
    plan_id: str
