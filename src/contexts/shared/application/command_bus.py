from collections.abc import Callable
from typing import Any

from src.contexts.shared.application.command import Command


class CommandBus:
    def __init__(self) -> None:
        self._handlers: dict[type[Command], Callable] = {}

    def register(self, command_type: type[Command], handler: Callable) -> None:
        self._handlers[command_type] = handler

    async def dispatch(self, command: Command) -> Any:
        handler = self._handlers.get(type(command))
        if handler is None:
            raise ValueError(f"No handler registered for {type(command).__name__}")
        return await handler.handle(command)
