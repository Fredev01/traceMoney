from dataclasses import dataclass

from src.shared.application.command import Command


@dataclass(frozen=True)
class CreateCategoryCommand(Command):
    name: str
    color: str = "#6366f1"
    parent_id: str | None = None
