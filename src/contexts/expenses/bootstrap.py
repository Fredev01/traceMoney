from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.expenses.application.commands.create_category_command import CreateCategoryCommand
from src.contexts.expenses.application.commands.create_expense_command import CreateExpenseCommand
from src.contexts.expenses.application.commands.delete_expense_command import DeleteExpenseCommand
from src.contexts.expenses.application.commands.update_category_command import UpdateCategoryCommand
from src.contexts.expenses.application.commands.update_expense_command import UpdateExpenseCommand
from src.contexts.expenses.application.handlers.create_category_handler import CreateCategoryHandler
from src.contexts.expenses.application.handlers.create_expense_handler import CreateExpenseHandler
from src.contexts.expenses.application.handlers.delete_expense_handler import DeleteExpenseHandler
from src.contexts.expenses.application.handlers.find_categories_handler import FindCategoriesHandler
from src.contexts.expenses.application.handlers.find_expenses_by_month_handler import (
    FindExpensesByMonthHandler,
)
from src.contexts.expenses.application.handlers.find_expenses_by_week_handler import (
    FindExpensesByWeekHandler,
)
from src.contexts.expenses.application.handlers.update_category_handler import UpdateCategoryHandler
from src.contexts.expenses.application.handlers.update_expense_handler import UpdateExpenseHandler
from src.contexts.expenses.application.queries.find_categories_query import FindCategoriesQuery
from src.contexts.expenses.application.queries.find_expenses_by_month_query import (
    FindExpensesByMonthQuery,
)
from src.contexts.expenses.application.queries.find_expenses_by_week_query import (
    FindExpensesByWeekQuery,
)
from src.contexts.expenses.infrastructure.persistence.query_models.category_read_repository import (
    CategoryReadRepository,
)
from src.contexts.expenses.infrastructure.persistence.query_models.expense_read_repository import (
    ExpenseReadRepository,
)
from src.contexts.expenses.infrastructure.persistence.repositories.sqlalchemy_category_repository import (
    SqlAlchemyCategoryRepository,
)
from src.contexts.expenses.infrastructure.persistence.repositories.sqlalchemy_expense_repository import (
    SqlAlchemyExpenseRepository,
)
from src.shared.application.command_bus import CommandBus
from src.shared.application.query_bus import QueryBus
from src.shared.messaging.outbox_writer import OutboxWriter


def register_commands(bus: CommandBus, session: AsyncSession, outbox: OutboxWriter) -> None:
    expense_repo = SqlAlchemyExpenseRepository(session)
    category_repo = SqlAlchemyCategoryRepository(session)
    bus.register(CreateExpenseCommand, CreateExpenseHandler(expense_repo, outbox))
    bus.register(UpdateExpenseCommand, UpdateExpenseHandler(expense_repo))
    bus.register(DeleteExpenseCommand, DeleteExpenseHandler(expense_repo))
    bus.register(CreateCategoryCommand, CreateCategoryHandler(category_repo))
    bus.register(UpdateCategoryCommand, UpdateCategoryHandler(category_repo))


def register_queries(bus: QueryBus, session: AsyncSession) -> None:
    expense_read = ExpenseReadRepository(session)
    category_read = CategoryReadRepository(session)
    bus.register(FindExpensesByMonthQuery, FindExpensesByMonthHandler(expense_read))
    bus.register(FindExpensesByWeekQuery, FindExpensesByWeekHandler(expense_read))
    bus.register(FindCategoriesQuery, FindCategoriesHandler(category_read))
