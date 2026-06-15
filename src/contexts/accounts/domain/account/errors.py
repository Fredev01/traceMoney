from src.shared.domain.domain_exception import DomainException


class AccountNotFoundException(DomainException):
    def __init__(self, account_id: str) -> None:
        super().__init__(f"Cuenta '{account_id}' no encontrada.", "ACCOUNT_NOT_FOUND")


class InvalidAccountTypeException(DomainException):
    def __init__(self, value: str) -> None:
        super().__init__(f"Tipo de cuenta inválido: '{value}'.", "INVALID_ACCOUNT_TYPE")


class InsufficientFundsWarning(DomainException):
    def __init__(self) -> None:
        super().__init__("El saldo de la cuenta quedará negativo.", "INSUFFICIENT_FUNDS")


class CreditLimitExceededWarning(DomainException):
    def __init__(self) -> None:
        super().__init__(
            "El gasto excede el límite de crédito disponible.",
            "CREDIT_LIMIT_EXCEEDED",
        )
