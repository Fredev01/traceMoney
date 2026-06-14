from src.shared.domain.domain_exception import DomainException


class PersonalLoanNotFoundException(DomainException):
    def __init__(self, loan_id: str) -> None:
        super().__init__(
            message=f"Préstamo personal '{loan_id}' no encontrado.",
            code="PERSONAL_LOAN_NOT_FOUND",
        )


class LoanPaymentNotFoundException(DomainException):
    def __init__(self, payment_id: str) -> None:
        super().__init__(
            message=f"Pago de préstamo '{payment_id}' no encontrado.",
            code="LOAN_PAYMENT_NOT_FOUND",
        )


class LoanPaymentAlreadyPaidException(DomainException):
    def __init__(self, payment_id: str) -> None:
        super().__init__(
            message=f"El pago '{payment_id}' ya está marcado como PAGADO.",
            code="LOAN_PAYMENT_ALREADY_PAID",
        )


class LoanHasPaidPaymentsException(DomainException):
    def __init__(self) -> None:
        super().__init__(
            message="No se puede modificar el préstamo porque ya tiene pagos realizados.",
            code="LOAN_HAS_PAID_PAYMENTS",
        )


class LoanAlreadyCancelledException(DomainException):
    def __init__(self) -> None:
        super().__init__(
            message="El préstamo ya está cancelado.",
            code="LOAN_ALREADY_CANCELLED",
        )
