from dataclasses import dataclass

from src.shared.application.command import Command


@dataclass(frozen=True)
class DeleteIncomeCommand(Command):
    income_id: str
