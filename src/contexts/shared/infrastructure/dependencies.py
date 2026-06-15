from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.debts.infrastructure.persistence.repositories.sqlalchemy_credit_card_repository import (
    SqlAlchemyCreditCardRepository,
)
from src.contexts.debts.infrastructure.persistence.repositories.sqlalchemy_installment_plan_repository import (
    SqlAlchemyInstallmentPlanRepository,
)
from src.contexts.expenses.infrastructure.persistence.repositories.sqlalchemy_category_repository import (
    SqlAlchemyCategoryRepository,
)

# Repositories
from src.contexts.expenses.infrastructure.persistence.repositories.sqlalchemy_expense_repository import (
    SqlAlchemyExpenseRepository,
)
from src.contexts.income.infrastructure.persistence.repositories.sqlalchemy_income_repository import (
    SqlAlchemyIncomeRepository,
)
from src.contexts.shared.infrastructure.database import get_session
from src.contexts.shared.infrastructure.event_bus import InMemoryEventBus
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork

# Singleton event bus
_event_bus = InMemoryEventBus()


def get_event_bus() -> InMemoryEventBus:
    return _event_bus


def get_uow(session: Annotated[AsyncSession, Depends(get_session)]) -> SqlAlchemyUnitOfWork:
    return SqlAlchemyUnitOfWork(session)


def get_expense_repo(session: Annotated[AsyncSession, Depends(get_session)]) -> SqlAlchemyExpenseRepository:
    return SqlAlchemyExpenseRepository(session)


def get_category_repo(session: Annotated[AsyncSession, Depends(get_session)]) -> SqlAlchemyCategoryRepository:
    return SqlAlchemyCategoryRepository(session)


def get_income_repo(session: Annotated[AsyncSession, Depends(get_session)]) -> SqlAlchemyIncomeRepository:
    return SqlAlchemyIncomeRepository(session)


def get_credit_card_repo(session: Annotated[AsyncSession, Depends(get_session)]) -> SqlAlchemyCreditCardRepository:
    return SqlAlchemyCreditCardRepository(session)


def get_installment_plan_repo(session: Annotated[AsyncSession, Depends(get_session)]) -> SqlAlchemyInstallmentPlanRepository:
    return SqlAlchemyInstallmentPlanRepository(session)
