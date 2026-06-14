from dataclasses import dataclass

from src.shared.application.command import Command


@dataclass(frozen=True)
class UpdateCategoryCommand(Command):
    category_id: str
    name: str
    color: str
