from src.shared.domain.domain_exception import DomainException


class InvalidInterestRateException(DomainException):
    def __init__(self, rate: str) -> None:
        super().__init__(
            message=f"Tasa de interés '{rate}' inválida. Debe ser >= 0.",
            code="INVALID_INTEREST_RATE",
        )


class DebtNotFoundException(DomainException):
    def __init__(self, debt_id: str) -> None:
        super().__init__(
            message=f"Deuda con id '{debt_id}' no encontrada.",
            code="DEBT_NOT_FOUND",
        )


class PaymentAlreadyPaidException(DomainException):
    def __init__(self, payment_id: str) -> None:
        super().__init__(
            message=f"El pago '{payment_id}' ya fue marcado como PAGADO.",
            code="PAYMENT_ALREADY_PAID",
        )


class PlanHasPaidPaymentsException(DomainException):
    def __init__(self) -> None:
        super().__init__(
            message="No se puede modificar el plan porque ya tiene pagos realizados.",
            code="PLAN_HAS_PAID_PAYMENTS",
        )


class PlanAlreadyCancelledException(DomainException):
    def __init__(self) -> None:
        super().__init__(
            message="El plan ya está cancelado.",
            code="PLAN_ALREADY_CANCELLED",
        )
