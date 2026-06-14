from src.shared.domain.domain_exception import DomainException


class InvalidIncomeAmountException(DomainException):
    def __init__(self, amount: str) -> None:
        super().__init__(
            message=f"El monto de ingreso '{amount}' debe ser mayor a cero.",
            code="INVALID_INCOME_AMOUNT",
        )


class IncomeNotFoundException(DomainException):
    def __init__(self, income_id: str) -> None:
        super().__init__(
            message=f"Ingreso con id '{income_id}' no encontrado.",
            code="INCOME_NOT_FOUND",
        )
