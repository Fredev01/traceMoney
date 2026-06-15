import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.ext.asyncio import create_async_engine

from src.shared.infrastructure.database import Base
from src.shared.infrastructure.settings import settings

# Import all models to register them with Base.metadata
import src.contexts.expenses.infrastructure.persistence.models.expense_model  # noqa
import src.contexts.expenses.infrastructure.persistence.models.category_model  # noqa
import src.contexts.income.infrastructure.persistence.models.income_model  # noqa
import src.contexts.debts.infrastructure.persistence.models.credit_card_model  # noqa
import src.contexts.debts.infrastructure.persistence.models.installment_plan_model  # noqa
import src.contexts.debts.infrastructure.persistence.models.personal_loan_model  # noqa
import src.contexts.accounts.infrastructure.persistence.models.account_model  # noqa
import src.contexts.accounts.infrastructure.persistence.models.account_movement_model  # noqa

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = settings.database_url
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    connectable = create_async_engine(settings.database_url)
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
