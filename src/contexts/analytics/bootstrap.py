from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.accounts.infrastructure.persistence.query_models.account_read_repository import (
    AccountReadRepository,
)
from src.contexts.analytics.application.handlers.get_dashboard_summary_handler import (
    GetDashboardSummaryHandler,
)
from src.contexts.analytics.application.queries.get_dashboard_summary_query import (
    GetDashboardSummaryQuery,
)
from src.contexts.debts.infrastructure.persistence.repositories.sqlalchemy_installment_plan_repository import (  # noqa: E501
    SqlAlchemyInstallmentPlanRepository,
)
from src.contexts.expenses.infrastructure.persistence.repositories.sqlalchemy_category_repository import (  # noqa: E501
    SqlAlchemyCategoryRepository,
)
from src.contexts.expenses.infrastructure.persistence.repositories.sqlalchemy_expense_repository import (  # noqa: E501
    SqlAlchemyExpenseRepository,
)
from src.contexts.income.infrastructure.persistence.repositories.sqlalchemy_income_repository import (  # noqa: E501
    SqlAlchemyIncomeRepository,
)
from src.shared.application.query_bus import QueryBus


def register_queries(bus: QueryBus, session: AsyncSession) -> None:
    bus.register(
        GetDashboardSummaryQuery,
        GetDashboardSummaryHandler(
            expense_repo=SqlAlchemyExpenseRepository(session),
            category_repo=SqlAlchemyCategoryRepository(session),
            income_repo=SqlAlchemyIncomeRepository(session),
            plan_repo=SqlAlchemyInstallmentPlanRepository(session),
            account_read=AccountReadRepository(session),
        ),
    )
