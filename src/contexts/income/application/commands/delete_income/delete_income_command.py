from dataclasses import dataclass

from src.contexts.shared.application.command import Command


@dataclass(frozen=True)
class DeleteIncomeCommand(Command):
    income_id: str
