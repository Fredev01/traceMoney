from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.application.query_bus import QueryBus

from src.contexts.analytics.application.queries.get_dashboard_summary_query import GetDashboardSummaryQuery
from src.contexts.analytics.application.handlers.get_dashboard_summary_handler import GetDashboardSummaryHandler
from src.contexts.expenses.infrastructure.persistence.repositories.sqlalchemy_expense_repository import SqlAlchemyExpenseRepository
from src.contexts.expenses.infrastructure.persistence.repositories.sqlalchemy_category_repository import SqlAlchemyCategoryRepository
from src.contexts.income.infrastructure.persistence.repositories.sqlalchemy_income_repository import SqlAlchemyIncomeRepository
from src.contexts.debts.infrastructure.persistence.repositories.sqlalchemy_installment_plan_repository import SqlAlchemyInstallmentPlanRepository
from src.contexts.debts.infrastructure.persistence.repositories.sqlalchemy_credit_card_repository import SqlAlchemyCreditCardRepository


def register_queries(bus: QueryBus, session: AsyncSession) -> None:
    bus.register(
        GetDashboardSummaryQuery,
        GetDashboardSummaryHandler(
            expense_repo=SqlAlchemyExpenseRepository(session),
            category_repo=SqlAlchemyCategoryRepository(session),
            income_repo=SqlAlchemyIncomeRepository(session),
            plan_repo=SqlAlchemyInstallmentPlanRepository(session),
            card_repo=SqlAlchemyCreditCardRepository(session),
        ),
    )
