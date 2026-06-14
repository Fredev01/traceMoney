from src.contexts.debts.application.queries.find_loan_by_id_query import FindLoanByIdQuery
from src.contexts.debts.infrastructure.persistence.query_models.personal_loan_read_repository import (
    PersonalLoanReadRepository,
)
from src.contexts.debts.public.read_models import LoanDetailResponse


class FindLoanByIdHandler:
    def __init__(self, repository: PersonalLoanReadRepository) -> None:
        self._repository = repository

    async def handle(self, query: FindLoanByIdQuery) -> LoanDetailResponse | None:
        return await self._repository.find_by_id(query.loan_id)
