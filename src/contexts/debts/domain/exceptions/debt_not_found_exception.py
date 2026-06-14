from src.contexts.shared.domain.domain_exception import DomainException


class DebtNotFoundException(DomainException):
    def __init__(self, debt_id: str) -> None:
        super().__init__(
            message=f"Deuda con id '{debt_id}' no encontrada.",
            code="DEBT_NOT_FOUND",
        )
