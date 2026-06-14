from src.contexts.shared.domain.domain_exception import DomainException


class CategoryNotFoundException(DomainException):
    def __init__(self, category_id: str) -> None:
        super().__init__(
            message=f"Categoría con id '{category_id}' no encontrada.",
            code="CATEGORY_NOT_FOUND",
        )
