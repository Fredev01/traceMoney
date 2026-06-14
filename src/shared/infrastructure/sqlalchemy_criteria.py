from dataclasses import dataclass, field
from typing import Any


@dataclass
class Filter:
    field: str
    operator: str
    value: Any


@dataclass
class OrderBy:
    field: str
    direction: str = "DESC"


@dataclass
class Criteria:
    filters: list[Filter] = field(default_factory=list)
    order: OrderBy | None = None
    limit: int = 50
    offset: int = 0
