from src.contexts.shared.domain.domain_exception import DomainException


class ExpenseNotFoundException(DomainException):
    def __init__(self, expense_id: str) -> None:
        super().__init__(
            message=f"Gasto con id '{expense_id}' no encontrado.",
            code="EXPENSE_NOT_FOUND",
        )
