import uuid

from src.contexts.expenses.domain.category import Category
from src.contexts.expenses.domain.category_id import CategoryId
from src.contexts.expenses.infrastructure.persistence.models.category_model import CategoryModel


class CategoryMapper:
    @staticmethod
    def to_model(category: Category) -> CategoryModel:
        return CategoryModel(
            id=str(category.id.value),
            name=category.name,
            parent_id=str(category.parent_id.value) if category.parent_id else None,
            color=category.color,
            created_at=category.created_at,
        )

    @staticmethod
    def to_entity(model: CategoryModel) -> Category:
        return Category(
            id=CategoryId(uuid.UUID(model.id)),
            name=model.name,
            parent_id=CategoryId(uuid.UUID(model.parent_id)) if model.parent_id else None,
            color=model.color,
            created_at=model.created_at,
        )
