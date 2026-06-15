from collections.abc import Callable
from typing import Any

from src.contexts.shared.application.query import Query


class QueryBus:
    def __init__(self) -> None:
        self._handlers: dict[type[Query], Callable] = {}

    def register(self, query_type: type[Query], handler: Callable) -> None:
        self._handlers[query_type] = handler

    async def ask(self, query: Query) -> Any:
        handler = self._handlers.get(type(query))
        if handler is None:
            raise ValueError(f"No handler registered for {type(query).__name__}")
        return await handler.handle(query)
