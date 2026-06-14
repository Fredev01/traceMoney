from src.contexts.shared.domain.domain_exception import DomainException


class PaymentAlreadyPaidException(DomainException):
    def __init__(self, payment_id: str) -> None:
        super().__init__(
            message=f"El pago '{payment_id}' ya fue marcado como PAGADO.",
            code="PAYMENT_ALREADY_PAID",
        )
