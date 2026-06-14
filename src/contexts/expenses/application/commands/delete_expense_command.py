from dataclasses import dataclass

from src.shared.application.command import Command


@dataclass(frozen=True)
class DeleteExpenseCommand(Command):
    expense_id: str
