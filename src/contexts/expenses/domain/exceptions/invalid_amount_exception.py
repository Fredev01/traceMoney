from src.contexts.shared.domain.domain_exception import DomainException


class InvalidAmountException(DomainException):
    def __init__(self, amount: str) -> None:
        super().__init__(
            message=f"El monto '{amount}' no es válido. Debe ser mayor a cero.",
            code="INVALID_AMOUNT",
        )
