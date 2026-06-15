from dataclasses import dataclass
from datetime import datetime

from src.contexts.expenses.domain.category.value_objects import CategoryId
from src.shared.domain.entity import Entity


@dataclass
class Category(Entity):
    id: CategoryId
    name: str
    parent_id: CategoryId | None
    color: str
    created_at: datetime

    @classmethod
    def create(
        cls,
        id: CategoryId,
        name: str,
        color: str = "#6366f1",
        parent_id: CategoryId | None = None,
    ) -> "Category":
        return cls(
            id=id,
            name=name,
            parent_id=parent_id,
            color=color,
            created_at=datetime.utcnow(),
        )

    def rename(self, name: str) -> None:
        self.name = name

    def update(self, name: str, color: str) -> None:
        self.name = name
        self.color = color
