from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from src.contexts.expenses.application.commands.create_category.create_category_command import (
    CreateCategoryCommand,
)
from src.contexts.expenses.application.commands.create_category.create_category_handler import (
    CreateCategoryHandler,
)
from src.contexts.expenses.application.commands.create_expense.create_expense_command import (
    CreateExpenseCommand,
)
from src.contexts.expenses.application.commands.create_expense.create_expense_handler import (
    CreateExpenseHandler,
)
from src.contexts.expenses.application.commands.delete_expense.delete_expense_command import (
    DeleteExpenseCommand,
)
from src.contexts.expenses.application.commands.delete_expense.delete_expense_handler import (
    DeleteExpenseHandler,
)
from src.contexts.expenses.application.commands.update_expense.update_expense_command import (
    UpdateExpenseCommand,
)
from src.contexts.expenses.application.commands.update_expense.update_expense_handler import (
    UpdateExpenseHandler,
)
from src.contexts.expenses.application.queries.find_categories.find_categories_handler import (
    FindCategoriesHandler,
)
from src.contexts.expenses.application.queries.find_categories.find_categories_query import (
    FindCategoriesQuery,
)
from src.contexts.expenses.application.queries.find_expenses_by_month.find_expenses_by_month_handler import (
    FindExpensesByMonthHandler,
)
from src.contexts.expenses.application.queries.find_expenses_by_month.find_expenses_by_month_query import (
    FindExpensesByMonthQuery,
)
from src.contexts.expenses.application.queries.find_expenses_by_week.find_expenses_by_week_handler import (
    FindExpensesByWeekHandler,
)
from src.contexts.expenses.application.queries.find_expenses_by_week.find_expenses_by_week_query import (
    FindExpensesByWeekQuery,
)
from src.contexts.shared.domain.domain_exception import DomainException
from src.contexts.shared.infrastructure.dependencies import (
    get_category_repo,
    get_event_bus,
    get_expense_repo,
    get_uow,
)

router = APIRouter(prefix="/expenses", tags=["expenses"])


class CreateExpensePayload(BaseModel):
    amount: Decimal
    description: str
    category_id: str
    tag: str
    payment_method: str
    expense_date: date


class UpdateExpensePayload(BaseModel):
    amount: Decimal | None = None
    description: str | None = None
    category_id: str | None = None
    tag: str | None = None
    payment_method: str | None = None
    expense_date: date | None = None


class CreateCategoryPayload(BaseModel):
    name: str
    color: str = "#6366f1"
    parent_id: str | None = None


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_expense(
    payload: CreateExpensePayload,
    repo=Depends(get_expense_repo),
    uow=Depends(get_uow),
    bus=Depends(get_event_bus),
):
    try:
        handler = CreateExpenseHandler(repo, uow, bus)
        expense_id = await handler.handle(
            CreateExpenseCommand(
                amount=payload.amount,
                description=payload.description,
                category_id=payload.category_id,
                tag=payload.tag,
                payment_method=payload.payment_method,
                expense_date=payload.expense_date,
            )
        )
        return {"id": expense_id}
    except DomainException as e:
        raise HTTPException(status_code=422, detail={"code": e.code, "message": e.message})


@router.put("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_expense(
    expense_id: str,
    payload: UpdateExpensePayload,
    repo=Depends(get_expense_repo),
    uow=Depends(get_uow),
):
    try:
        handler = UpdateExpenseHandler(repo, uow)
        await handler.handle(UpdateExpenseCommand(expense_id=expense_id, **payload.model_dump()))
    except DomainException as e:
        raise HTTPException(status_code=404 if e.code.endswith("NOT_FOUND") else 422, detail={"code": e.code, "message": e.message})


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(
    expense_id: str,
    repo=Depends(get_expense_repo),
    uow=Depends(get_uow),
):
    try:
        handler = DeleteExpenseHandler(repo, uow)
        await handler.handle(DeleteExpenseCommand(expense_id=expense_id))
    except DomainException as e:
        raise HTTPException(status_code=404, detail={"code": e.code, "message": e.message})


@router.get("/week")
async def get_expenses_by_week(
    week_start: date,
    week_end: date,
    repo=Depends(get_expense_repo),
):
    handler = FindExpensesByWeekHandler(repo)
    result = await handler.handle(FindExpensesByWeekQuery(week_start=week_start, week_end=week_end))
    return [vars(r) for r in result]


@router.get("/month")
async def get_expenses_by_month(
    year: int,
    month: int,
    category_id: UUID | None = None,
    tag: str | None = None,
    payment_method: str | None = None,
    repo=Depends(get_expense_repo),
):
    handler = FindExpensesByMonthHandler(repo)
    result = await handler.handle(
        FindExpensesByMonthQuery(year=year, month=month, category_id=category_id, tag=tag, payment_method=payment_method)
    )
    return [vars(r) for r in result]


@router.get("/categories")
async def get_categories(repo=Depends(get_category_repo)):
    handler = FindCategoriesHandler(repo)
    result = await handler.handle(FindCategoriesQuery())
    return [vars(r) for r in result]


@router.post("/categories", status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CreateCategoryPayload,
    repo=Depends(get_category_repo),
    uow=Depends(get_uow),
):
    try:
        handler = CreateCategoryHandler(repo, uow)
        cat_id = await handler.handle(
            CreateCategoryCommand(name=payload.name, color=payload.color, parent_id=payload.parent_id)
        )
        return {"id": cat_id}
    except DomainException as e:
        raise HTTPException(status_code=422, detail={"code": e.code, "message": e.message})
