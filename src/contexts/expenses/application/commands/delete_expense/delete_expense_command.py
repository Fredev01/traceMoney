from dataclasses import dataclass

from src.contexts.shared.application.command import Command


@dataclass(frozen=True)
class DeleteExpenseCommand(Command):
    expense_id: str
