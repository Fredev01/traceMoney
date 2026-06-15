from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

import src.contexts.accounts.bootstrap as accounts_bootstrap
import src.contexts.analytics.bootstrap as analytics_bootstrap
import src.contexts.debts.bootstrap as debts_bootstrap
import src.contexts.expenses.bootstrap as expenses_bootstrap
import src.contexts.income.bootstrap as income_bootstrap
from src.shared.application.command_bus import CommandBus
from src.shared.application.query_bus import QueryBus
from src.shared.infrastructure.database import AsyncSessionFactory
from src.shared.infrastructure.event_bus import InMemoryEventBus
from src.shared.messaging.outbox_writer import OutboxWriter

_event_bus = InMemoryEventBus()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionFactory() as session:
        yield session


class _RequestContext:
    def __init__(self, session: AsyncSession, outbox: OutboxWriter) -> None:
        self.session = session
        self.outbox = outbox


async def get_request_context(
    session: AsyncSession = Depends(get_session),
) -> AsyncGenerator[_RequestContext, None]:
    outbox = OutboxWriter(_event_bus)
    ctx = _RequestContext(session, outbox)
    try:
        yield ctx
        await session.commit()
        await outbox.flush()
    except Exception:
        await session.rollback()
        raise


async def get_command_bus(
    ctx: _RequestContext = Depends(get_request_context),
) -> CommandBus:
    bus = CommandBus()
    expenses_bootstrap.register_commands(bus, ctx.session, ctx.outbox)
    income_bootstrap.register_commands(bus, ctx.session, ctx.outbox)
    debts_bootstrap.register_commands(bus, ctx.session, ctx.outbox)
    accounts_bootstrap.register_commands(bus, ctx.session, ctx.outbox)
    return bus


async def get_query_bus(
    ctx: _RequestContext = Depends(get_request_context),
) -> QueryBus:
    bus = QueryBus()
    expenses_bootstrap.register_queries(bus, ctx.session)
    income_bootstrap.register_queries(bus, ctx.session)
    debts_bootstrap.register_queries(bus, ctx.session)
    analytics_bootstrap.register_queries(bus, ctx.session)
    accounts_bootstrap.register_queries(bus, ctx.session)
    return bus
