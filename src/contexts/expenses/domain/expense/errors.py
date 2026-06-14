from src.shared.domain.domain_exception import DomainException


class InvalidAmountException(DomainException):
    def __init__(self, amount: str) -> None:
        super().__init__(
            message=f"El monto '{amount}' no es válido. Debe ser mayor a cero.",
            code="INVALID_AMOUNT",
        )


class ExpenseNotFoundException(DomainException):
    def __init__(self, expense_id: str) -> None:
        super().__init__(
            message=f"Gasto con id '{expense_id}' no encontrado.",
            code="EXPENSE_NOT_FOUND",
        )
