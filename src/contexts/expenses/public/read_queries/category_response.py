from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class CategoryResponse:
    id: UUID
    name: str
    parent_id: UUID | None
    color: str
