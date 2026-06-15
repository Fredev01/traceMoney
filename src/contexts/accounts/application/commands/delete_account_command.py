from dataclasses import dataclass

from src.shared.application.command import Command


@dataclass(frozen=True)
class DeleteAccountCommand(Command):
    account_id: str
